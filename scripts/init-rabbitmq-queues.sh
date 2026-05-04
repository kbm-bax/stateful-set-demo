#!/bin/bash

# RabbitMQ Queue Initializer Script (Bash version)
# Creates RabbitMQ queues matching StatefulSet pod names

set -e

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
VALUES_FILE="${1:-$PROJECT_ROOT/helm/statefulset-demo/values.yaml}"
RABBITMQ_HOST="${RABBITMQ_HOST:-localhost}"
RABBITMQ_PORT="${RABBITMQ_PORT:-15672}"
RABBITMQ_USERNAME="${RABBITMQ_USERNAME:-guest}"
RABBITMQ_PASSWORD="${RABBITMQ_PASSWORD:-guest}"
RABBITMQ_VHOST="${RABBITMQ_VHOST:-/}"
DRY_RUN="${DRY_RUN:-false}"
DELETE_QUEUES="${DELETE_QUEUES:-false}"
RETRY_ATTEMPTS="${RETRY_ATTEMPTS:-5}"
RETRY_DELAY="${RETRY_DELAY:-2}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

print_debug() {
    echo -e "${BLUE}[DEBUG]${NC} $1"
}

usage() {
    cat << EOF
Usage: $0 [OPTIONS] [values_file]

Initialize RabbitMQ queues for StatefulSet demo

Options:
  -h, --host HOST              RabbitMQ management host
  -p, --port PORT              RabbitMQ management port (default: 15672)
  -u, --username USERNAME      RabbitMQ username (default: guest)
  -P, --password PASSWORD      RabbitMQ password (default: guest)
  -v, --vhost VHOST            RabbitMQ virtual host (default: /)
  -d, --delete                 Delete queues instead of creating
  --dry-run                    Show what would be done
  --retry-attempts N           Number of connection retries (default: 5)
  --retry-delay N              Delay between retries in seconds (default: 2)
  --help                       Show this help message

Examples:
  # Create queues from values.yaml
  $0 helm/statefulset-demo/values.yaml

  # Create queues with custom host
  $0 --host rabbitmq.example.com -u guest -P guest

  # Delete all queues
  $0 --delete

  # Dry run to see what would be created
  $0 --dry-run

EOF
    exit 1
}

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        -h|--host)
            RABBITMQ_HOST="$2"
            shift 2
            ;;
        -p|--port)
            RABBITMQ_PORT="$2"
            shift 2
            ;;
        -u|--username)
            RABBITMQ_USERNAME="$2"
            shift 2
            ;;
        -P|--password)
            RABBITMQ_PASSWORD="$2"
            shift 2
            ;;
        -v|--vhost)
            RABBITMQ_VHOST="$2"
            shift 2
            ;;
        -d|--delete)
            DELETE_QUEUES="true"
            shift
            ;;
        --dry-run)
            DRY_RUN="true"
            shift
            ;;
        --retry-attempts)
            RETRY_ATTEMPTS="$2"
            shift 2
            ;;
        --retry-delay)
            RETRY_DELAY="$2"
            shift 2
            ;;
        --help)
            usage
            ;;
        *)
            VALUES_FILE="$1"
            shift
            ;;
    esac
done

# Helper function to parse YAML (simple version for our use case)
get_yaml_value() {
    local file=$1
    local key=$2
    grep "^  $key:" "$file" | head -n1 | awk '{print $NF}'
}

# Load values from file
if [ -f "$VALUES_FILE" ]; then
    print_info "Loading values from $VALUES_FILE"
    
    # Extract statefulset name (expects format: name: rabbitmq-subscriber)
    STATEFULSET_NAME=$(grep -A5 "^statefulset:" "$VALUES_FILE" | grep "name:" | head -n1 | awk '{print $NF}')
    # Extract replicas
    REPLICAS=$(grep -A5 "^statefulset:" "$VALUES_FILE" | grep "replicas:" | head -n1 | awk '{print $NF}')
    
    # Extract RabbitMQ settings if not provided via CLI
    if [ -z "$RABBITMQ_HOST" ] || [ "$RABBITMQ_HOST" = "localhost" ]; then
        RABBITMQ_HOST=$(grep -A5 "^rabbitmq:" "$VALUES_FILE" | grep "managementHost:" | head -n1 | awk '{print $NF}')
    fi
    if [ -z "$RABBITMQ_PORT" ] || [ "$RABBITMQ_PORT" = "15672" ]; then
        RABBITMQ_PORT=$(grep -A5 "^rabbitmq:" "$VALUES_FILE" | grep "managementPort:" | head -n1 | awk '{print $NF}')
    fi
else
    print_warn "Values file not found: $VALUES_FILE"
    print_warn "Using default values"
    STATEFULSET_NAME="rabbitmq-subscriber"
    REPLICAS="3"
fi

# Use defaults if values weren't extracted
STATEFULSET_NAME="${STATEFULSET_NAME:-rabbitmq-subscriber}"
REPLICAS="${REPLICAS:-3}"
RABBITMQ_HOST="${RABBITMQ_HOST:-localhost}"
RABBITMQ_PORT="${RABBITMQ_PORT:-15672}"

# Display configuration
print_info "Configuration:"
echo "  RabbitMQ Host: $RABBITMQ_HOST"
echo "  RabbitMQ Port: $RABBITMQ_PORT"
echo "  Username: $RABBITMQ_USERNAME"
echo "  StatefulSet Name: $STATEFULSET_NAME"
echo "  Replicas: $REPLICAS"
echo "  Virtual Host: $RABBITMQ_VHOST"
echo ""

# Test connection to RabbitMQ
print_info "Testing connection to RabbitMQ..."

for attempt in $(seq 1 "$RETRY_ATTEMPTS"); do
    if curl -s -u "$RABBITMQ_USERNAME:$RABBITMQ_PASSWORD" \
        "http://$RABBITMQ_HOST:$RABBITMQ_PORT/api/overview" > /dev/null 2>&1; then
        print_info "✓ Connected to RabbitMQ"
        break
    else
        if [ "$attempt" -lt "$RETRY_ATTEMPTS" ]; then
            print_warn "Connection attempt $attempt/$RETRY_ATTEMPTS failed"
            print_info "Retrying in $RETRY_DELAY seconds..."
            sleep "$RETRY_DELAY"
        else
            print_error "Failed to connect to RabbitMQ after $RETRY_ATTEMPTS attempts"
            exit 1
        fi
    fi
done

# Build list of queue names
declare -a QUEUE_NAMES
for i in $(seq 0 $((REPLICAS - 1))); do
    QUEUE_NAMES+=("${STATEFULSET_NAME}-${i}")
done

# Dry run mode
if [ "$DRY_RUN" = "true" ]; then
    ACTION="would delete"
    [ "$DELETE_QUEUES" != "true" ] && ACTION="would create"
    print_info "[DRY RUN] $ACTION the following queues:"
    for queue in "${QUEUE_NAMES[@]}"; do
        echo "  - $queue"
    done
    exit 0
fi

# Create or delete queues
print_info ""
if [ "$DELETE_QUEUES" = "true" ]; then
    print_info "Deleting queues..."
else
    print_info "Creating queues..."
fi

SUCCESSFUL=0
FAILED=0

for queue_name in "${QUEUE_NAMES[@]}"; do
    if [ "$DELETE_QUEUES" = "true" ]; then
        # Delete queue
        VHOST_ENCODED=$(echo -n "$RABBITMQ_VHOST" | jq -sRr @uri)
        RESPONSE=$(curl -s -w "\n%{http_code}" -X DELETE \
            -u "$RABBITMQ_USERNAME:$RABBITMQ_PASSWORD" \
            "http://$RABBITMQ_HOST:$RABBITMQ_PORT/api/queues/$VHOST_ENCODED/$queue_name")
        HTTP_CODE=$(echo "$RESPONSE" | tail -n1)
        
        if [ "$HTTP_CODE" = "204" ] || [ "$HTTP_CODE" = "404" ]; then
            print_info "✓ Queue '$queue_name' deleted successfully"
            ((SUCCESSFUL++))
        else
            print_error "Failed to delete queue '$queue_name' (HTTP $HTTP_CODE)"
            ((FAILED++))
        fi
    else
        # Check if queue exists
        VHOST_ENCODED=$(echo -n "$RABBITMQ_VHOST" | jq -sRr @uri)
        if curl -s -o /dev/null -w "%{http_code}" -u "$RABBITMQ_USERNAME:$RABBITMQ_PASSWORD" \
            "http://$RABBITMQ_HOST:$RABBITMQ_PORT/api/queues/$VHOST_ENCODED/$queue_name" | grep -q "200"; then
            print_info "✓ Queue '$queue_name' already exists"
            ((SUCCESSFUL++))
        else
            # Create queue
            QUEUE_DATA="{\"durable\":true,\"arguments\":{\"x-message-ttl\":86400000}}"
            RESPONSE=$(curl -s -w "\n%{http_code}" -X PUT \
                -u "$RABBITMQ_USERNAME:$RABBITMQ_PASSWORD" \
                -H "Content-Type: application/json" \
                -d "$QUEUE_DATA" \
                "http://$RABBITMQ_HOST:$RABBITMQ_PORT/api/queues/$VHOST_ENCODED/$queue_name")
            HTTP_CODE=$(echo "$RESPONSE" | tail -n1)
            
            if [ "$HTTP_CODE" = "201" ] || [ "$HTTP_CODE" = "204" ]; then
                print_info "✓ Queue '$queue_name' created successfully"
                ((SUCCESSFUL++))
            else
                print_error "Failed to create queue '$queue_name' (HTTP $HTTP_CODE)"
                print_debug "Response: $(echo "$RESPONSE" | head -n-1)"
                ((FAILED++))
            fi
        fi
    fi
done

# Summary
echo ""
print_info "Summary:"
echo "  Successful: $SUCCESSFUL/${#QUEUE_NAMES[@]}"
echo "  Failed: $FAILED/${#QUEUE_NAMES[@]}"

if [ "$FAILED" -gt 0 ]; then
    exit 1
fi
