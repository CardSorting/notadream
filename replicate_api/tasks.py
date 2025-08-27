from celery import shared_task
from django.conf import settings
import replicate
import os
from .models import ReplicateRequest


@shared_task(bind=True)
def process_replicate_request(self, request_id):
    try:
        request_obj = ReplicateRequest.objects.get(id=request_id)
        
        request_obj.status = 'processing'
        request_obj.save()
        
        client = replicate.Client(api_token=settings.REPLICATE_API_TOKEN)
        
        input_data = {
            "prompt": request_obj.prompt,
            "image_input": request_obj.image_urls
        }
        
        output = client.run(request_obj.model_name, input=input_data)
        
        if hasattr(output, 'url'):
            result_url = output.url()
        else:
            result_url = str(output)
        
        request_obj.result_url = result_url
        request_obj.status = 'completed'
        request_obj.save()
        
        return {
            'status': 'completed',
            'request_id': str(request_id),
            'result_url': result_url
        }
        
    except ReplicateRequest.DoesNotExist:
        return {
            'status': 'failed',
            'error': 'Request not found',
            'request_id': str(request_id)
        }
    except Exception as e:
        try:
            request_obj = ReplicateRequest.objects.get(id=request_id)
            request_obj.status = 'failed'
            request_obj.error_message = str(e)
            request_obj.save()
        except:
            pass
        
        return {
            'status': 'failed',
            'error': str(e),
            'request_id': str(request_id)
        }


@shared_task
def download_replicate_result(request_id, filename=None):
    try:
        replicate_request = ReplicateRequest.objects.get(id=request_id)
        
        if replicate_request.status != 'completed' or not replicate_request.result_url:
            return {
                'status': 'failed',
                'error': 'Request not completed or no result available'
            }
        
        client = replicate.Client(api_token=settings.REPLICATE_API_TOKEN)
        
        output = client.get(replicate_request.result_url)
        
        if not filename:
            filename = f"output_{request_id}.jpg"
        
        filepath = os.path.join(settings.MEDIA_ROOT, filename)
        
        os.makedirs(settings.MEDIA_ROOT, exist_ok=True)
        
        with open(filepath, "wb") as file:
            file.write(output.read())
        
        return {
            'status': 'completed',
            'filename': filename,
            'filepath': filepath
        }
        
    except ReplicateRequest.DoesNotExist:
        return {
            'status': 'failed',
            'error': 'Request not found'
        }
    except Exception as e:
        return {
            'status': 'failed',
            'error': str(e)
        }