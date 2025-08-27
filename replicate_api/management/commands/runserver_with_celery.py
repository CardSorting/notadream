import os
import signal
import subprocess
import threading
import time
from django.core.management.base import BaseCommand
from django.core.management import call_command
from django.conf import settings


class Command(BaseCommand):
    help = 'Start Django development server with Celery worker'

    def add_arguments(self, parser):
        parser.add_argument(
            '--port',
            default='8000',
            help='Port to run Django server on (default: 8000)'
        )
        parser.add_argument(
            '--host',
            default='127.0.0.1',
            help='Host to bind Django server to (default: 127.0.0.1)'
        )
        parser.add_argument(
            '--celery-loglevel',
            default='info',
            help='Celery worker log level (default: info)'
        )
        parser.add_argument(
            '--celery-concurrency',
            type=int,
            default=1,
            help='Number of concurrent Celery worker processes (default: 1)'
        )

    def handle(self, *args, **options):
        port = options['port']
        host = options['host']
        celery_loglevel = options['celery_loglevel']
        celery_concurrency = options['celery_concurrency']
        
        processes = []
        
        def start_celery_worker():
            cmd = [
                'celery',
                '-A', 'replicate_backend',
                'worker',
                '--loglevel', celery_loglevel,
                '--concurrency', str(celery_concurrency)
            ]
            
            self.stdout.write(
                self.style.SUCCESS(f'Starting Celery worker: {" ".join(cmd)}')
            )
            
            try:
                process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    preexec_fn=os.setsid
                )
                processes.append(('celery', process))
                
                # Stream Celery output with prefix
                for line in process.stdout:
                    self.stdout.write(f'[CELERY] {line.rstrip()}')
                    
            except FileNotFoundError:
                self.stdout.write(
                    self.style.ERROR('Celery not found. Make sure it is installed.')
                )
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'Error starting Celery worker: {e}')
                )
        
        def start_django_server():
            self.stdout.write(
                self.style.SUCCESS(f'Starting Django server on {host}:{port}')
            )
            
            try:
                # Use Django's runserver command
                from django.core.management.commands.runserver import Command as RunServerCommand
                server_cmd = RunServerCommand()
                server_cmd.stdout = self.stdout
                server_cmd.stderr = self.stderr
                server_cmd.style = self.style
                server_cmd.handle(addrport=f'{host}:{port}', verbosity=1)
                
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'Error starting Django server: {e}')
                )
        
        # Start Celery worker in a separate thread
        celery_thread = threading.Thread(target=start_celery_worker, daemon=True)
        celery_thread.start()
        
        # Give Celery a moment to start
        time.sleep(2)
        
        def signal_handler(signum, frame):
            self.stdout.write(self.style.WARNING('Shutting down services...'))
            
            # Terminate all processes
            for name, process in processes:
                try:
                    self.stdout.write(f'Stopping {name}...')
                    os.killpg(os.getpgid(process.pid), signal.SIGTERM)
                    process.wait(timeout=5)
                except Exception as e:
                    self.stdout.write(f'Error stopping {name}: {e}')
            
            self.stdout.write(self.style.SUCCESS('All services stopped'))
            exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        # Start Django server (this blocks)
        try:
            start_django_server()
        except KeyboardInterrupt:
            signal_handler(signal.SIGINT, None)