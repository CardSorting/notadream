"""
Custom Celery broker for Upstash Redis using REST API
"""
import json
import uuid
import time
import base64
from typing import Any, Dict, List, Optional
import requests
from celery.brokers.base import Broker
from kombu.transport.base import Message
from django.conf import settings


class UpstashRedisBroker(Broker):
    """Custom Celery broker that uses Upstash Redis REST API"""
    
    def __init__(self, url=None, **kwargs):
        self.rest_url = settings.UPSTASH_REDIS_REST_URL
        self.token = settings.UPSTASH_REDIS_REST_TOKEN
        self.headers = {
            'Authorization': f'Bearer {self.token}',
            'Content-Type': 'application/json'
        }
        super().__init__(url, **kwargs)
    
    def _make_request(self, command: str, *args) -> Any:
        """Make a request to Upstash Redis REST API"""
        url = f"{self.rest_url.rstrip('/')}/{command}"
        if args:
            url += "/" + "/".join(str(arg) for arg in args)
        
        try:
            response = requests.post(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            return response.json().get('result')
        except requests.exceptions.RequestException as e:
            print(f"Upstash Redis request failed: {e}")
            return None
    
    def _publish(self, body: bytes, routing_key: str, **kwargs) -> None:
        """Publish a message to the queue"""
        message_id = str(uuid.uuid4())
        message_data = {
            'id': message_id,
            'body': base64.b64encode(body).decode('utf-8'),
            'routing_key': routing_key,
            'timestamp': time.time(),
            **kwargs
        }
        
        # Store message in a list (queue)
        queue_key = f"celery:{routing_key}"
        self._make_request('LPUSH', queue_key, json.dumps(message_data))
    
    def _get(self, queue: str) -> Optional[Message]:
        """Get a message from the queue"""
        queue_key = f"celery:{queue}"
        
        # Use BRPOP with timeout for blocking pop
        result = self._make_request('BRPOP', queue_key, 1)
        
        if not result:
            return None
            
        try:
            # BRPOP returns [queue_name, message]
            if isinstance(result, list) and len(result) == 2:
                message_json = result[1]
            else:
                message_json = result
                
            message_data = json.loads(message_json)
            body = base64.b64decode(message_data['body'].encode('utf-8'))
            
            return Message(
                body=body,
                delivery_info={
                    'routing_key': message_data['routing_key'],
                    'exchange': '',
                    'consumer_tag': None,
                    'delivery_tag': message_data['id'],
                }
            )
        except (json.JSONDecodeError, KeyError, ValueError) as e:
            print(f"Failed to decode message: {e}")
            return None
    
    def _put(self, queue: str, message: Dict[str, Any], **kwargs) -> None:
        """Put a message into the queue"""
        message_id = str(uuid.uuid4())
        message_data = {
            'id': message_id,
            'body': base64.b64encode(message['body']).decode('utf-8'),
            'routing_key': queue,
            'timestamp': time.time(),
        }
        
        queue_key = f"celery:{queue}"
        self._make_request('LPUSH', queue_key, json.dumps(message_data))
    
    def _size(self, queue: str) -> int:
        """Get the size of a queue"""
        queue_key = f"celery:{queue}"
        result = self._make_request('LLEN', queue_key)
        return result if result is not None else 0
    
    def _purge(self, queue: str) -> int:
        """Purge all messages from a queue"""
        queue_key = f"celery:{queue}"
        size = self._size(queue)
        self._make_request('DEL', queue_key)
        return size
    
    def _delete(self, queue: str, **kwargs) -> None:
        """Delete a queue"""
        queue_key = f"celery:{queue}"
        self._make_request('DEL', queue_key)
    
    def basic_ack(self, delivery_tag: str) -> None:
        """Acknowledge a message"""
        # For REST API, we don't need to do anything special
        # The message was already removed from the queue
        pass
    
    def basic_reject(self, delivery_tag: str, requeue: bool = True) -> None:
        """Reject a message"""
        if requeue:
            # For simplicity, we won't implement requeuing
            # In production, you might want to add this to a dead letter queue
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
            return response.json().get('result')
        except requests.exceptions.RequestException as e:
            print(f"Upstash Redis request failed: {e}")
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