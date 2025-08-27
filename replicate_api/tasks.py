from celery import shared_task
from django.conf import settings
import replicate
import os
from .models import ReplicateRequest, MockupRequest
from .storage import BackblazeB2Storage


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
        
        try:
            b2_storage = BackblazeB2Storage()
            file_name = f"replicate_output_{request_id}.jpg"
            b2_url = b2_storage.upload_from_url(result_url, file_name)
            request_obj.b2_file_url = b2_url
        except Exception as e:
            print(f"Failed to upload to B2: {e}")
        
        request_obj.status = 'completed'
        request_obj.save()
        
        # Update any associated MockupRequest
        try:
            mockup_request = MockupRequest.objects.get(replicate_request=request_obj)
            mockup_request.status = 'completed'
            mockup_request.mockup_url = result_url
            mockup_request.b2_mockup_url = request_obj.b2_file_url
            mockup_request.save()
            
            # Create gallery entry for completed mockup
            from .models import MockupGallery
            MockupGallery.objects.get_or_create(
                mockup_request=mockup_request,
                defaults={'is_public': True}
            )
        except MockupRequest.DoesNotExist:
            pass
        
        return {
            'status': 'completed',
            'request_id': str(request_id),
            'result_url': result_url,
            'b2_file_url': request_obj.b2_file_url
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
            
            # Update any associated MockupRequest
            try:
                mockup_request = MockupRequest.objects.get(replicate_request=request_obj)
                mockup_request.status = 'failed'
                mockup_request.error_message = str(e)
                mockup_request.save()
            except MockupRequest.DoesNotExist:
                pass
        except:
            pass
        
        return {
            'status': 'failed',
            'error': str(e),
            'request_id': str(request_id)
        }


@shared_task
def upload_to_b2(request_id, file_url=None):
    """
    Task to upload existing files to Backblaze B2
    """
    try:
        request_obj = ReplicateRequest.objects.get(id=request_id)
        
        if not file_url:
            file_url = request_obj.result_url
            
        if not file_url:
            return {
                'status': 'failed',
                'error': 'No file URL provided'
            }
        
        b2_storage = BackblazeB2Storage()
        file_name = f"replicate_output_{request_id}.jpg"
        
        b2_url = b2_storage.upload_from_url(file_url, file_name)
        
        request_obj.b2_file_url = b2_url
        request_obj.save()
        
        return {
            'status': 'completed',
            'request_id': str(request_id),
            'b2_file_url': b2_url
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