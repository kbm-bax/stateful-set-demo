#!/bin/bash

# Cleanup script to remove old Python files after migration to .NET

set -e

echo "🧹 Cleaning up old Python files..."

# Files to remove
FILES_TO_REMOVE=(
    "subscriber.py"
    "publisher.py"
    "requirements.txt"
)

REMOVED=0
SKIPPED=0

for file in "${FILES_TO_REMOVE[@]}"; do
    if [ -f "$file" ]; then
        echo "  Removing: $file"
        rm "$file"
        ((REMOVED++))
    else
        echo "  Skipped (not found): $file"
        ((SKIPPED++))
    fi
done

echo ""
echo "✅ Cleanup complete!"
echo "  Removed: $REMOVED file(s)"
echo "  Skipped: $SKIPPED file(s)"
echo ""
echo "Next steps:"
echo "  1. Build the .NET project: dotnet build"
echo "  2. Build Docker image: docker build -t rabbitmq-subscriber:latest ."
echo "  3. Follow QUICKSTART-EXTERNAL-RABBITMQ.md for deployment"
