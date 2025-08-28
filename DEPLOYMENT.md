# Production Deployment Guide

## Overview

This Django application uses a custom Celery broker to work with Upstash Redis REST API for production deployment. The configuration automatically switches between development (local Redis) and production (Upstash Redis) based on environment variables.

## Environment Variables

### Required for Production

1. **Django Settings:**
   - `DJANGO_ENV=production` - Enables production mode
   - `SECRET_KEY` - Your Django secret key
   - `DEBUG=False` - Disables debug mode
   - `ALLOWED_HOSTS` - Comma-separated list of allowed hosts

2. **Upstash Redis:**
   - `UPSTASH_REDIS_REST_URL` - Your Upstash Redis REST endpoint
   - `UPSTASH_REDIS_REST_TOKEN` - Your Upstash Redis authentication token

3. **Database:**
   - `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`

4. **Other Services:**
   - `REPLICATE_API_TOKEN` - For AI model integration
   - `B2_ENDPOINT`, `B2_REGION`, `B2_BUCKET`, etc. - For file storage
   - `CORS_ALLOWED_ORIGINS` - Comma-separated frontend URLs

### Setting Up Environment Variables

Copy `.env.production.example` to `.env` and fill in your actual values:

```bash
cp .env.production.example .env
# Edit .env with your production values
```

## Deployment Steps

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Database Setup

```bash
python manage.py migrate
python manage.py collectstatic --noinput
```

### 3. Start Celery Worker

For production, start the Celery worker that will use the Upstash Redis broker:

```bash
# Start Celery worker
celery -A replicate_backend worker --loglevel=info

# Start Celery beat (if using scheduled tasks)
celery -A replicate_backend beat --loglevel=info
```

### 4. Start Django Application

```bash
# Using gunicorn (recommended for production)
gunicorn replicate_backend.wsgi:application --bind 0.0.0.0:8000

# Or using Django's development server (not recommended for production)
python manage.py runserver 0.0.0.0:8000
```

## How the Custom Broker Works

### Development Mode
- Uses standard Redis protocol with local Redis server
- Broker URL: `redis://localhost:6379/0`

### Production Mode
- Automatically detects production environment via `DJANGO_ENV=production` or `DEBUG=False`
- Uses custom `UpstashRedisBroker` class that communicates with Upstash via REST API
- Implements message queuing using Redis lists
- Handles task serialization/deserialization automatically

### Key Features

1. **Automatic Environment Detection:**
   - Switches between local Redis and Upstash based on settings
   - No code changes needed for deployment

2. **REST API Integration:**
   - Uses Upstash's REST API instead of Redis protocol
   - Handles authentication via Bearer token
   - Implements proper error handling and timeouts

3. **Message Persistence:**
   - Messages stored in Redis lists for reliability
   - Supports task acknowledgment and basic error handling

4. **Production Optimizations:**
   - Configures worker prefetch multiplier
   - Enables late task acknowledgment
   - Sets appropriate timeouts and logging

## Monitoring and Troubleshooting

### Check Celery Status

```bash
# Check worker status
celery -A replicate_backend inspect active

# Check registered tasks
celery -A replicate_backend inspect registered

# Test with debug task
python manage.py shell
>>> from replicate_backend.celery import debug_task
>>> result = debug_task.delay()
>>> result.get()
```

### Common Issues

1. **Connection Errors:**
   - Verify `UPSTASH_REDIS_REST_URL` and `UPSTASH_REDIS_REST_TOKEN`
   - Check network connectivity to Upstash

2. **Permission Errors:**
   - Upstash free tier has limited command permissions
   - Required commands: `LPUSH`, `RPOP`, `LLEN`, `DEL` for message queuing
   - Consider upgrading to a paid Upstash plan for full Redis command access
   - Alternative: Use a different Redis provider with full access

3. **Task Not Executing:**
   - Ensure Celery worker is running
   - Check worker logs for errors
   - Verify task registration with `inspect registered`
   - If permission errors occur, the system falls back to database-only mode

4. **Environment Detection:**
   - Confirm `DJANGO_ENV=production` is set
   - Or ensure `DEBUG=False` in production

## Upstash Redis Configuration

### Free Tier Limitations
Upstash Redis free tier has restricted command permissions. If you encounter permission errors:

1. **Upgrade Options:**
   - Upgrade to Upstash Pro plan for full Redis command access
   - Use a different Redis provider (e.g., Redis Cloud, AWS ElastiCache)

2. **Alternative Configuration:**
   - For testing: Set `DJANGO_ENV=development` to use local Redis
   - Use database-only mode for task results (already configured)

3. **Checking Permissions:**
   ```bash
   # Test your Upstash permissions
   curl -X POST "$UPSTASH_REDIS_REST_URL/ping" \
        -H "Authorization: Bearer $UPSTASH_REDIS_REST_TOKEN"
   ```

## Performance Considerations

- The REST API has higher latency than native Redis protocol
- Consider using connection pooling for high-throughput applications
- Monitor Upstash Redis usage and scale as needed
- Adjust `CELERY_WORKER_PREFETCH_MULTIPLIER` based on your workload

## Security Notes

- Never commit actual credentials to version control
- Use environment variables for all sensitive configuration
- Ensure HTTPS for all production endpoints
- Regularly rotate API tokens and credentials