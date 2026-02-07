# Deployment Guide - Flood Risk Alert System

## 🚀 Deployment Options

### Option 1: Local Development (Current)
See QUICKSTART.md

### Option 2: Heroku (Cloud Platform)

#### Prerequisites
- Heroku account (free tier available)
- Heroku CLI installed

#### Steps

1. **Log in to Heroku**
```bash
heroku login
```

2. **Create a Procfile** (tells Heroku how to run the app)
```
web: gunicorn app:app
```

3. **Install gunicorn**
```bash
pip install gunicorn
pip freeze > requirements.txt
```

4. **Create Heroku app**
```bash
heroku create your-app-name
```

5. **Configure environment variables**
```bash
heroku config:set MAIL_USERNAME=your-email@gmail.com
heroku config:set MAIL_PASSWORD=your-app-password
heroku config:set TWILIO_ACCOUNT_SID=your-sid
heroku config:set TWILIO_AUTH_TOKEN=your-token
```

6. **Deploy**
```bash
git push heroku main
```

7. **Access your app**
```
https://your-app-name.herokuapp.com
```

### Option 3: PythonAnywhere

1. Create account at pythonanywhere.com
2. Upload your files
3. Create a Web app with Flask
4. Set Python version to 3.9+
5. Configure WSGI file
6. Access at username.pythonanywhere.com

### Option 4: AWS (Production Grade)

#### EC2 Instance Setup

1. **Launch EC2 Instance**
   - OS: Ubuntu 20.04 LTS
   - Type: t2.micro (free tier eligible)

2. **SSH into instance**
```bash
ssh -i your-key.pem ubuntu@your-instance-ip
```

3. **Update system**
```bash
sudo apt update
sudo apt upgrade -y
```

4. **Install dependencies**
```bash
sudo apt install python3-pip python3-dev nginx -y
pip3 install virtualenv
```

5. **Clone project**
```bash
git clone your-repo
cd flood_alert_system
```

6. **Create virtual environment**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install gunicorn
```

7. **Configure Nginx**
```
sudo nano /etc/nginx/sites-available/default
```

Add:
```nginx
server {
    listen 80 default_server;
    server_name _;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /static {
        alias /home/ubuntu/flood_alert_system/static;
    }
}
```

8. **Restart Nginx**
```bash
sudo systemctl restart nginx
```

9. **Run with Gunicorn**
```bash
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

### Option 5: Docker (Containerized)

1. **Create Dockerfile**
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

2. **Create docker-compose.yml**
```yaml
version: '3.8'
services:
  web:
    build: .
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=production
      - MAIL_USERNAME=your-email
      - MAIL_PASSWORD=your-password
```

3. **Build and run**
```bash
docker-compose up
```

## 📊 Database Migration (SQLite to PostgreSQL)

For production, upgrade from SQLite to PostgreSQL:

1. **Install PostgreSQL driver**
```bash
pip install psycopg2-binary
```

2. **Update config.py**
```python
# Before
SQLALCHEMY_DATABASE_URI = 'sqlite:///flood_alert.db'

# After
SQLALCHEMY_DATABASE_URI = 'postgresql://user:password@localhost/flood_alert'
```

3. **Create database**
```bash
createdb flood_alert
```

## 🔒 Security Checklist

- [ ] Change admin default password
- [ ] Set `DEBUG = False` in config.py
- [ ] Use strong `SECRET_KEY`
- [ ] Enable HTTPS/SSL
- [ ] Use environment variables for secrets (not in code)
- [ ] Set up CSRF protection
- [ ] Configure CORS properly
- [ ] Rate limit API endpoints
- [ ] Use database backups
- [ ] Monitor error logs
- [ ] Set proper file permissions
- [ ] Use firewalls to restrict access

## 📧 Email Setup for Production

### Gmail
```python
MAIL_SERVER = 'smtp.gmail.com'
MAIL_PORT = 587
MAIL_USERNAME = 'your-email@gmail.com'
MAIL_PASSWORD = 'app-password'  # NOT regular password
```

### SendGrid
```python
MAIL_SERVER = 'smtp.sendgrid.net'
MAIL_PORT = 587
MAIL_USERNAME = 'apikey'
MAIL_PASSWORD = 'SG.xxxxxxxxxxxx'
```

### AWS SES
```python
MAIL_SERVER = 'email-smtp.region.amazonaws.com'
MAIL_PORT = 587
MAIL_USERNAME = 'your-ses-username'
MAIL_PASSWORD = 'your-ses-password'
```

## 📱 SMS Setup for Production

### Twilio
1. Verify phone numbers to send/receive SMS
2. Upgrade account for production (initially sandbox mode)
3. Configure webhook URLs for incoming messages

## 📈 Scaling Considerations

### For High Traffic
- Use Gunicorn workers: `gunicorn -w 8`
- Implement caching (Redis)
- Use load balancer (Nginx, HAProxy)
- Database optimization (indexes, queries)
- CDN for static files

### Background Jobs
Use Celery for async tasks:
```bash
pip install celery redis
```

## 🔄 Backup & Recovery

### Backup Database
```bash
# SQLite
cp flood_alert.db backup/flood_alert_$(date +%Y%m%d).db

# PostgreSQL
pg_dump flood_alert > backup/flood_alert_$(date +%Y%m%d).sql
```

### Backup Schedule
- Daily automated backups
- Weekly off-site backups
- Monthly archive backups

## 📊 Monitoring

### Application Monitoring
- Error tracking (Sentry)
- Performance monitoring (DataDog, New Relic)
- Uptime monitoring (Pingdom, Uptime Robot)

### System Monitoring
- CPU/Memory usage
- Disk space
- Network bandwidth
- Database connections

## 🔧 Maintenance

### Regular Tasks
- Update Python packages: `pip install -u pip && pip install --upgrade -r requirements.txt`
- Clean old logs
- Archive old alert records
- Update security patches
- Test disaster recovery

## 📜 Environment Variables

Create `.env` file:
```
FLASK_ENV=production
SECRET_KEY=your-secret-key
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
TWILIO_ACCOUNT_SID=your-sid
TWILIO_AUTH_TOKEN=your-token
DATABASE_URL=postgresql://user:password@localhost/flood_alert
```

Load in app:
```python
from dotenv import load_dotenv
load_dotenv()
```

## 📞 Support After Deployment

1. **Set up error logging**
```python
import logging
logging.basicConfig(filename='app.log', level=logging.INFO)
```

2. **Monitor application health**
   - Check error logs daily
   - Monitor database size
   - Review alert patterns

3. **Update content regularly**
   - Add new areas
   - Update contact information
   - Adjust thresholds based on data

## 🚨 Emergency Response

If system goes down:
1. Check error logs
2. Verify database connection
3. Restart application: `systemctl restart flood_alert`
4. Check recent code changes
5. Restore from backup if needed

## 📚 Additional Resources

- [Flask Deployment](https://flask.palletsprojects.com/en/latest/deploying/)
- [Gunicorn Documentation](https://gunicorn.org/)
- [Nginx Configuration](https://nginx.org/en/docs/)
- [Heroku Flask Deployment](https://devcenter.heroku.com/articles/getting-started-with-python)
- [AWS Deployment Guide](https://aws.amazon.com/getting-started/hands-on/deploy-python-application/)

---

**Choose the deployment option that best fits your needs and budget!**
