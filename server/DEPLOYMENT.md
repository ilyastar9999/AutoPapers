# AutoPapers Server - Deployment Guide

## Deployment Options

### Option 1: Local Development (Windows/Linux/macOS)

**Best for**: Personal use, small teams, testing

**Steps**:
1. Navigate to the `server` directory
2. Run `run.bat` (Windows) or `bash run.sh` (Linux/macOS)
3. Access at `http://localhost:5000`

**Advantages**:
- Simple setup
- No additional software required
- Easy debugging

**Disadvantages**:
- Only accessible on local machine
- Limited concurrent users
- Stops when terminal closes

---

### Option 2: Local Network Deployment

**Best for**: Teams in the same office/network

**Steps**:
1. Find your computer's IP address
   - Windows: `ipconfig`
   - Linux/macOS: `ifconfig`

2. Edit `app.py` - already configured for 0.0.0.0:5000

3. Start the server using `run.bat` or `run.sh`

4. Other computers access via: `http://YOUR_IP:5000`

**Advantages**:
- Multiple users from different machines
- No additional software
- Easy setup

**Disadvantages**:
- Limited security
- Not suitable for internet access
- Server stops when terminal closes

---

### Option 3: Docker Container

**Best for**: Consistent environments, easy scaling, production

**Requirements**:
- Docker installed and running

**Steps**:

1. **Build the image**:
   ```bash
   docker build -t autopapers-server .
   ```

2. **Run using Docker**:
   ```bash
   docker run -p 5000:5000 -v $(pwd)/uploads:/app/uploads -v $(pwd)/results:/app/results autopapers-server
   ```

3. **Or use Docker Compose** (recommended):
   ```bash
   docker-compose up -d
   ```

4. Access at `http://localhost:5000`

**Stop the container**:
```bash
docker-compose down
```

**View logs**:
```bash
docker-compose logs -f
```

**Advantages**:
- Consistent environment
- Easy to deploy to servers
- Production-ready
- Easy scaling

**Disadvantages**:
- Requires Docker installation
- Slightly higher resource usage
- More complex setup

---

### Option 4: Gunicorn (Production Web Server)

**Best for**: Serious production deployment

**Installation**:
```bash
pip install gunicorn
```

**Run with Gunicorn**:
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

**Parameters**:
- `-w 4`: Number of worker processes (adjust based on CPU cores)
- `-b 0.0.0.0:5000`: Bind to all interfaces on port 5000

**With logging**:
```bash
gunicorn -w 4 -b 0.0.0.0:5000 \
  --access-logfile access.log \
  --error-logfile error.log \
  app:app
```

**Advantages**:
- Production-grade performance
- Multi-process handling
- Logging support
- Stable and reliable

**Disadvantages**:
- More complex setup
- Requires understanding of WSGI

---

### Option 5: Windows Service

**Best for**: Windows servers that run 24/7

**Using NSSM (Non-Sucking Service Manager)**:

1. Download NSSM from: http://nssm.cc/download

2. Extract and open Command Prompt as Administrator

3. Install service:
   ```
   nssm install AutoPapersServer C:\path\to\python.exe C:\path\to\server\app.py
   ```

4. Start service:
   ```
   nssm start AutoPapersServer
   ```

5. Stop service:
   ```
   nssm stop AutoPapersServer
   ```

6. View status:
   ```
   nssm status AutoPapersServer
   ```

---

### Option 6: Cloud Deployment

**Best for**: Internet access, high availability, scaling

**Supported Platforms**:
- Heroku
- AWS (EC2, ECS, Elastic Beanstalk)
- Google Cloud
- Azure
- DigitalOcean
- Replit

**Example - Heroku**:

1. Create `Procfile`:
   ```
   web: gunicorn app:app
   ```

2. Install Heroku CLI and login:
   ```bash
   heroku login
   heroku create your-app-name
   ```

3. Deploy:
   ```bash
   git push heroku main
   ```

4. Access: `https://your-app-name.herokuapp.com`

---

## Performance Tuning

### For High Load

1. **Increase Gunicorn workers**:
   ```bash
   gunicorn -w 8 -b 0.0.0.0:5000 app:app
   ```

2. **Add caching** (nginx):
   ```nginx
   proxy_cache_path /var/cache/nginx levels=1:2 keys_zone=my_cache:10m;
   
   server {
       location / {
           proxy_cache my_cache;
           proxy_pass http://localhost:5000;
       }
   }
   ```

3. **Use load balancer** (nginx):
   ```nginx
   upstream autopapers {
       server localhost:5000;
       server localhost:5001;
       server localhost:5002;
   }
   ```

### For Large Files

1. **Increase upload limit** in `app.py`:
   ```python
   app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB
   ```

2. **Use reverse proxy** with buffering

3. **Add SSD storage** for temp files

---

## Security Considerations

### Important for Production

1. **Set Flask to production mode**:
   ```bash
   export FLASK_ENV=production
   ```

2. **Use HTTPS** with SSL certificates
   - Self-signed for internal use
   - Let's Encrypt for public access

3. **Restrict file uploads**:
   - Limit file types
   - Scan for malware
   - Implement rate limiting

4. **Add authentication**:
   ```python
   from flask_httpauth import HTTPBasicAuth
   auth = HTTPBasicAuth()
   
   @app.route('/api/generate')
   @auth.login_required
   def generate_badges():
       # ...
   ```

5. **Network security**:
   - Use firewall
   - Restrict access by IP
   - VPN for remote access

6. **Keep dependencies updated**:
   ```bash
   pip list --outdated
   pip install --upgrade pip
   ```

---

## Monitoring & Logging

### Set Up Logging

Create `logging_config.py`:
```python
import logging
import logging.handlers

handler = logging.handlers.RotatingFileHandler(
    'autopapers.log',
    maxBytes=10485760,  # 10MB
    backupCount=5
)
logging.basicConfig(
    handlers=[handler],
    level=logging.INFO
)
```

### Monitor Performance

- Use `top` or `htop` for resource usage
- Monitor disk space in uploads/results folders
- Watch error logs for issues
- Use monitoring tools: Prometheus, Datadog, New Relic

---

## Backup Strategy

1. **Daily backups** of results folder
2. **Version control** for configuration
3. **Archive** old results monthly
4. **Document** custom modifications

---

## Troubleshooting Deployments

### Port Already in Use
```bash
# Windows
netstat -ano | findstr :5000

# Linux
lsof -i :5000
```

### Permission Denied
```bash
# Linux/macOS
sudo chown -R $USER:$USER /path/to/server
chmod -R 755 /path/to/server
```

### Memory Issues
```bash
# Monitor memory usage
docker stats

# Limit memory in docker-compose
services:
  autopapers:
    deploy:
      resources:
        limits:
          memory: 1G
```

---

## Recommended Production Setup

For best reliability and performance:

```
Internet
    ↓
Load Balancer (nginx)
    ↓
┌───────────────────────────────┐
│  Multiple Gunicorn instances   │
│  (8-16 workers, load balanced) │
└───────────────────────────────┘
    ↓
PostgreSQL/MongoDB (optional - for persistence)
    ↓
File Storage (SSD - uploads/results)
```

This provides:
- High availability
- Load distribution
- Scalability
- Data persistence
- Fault tolerance

---

For questions or issues, refer to README.md or QUICKSTART.md
