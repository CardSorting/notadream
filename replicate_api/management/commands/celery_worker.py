import os
import signal
import subprocess
import threading
from django.core.management.base import BaseCommand
from django.conf import settings


class Command(BaseCommand):
    help = 'Start Celery worker'

    def add_arguments(self, parser):
        parser.add_argument(
            '--loglevel',
            default='info',
            help='Set the logging level for the worker (default: info)'
        )
        parser.add_argument(
            '--concurrency',
            type=int,
            default=1,
            help='Number of concurrent worker processes (default: 1)'
        )

    def handle(self, *args, **options):
        loglevel = options['loglevel']
        concurrency = options['concurrency']
        
        # Build the celery worker command
        cmd = [
            'celery',
            '-A', 'replicate_backend',
            'worker',
            '--loglevel', loglevel,
            '--concurrency', str(concurrency)
        ]
        
        self.stdout.write(
            self.style.SUCCESS(f'Starting Celery worker with command: {" ".join(cmd)}')
        )
        
        try:
            # Start the Celery worker process
            process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            
            # Handle graceful shutdown
            def signal_handler(signum, frame):
                self.stdout.write(self.style.WARNING('Shutting down Celery worker...'))
                process.terminate()
                process.wait()
                self.stdout.write(self.style.SUCCESS('Celery worker stopped'))
            
            signal.signal(signal.SIGINT, signal_handler)
            signal.signal(signal.SIGTERM, signal_handler)
            
            # Stream output
            for line in process.stdout:
                self.stdout.write(line.rstrip())
            
            process.wait()
            
        except FileNotFoundError:
            self.stdout.write(
                self.style.ERROR(
                    'Celery not found. Make sure it is installed: pip install celery'
                )
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error starting Celery worker: {e}')
            )