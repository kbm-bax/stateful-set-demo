#!/usr/bin/env python3
"""
RabbitMQ Queue Initializer

Reads Helm values and creates RabbitMQ queues matching StatefulSet pod names.
Creates queues with names like: statefulset-name-0, statefulset-name-1, etc.
"""

import argparse
import sys
import logging
import json
import os
import time
from typing import Optional
import urllib.request
import urllib.error
import base64
import yaml

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class RabbitMQQueueInitializer:
    def __init__(self, host: str, port: int, username: str, password: str, vhost: str = "/"):
        """
        Initialize the RabbitMQ Queue Initializer.
        
        Args:
            host: RabbitMQ management API host
            port: RabbitMQ management API port
            username: RabbitMQ username
            password: RabbitMQ password
            vhost: RabbitMQ virtual host (default: "/")
        """
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.vhost = vhost
        self.base_url = f"http://{self.host}:{self.port}/api"
        
        # Create basic auth header
        credentials = f"{self.username}:{self.password}"
        self.auth_header = base64.b64encode(credentials.encode()).decode()
    
    def _make_request(self, method: str, endpoint: str, data: Optional[dict] = None) -> dict:
        """
        Make a request to the RabbitMQ Management API.
        
        Args:
            method: HTTP method (GET, PUT, DELETE)
            endpoint: API endpoint (e.g., "queues/%2f/queue-name")
            data: Data to send with PUT request
        
        Returns:
            Response JSON as dict
        """
        url = f"{self.base_url}/{endpoint}"
        
        headers = {
            "Authorization": f"Basic {self.auth_header}",
            "Content-Type": "application/json"
        }
        
        body = None
        if data:
            body = json.dumps(data).encode('utf-8')
        
        request = urllib.request.Request(url, data=body, headers=headers, method=method)
        
        try:
            with urllib.request.urlopen(request) as response:
                if response.status in [200, 201, 204]:
                    if response.status == 204:  # No content
                        return {}
                    return json.loads(response.read().decode())
                else:
                    logger.error(f"API request failed with status {response.status}")
                    return {}
        except urllib.error.HTTPError as e:
            logger.error(f"HTTP Error {e.code}: {e.reason}")
            if e.code == 404:
                logger.warning("Endpoint not found - this might be expected")
                return {}
            raise
        except Exception as e:
            logger.error(f"Request failed: {e}")
            raise
    
    def create_queue(self, queue_name: str, durable: bool = True) -> bool:
        """
        Create a queue in RabbitMQ.
        
        Args:
            queue_name: Name of the queue to create
            durable: Whether the queue should survive broker restarts
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # URL encode the vhost
            vhost_encoded = urllib.parse.quote(self.vhost, safe='')
            endpoint = f"queues/{vhost_encoded}/{queue_name}"
            
            data = {
                "durable": durable,
                "arguments": {
                    "x-message-ttl": 86400000  # 24 hours
                }
            }
            
            response = self._make_request("PUT", endpoint, data)
            logger.info(f"✓ Queue '{queue_name}' created successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to create queue '{queue_name}': {e}")
            return False
    
    def queue_exists(self, queue_name: str) -> bool:
        """
        Check if a queue exists.
        
        Args:
            queue_name: Name of the queue to check
        
        Returns:
            True if queue exists, False otherwise
        """
        try:
            vhost_encoded = urllib.parse.quote(self.vhost, safe='')
            endpoint = f"queues/{vhost_encoded}/{queue_name}"
            response = self._make_request("GET", endpoint)
            return bool(response)
        except Exception as e:
            logger.debug(f"Queue check error: {e}")
            return False
    
    def delete_queue(self, queue_name: str) -> bool:
        """
        Delete a queue from RabbitMQ.
        
        Args:
            queue_name: Name of the queue to delete
        
        Returns:
            True if successful, False otherwise
        """
        try:
            vhost_encoded = urllib.parse.quote(self.vhost, safe='')
            endpoint = f"queues/{vhost_encoded}/{queue_name}"
            self._make_request("DELETE", endpoint)
            logger.info(f"✓ Queue '{queue_name}' deleted successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to delete queue '{queue_name}': {e}")
            return False


def load_values_file(values_file: str) -> dict:
    """
    Load Helm values.yaml file.
    
    Args:
        values_file: Path to values.yaml
    
    Returns:
        Parsed YAML as dict
    """
    try:
        with open(values_file, 'r') as f:
            return yaml.safe_load(f) or {}
    except Exception as e:
        logger.error(f"Failed to load values file: {e}")
        sys.exit(1)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Initialize RabbitMQ queues for StatefulSet demo'
    )
    parser.add_argument(
        '--values-file',
        default='helm/statefulset-demo/values.yaml',
        help='Path to Helm values.yaml file'
    )
    parser.add_argument(
        '--rabbitmq-host',
        help='RabbitMQ management host (overrides values.yaml)'
    )
    parser.add_argument(
        '--rabbitmq-port',
        type=int,
        help='RabbitMQ management port (overrides values.yaml)'
    )
    parser.add_argument(
        '--username',
        help='RabbitMQ username (overrides values.yaml)'
    )
    parser.add_argument(
        '--password',
        help='RabbitMQ password (overrides values.yaml)'
    )
    parser.add_argument(
        '--vhost',
        default='/',
        help='RabbitMQ virtual host (default: /)'
    )
    parser.add_argument(
        '--delete',
        action='store_true',
        help='Delete queues instead of creating them'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Show what would be done without actually doing it'
    )
    parser.add_argument(
        '--retry-attempts',
        type=int,
        default=5,
        help='Number of connection retry attempts'
    )
    parser.add_argument(
        '--retry-delay',
        type=int,
        default=2,
        help='Delay between retry attempts in seconds'
    )
    
    args = parser.parse_args()
    
    # Load values from file
    if os.path.exists(args.values_file):
        values = load_values_file(args.values_file)
        logger.info(f"Loaded values from {args.values_file}")
    else:
        logger.warning(f"Values file not found: {args.values_file}")
        values = {}
    
    # Get configuration from args or values file
    rabbitmq_config = values.get('rabbitmq', {})
    statefulset_config = values.get('statefulset', {})
    
    rabbitmq_host = args.rabbitmq_host or rabbitmq_config.get('managementHost', 'localhost')
    rabbitmq_port = args.rabbitmq_port or rabbitmq_config.get('managementPort', 15672)
    username = args.username or rabbitmq_config.get('username', 'guest')
    password = args.password or rabbitmq_config.get('password', 'guest')
    
    statefulset_name = statefulset_config.get('name', 'rabbitmq-subscriber')
    replicas = statefulset_config.get('replicas', 3)
    
    logger.info(f"Configuration:")
    logger.info(f"  RabbitMQ Host: {rabbitmq_host}")
    logger.info(f"  RabbitMQ Port: {rabbitmq_port}")
    logger.info(f"  Username: {username}")
    logger.info(f"  StatefulSet Name: {statefulset_name}")
    logger.info(f"  Replicas: {replicas}")
    logger.info(f"  Virtual Host: {args.vhost}")
    
    # Connect to RabbitMQ with retry logic
    initializer = None
    for attempt in range(args.retry_attempts):
        try:
            initializer = RabbitMQQueueInitializer(
                host=rabbitmq_host,
                port=rabbitmq_port,
                username=username,
                password=password,
                vhost=args.vhost
            )
            # Test connection
            initializer._make_request("GET", "overview")
            logger.info("✓ Connected to RabbitMQ")
            break
        except Exception as e:
            if attempt < args.retry_attempts - 1:
                logger.warning(
                    f"Connection attempt {attempt + 1}/{args.retry_attempts} failed: {e}"
                )
                logger.info(f"Retrying in {args.retry_delay} seconds...")
                time.sleep(args.retry_delay)
            else:
                logger.error(f"Failed to connect to RabbitMQ after {args.retry_attempts} attempts")
                sys.exit(1)
    
    # Create or delete queues
    queue_names = [f"{statefulset_name}-{i}" for i in range(replicas)]
    
    if args.dry_run:
        action = "would delete" if args.delete else "would create"
        logger.info(f"\n[DRY RUN] {action.capitalize()} the following queues:")
        for queue_name in queue_names:
            logger.info(f"  - {queue_name}")
        return
    
    logger.info(f"\n{'Deleting' if args.delete else 'Creating'} queues:")
    successful = 0
    failed = 0
    
    for queue_name in queue_names:
        if args.delete:
            if initializer.delete_queue(queue_name):
                successful += 1
            else:
                failed += 1
        else:
            # Check if queue already exists
            if initializer.queue_exists(queue_name):
                logger.info(f"✓ Queue '{queue_name}' already exists")
                successful += 1
            else:
                if initializer.create_queue(queue_name):
                    successful += 1
                else:
                    failed += 1
    
    logger.info(f"\nSummary:")
    logger.info(f"  Successful: {successful}/{len(queue_names)}")
    logger.info(f"  Failed: {failed}/{len(queue_names)}")
    
    if failed > 0:
        sys.exit(1)


if __name__ == "__main__":
    import urllib.parse
    main()
