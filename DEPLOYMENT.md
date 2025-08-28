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

2. **Redis Cloud:**
   - `REDIS_URL` - Your Redis Cloud connection URL (format: redis://default:password@host:port)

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

## How Redis Integration Works

### Development Mode
- Uses standard Redis protocol with local Redis server
- Broker URL: `redis://localhost:6379/0`

### Production Mode
- Automatically detects production environment via `DJANGO_ENV=production` or `DEBUG=False`
- Uses Redis Cloud with standard Redis protocol
- Full Redis command support (LPUSH, RPOP, etc.)
- High availability and public internet access

### Key Features

1. **Automatic Environment Detection:**
   - Switches between local Redis and Upstash based on settings
   - No code changes needed for deployment

2. **Standard Redis Protocol:**
   - Uses native Redis commands (LPUSH, RPOP, SET, GET)
   - Full compatibility with all Celery features
   - No custom transport layer needed

3. **Redis Cloud Benefits:**
   - 30MB free tier (sufficient for task queuing)
   - Public internet access from anywhere
   - High availability and performance
   - Full Redis command support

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
   - Verify `REDIS_URL` is correctly set in environment variables
   - Check network connectivity to Redis Cloud
   - Test connection: `redis-cli -u $REDIS_URL ping`

2. **Task Not Executing:**
   - Ensure Celery worker is running: `celery -A replicate_backend worker --loglevel=info`
   - Check worker logs for errors
   - Verify task registration with `inspect registered`

3. **Environment Detection:**
   - Confirm `DJANGO_ENV=production` is set
   - Or ensure `DEBUG=False` in production

4. **Redis Cloud Issues:**
   - Check Redis Cloud dashboard for connection limits
   - Monitor memory usage (30MB limit on free tier)
   - Verify database is active and running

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