#!/usr/bin/env python3
"""
Startup script for Django + Celery development server
Usage: python start_server.py [--port 8000] [--host 127.0.0.1]
"""

import os
import sys
import subprocess
import signal
import threading
import time
import argparse


def start_celery_worker(loglevel='info', concurrency=1):
    """Start Celery worker in background"""
    cmd = [
        sys.executable, 'manage.py', 'celery_worker',
        '--loglevel', loglevel,
        '--concurrency', str(concurrency)
    ]
    
    print(f"🚀 Starting Celery worker: {' '.join(cmd)}")
    
    try:
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            preexec_fn=os.setsid
        )
        
        def stream_output():
            for line in process.stdout:
                print(f"[CELERY] {line.rstrip()}")
        
        threading.Thread(target=stream_output, daemon=True).start()
        return process
        
    except Exception as e:
        print(f"❌ Error starting Celery worker: {e}")
        return None


def start_django_server(host='127.0.0.1', port='8000'):
    """Start Django development server"""
    cmd = [sys.executable, 'manage.py', 'runserver', f'{host}:{port}']
    
    print(f"🌐 Starting Django server: {' '.join(cmd)}")
    
    try:
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            preexec_fn=os.setsid
        )
        
        def stream_output():
            for line in process.stdout:
                print(f"[DJANGO] {line.rstrip()}")
        
        threading.Thread(target=stream_output, daemon=True).start()
        return process
        
    except Exception as e:
        print(f"❌ Error starting Django server: {e}")
        return None


def main():
    parser = argparse.ArgumentParser(description='Start Django + Celery development server')
    parser.add_argument('--port', default='8000', help='Django server port (default: 8000)')
    parser.add_argument('--host', default='127.0.0.1', help='Django server host (default: 127.0.0.1)')
    parser.add_argument('--celery-loglevel', default='info', help='Celery log level (default: info)')
    parser.add_argument('--celery-concurrency', type=int, default=1, help='Celery concurrency (default: 1)')
    
    args = parser.parse_args()
    
    processes = []
    
    def cleanup(signum=None, frame=None):
        print("\n🛑 Shutting down services...")
        
        for name, process in processes:
            if process and process.poll() is None:
                try:
                    print(f"Stopping {name}...")
                    os.killpg(os.getpgid(process.pid), signal.SIGTERM)
                    process.wait(timeout=5)
                    print(f"✅ {name} stopped")
                except Exception as e:
                    print(f"⚠️ Error stopping {name}: {e}")
        
        print("✨ All services stopped")
        sys.exit(0)
    
    # Set up signal handlers
    signal.signal(signal.SIGINT, cleanup)
    signal.signal(signal.SIGTERM, cleanup)
    
    print("🎯 Starting Replicate Backend Services...")
    print("=" * 50)
    
    # Start Celery worker
    celery_process = start_celery_worker(
        loglevel=args.celery_loglevel,
        concurrency=args.celery_concurrency
    )
    if celery_process:
        processes.append(('Celery Worker', celery_process))
    
    # Give Celery a moment to start
    time.sleep(3)
    
    # Start Django server
    django_process = start_django_server(host=args.host, port=args.port)
    if django_process:
        processes.append(('Django Server', django_process))
    
    if not processes:
        print("❌ Failed to start any services")
        return
    
    print("=" * 50)
    print(f"🎉 Services started successfully!")
    print(f"📡 Django API: http://{args.host}:{args.port}")
    print(f"🔧 Admin: http://{args.host}:{args.port}/admin/")
    print("Press Ctrl+C to stop all services")
    print("=" * 50)
    
    # Keep the main process alive and monitor subprocesses
    try:
        while True:
            # Check if any process has died
            for name, process in processes[:]:
                if process.poll() is not None:
                    print(f"⚠️ {name} has stopped unexpectedly")
                    processes.remove((name, process))
            
            if not processes:
                print("❌ All services have stopped")
                break
                
            time.sleep(1)
    except KeyboardInterrupt:
        cleanup()


if __name__ == '__main__':
    main()