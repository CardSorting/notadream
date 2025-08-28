"""
Custom Celery transport for Upstash Redis using REST API
"""
import json
import uuid
import time
import base64
from typing import Any, Dict, List, Optional
import requests
from kombu.transport.base import Transport, Message
from kombu.utils.url import _parse_url
from django.conf import settings


class UpstashRedisTransport(Transport):
    """Custom Kombu transport that uses Upstash Redis REST API"""
    
    driver_type = 'upstash'
    driver_name = 'upstash'
    
    def __init__(self, client, **kwargs):
        self.rest_url = settings.UPSTASH_REDIS_REST_URL
        self.token = settings.UPSTASH_REDIS_REST_TOKEN
        self.headers = {
            'Authorization': f'Bearer {self.token}',
            'Content-Type': 'application/json'
        }
        super().__init__(client, **kwargs)
    
    def _make_request(self, command: str, *args) -> Any:
        """Make a request to Upstash Redis REST API"""
        url = f"{self.rest_url.rstrip('/')}/{command}"
        if args:
            url += "/" + "/".join(str(arg) for arg in args)
        
        try:
            response = requests.post(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            result = response.json()
            
            # Check for permission errors
            if 'error' in result and 'NOPERM' in result['error']:
                print(f"⚠️  Upstash permission error for {command}: {result['error']}")
                print("💡 Check your Upstash Redis permissions or upgrade your plan")
                return None
                
            return result.get('result')
        except requests.exceptions.RequestException as e:
            print(f"❌ Upstash Redis request failed: {e}")
            return None
    
    def create_channel(self, connection):
        """Create a channel for this transport"""
        return UpstashChannel(self, connection)
    
    def drain_events(self, connection, timeout=None):
        """Process events from the transport"""
        # This is called by Celery to check for new messages
        return connection.channel().drain_events(timeout=timeout)


class UpstashChannel:
    """Channel implementation for Upstash Redis transport"""
    
    def __init__(self, transport, connection):
        self.transport = transport
        self.connection = connection
        self._queues = {}
    
    def _make_request(self, command: str, *args) -> Any:
        """Delegate to transport's request method"""
        return self.transport._make_request(command, *args)
    
    def basic_publish(self, message, exchange, routing_key, **kwargs):
        """Publish a message to the queue"""
        message_id = str(uuid.uuid4())
        message_data = {
            'id': message_id,
            'body': base64.b64encode(message['body'].encode('utf-8')).decode('utf-8'),
            'routing_key': routing_key,
            'timestamp': time.time(),
            'properties': message.get('properties', {}),
        }
        
        # Store message in a list (queue)
        queue_key = f"celery:{routing_key}"
        self._make_request('LPUSH', queue_key, json.dumps(message_data))
    
    def basic_get(self, queue, no_ack=False):
        """Get a message from the queue"""
        queue_key = f"celery:{queue}"
        
        # Use RPOP for non-blocking pop
        result = self._make_request('RPOP', queue_key)
        
        if not result:
            return None
            
        try:
            message_data = json.loads(result)
            body = base64.b64decode(message_data['body'].encode('utf-8')).decode('utf-8')
            
            msg = Message(
                body=body,
                delivery_info={
                    'routing_key': message_data['routing_key'],
                    'exchange': '',
                    'consumer_tag': None,
                    'delivery_tag': message_data['id'],
                },
                properties=message_data.get('properties', {})
            )
            
            return msg
        except (json.JSONDecodeError, KeyError, ValueError) as e:
            print(f"Failed to decode message: {e}")
            return None
    
    def basic_ack(self, delivery_tag):
        """Acknowledge a message"""
        # Message was already removed from queue, nothing to do
        pass
    
    def basic_reject(self, delivery_tag, requeue=True):
        """Reject a message"""
        # For simplicity, we don't implement requeuing
        pass
    
    def queue_declare(self, queue, **kwargs):
        """Declare a queue"""
        # Redis doesn't need explicit queue declaration
        self._queues[queue] = True
        return queue, 0, 0
    
    def queue_delete(self, queue, **kwargs):
        """Delete a queue"""
        queue_key = f"celery:{queue}"
        result = self._make_request('DEL', queue_key)
        if queue in self._queues:
            del self._queues[queue]
        return result or 0
    
    def queue_purge(self, queue):
        """Purge all messages from a queue"""
        queue_key = f"celery:{queue}"
        size = self._make_request('LLEN', queue_key) or 0
        self._make_request('DEL', queue_key)
        return size
    
    def exchange_declare(self, exchange, **kwargs):
        """Declare an exchange (no-op for Redis)"""
        pass
    
    def close(self):
        """Close the channel"""
        pass
    
    def drain_events(self, timeout=None):
        """Check for new messages (used by worker)"""
        # This method should block and wait for messages
        # For simplicity, we'll return immediately
        # In a real implementation, you'd want to implement blocking here
        pass


class UpstashRedisResultBackend:
    """Custom result backend for Upstash Redis"""
    
    def __init__(self):
        self.rest_url = settings.UPSTASH_REDIS_REST_URL
        self.token = settings.UPSTASH_REDIS_REST_TOKEN
        self.headers = {
            'Authorization': f'Bearer {self.token}',
            'Content-Type': 'application/json'
        }
    
    def _make_request(self, command: str, *args) -> Any:
        """Make a request to Upstash Redis REST API"""
        url = f"{self.rest_url.rstrip('/')}/{command}"
        if args:
            url += "/" + "/".join(str(arg) for arg in args)
        
        try:
            response = requests.post(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            result = response.json()
            
            # Check for permission errors
            if 'error' in result and 'NOPERM' in result['error']:
                print(f"⚠️  Upstash permission error for {command}: {result['error']}")
                print("💡 Check your Upstash Redis permissions or upgrade your plan")
                return None
                
            return result.get('result')
        except requests.exceptions.RequestException as e:
            print(f"❌ Upstash Redis request failed: {e}")
            return None
    
    def get(self, task_id: str) -> Any:
        """Get task result"""
        key = f"celery-task-meta-{task_id}"
        result = self._make_request('GET', key)
        if result:
            try:
                return json.loads(result)
            except json.JSONDecodeError:
                return result
        return None
    
    def set(self, task_id: str, result: Any, **kwargs) -> None:
        """Set task result"""
        key = f"celery-task-meta-{task_id}"
        if isinstance(result, (dict, list)):
            result_data = json.dumps(result)
        else:
            result_data = str(result)
        
        # Set with expiration (24 hours by default)
        expire_time = kwargs.get('expire', 24 * 60 * 60)
        self._make_request('SETEX', key, expire_time, result_data)
    
    def delete(self, task_id: str) -> None:
        """Delete task result"""
        key = f"celery-task-meta-{task_id}"
        self._make_request('DEL', key)