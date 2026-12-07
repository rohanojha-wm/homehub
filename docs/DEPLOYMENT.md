# HomeHub Deployment Guide

## Quick Deployment to Homelab

### Prerequisites

- Ubuntu/Debian server with Docker and Docker Compose installed
- Static IP address on your LAN (e.g., 192.168.1.100)
- Port 3000 available (or choose a different port)

### 1. Clone the Repository

```bash
cd /opt
sudo git clone https://github.com/yourusername/homehub.git
cd homehub
```

### 2. Configure Environment

Create the backend environment file:

```bash
cd backend
cp .env.example .env  # If you have an example file
```

Or create `.env` manually:

```bash
cat > backend/.env << EOF
SECRET_KEY=$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')
DATABASE_URL=sqlite:///./data/homehub.db
HOUSEHOLD_TIMEZONE=America/Chicago

# Generate VAPID keys
VAPID_PUBLIC_KEY=
VAPID_PRIVATE_KEY=
VAPID_SUBJECT=mailto:admin@yourdomain.local

# Scheduler settings
SCHEDULER_ENABLED=true
SCHEDULER_INTERVAL_SECONDS=60
MISSED_REMINDER_GRACE_MINUTES=30
EOF
```

Generate VAPID keys:

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m app.generate_vapid
```

Copy the generated keys into `backend/.env`.

### 3. Seed the Database

```bash
# With venv activated
python -m app.seed
```

This creates:
- **Username:** `admin`
- **Password:** `homehub123`
- **Role:** Admin

### 4. Build and Start

```bash
cd deployment
docker-compose up -d
```

### 5. Access HomeHub

Open your browser:
```
http://YOUR_SERVER_IP:3000
```

Example: `http://192.168.1.100:3000`

**Login:**
- Username: `admin`
- Password: `homehub123`

### 6. Change Admin Password

⚠️ **IMPORTANT:** Change the default password immediately!

1. Log in as `admin`
2. Go to Settings
3. Create a new admin user with your preferred credentials
4. Delete or deactivate the default admin user
5. Log in with your new account

### 7. Create Family Members

1. Go to Settings → Family Members
2. Click "+ Add Member"
3. Add family members with names and avatar colors
4. For each family member who needs an account, create a user

## Updating HomeHub

```bash
cd /opt/homehub
git pull
cd deployment
docker-compose down
docker-compose build
docker-compose up -d
```

## Backup

### Database Backup

```bash
# Backup SQLite database
cp /opt/homehub/backend/data/homehub.db /backups/homehub-$(date +%Y%m%d).db
```

### Automated Backup (Cron)

```bash
# Edit crontab
crontab -e

# Add daily backup at 2 AM
0 2 * * * cp /opt/homehub/backend/data/homehub.db /backups/homehub-$(date +\%Y\%m\%d).db
```

## Monitoring

### Check Container Status

```bash
cd /opt/homehub/deployment
docker-compose ps
```

### View Logs

```bash
# All services
docker-compose logs -f

# Backend only
docker-compose logs -f backend

# Frontend only
docker-compose logs -f frontend
```

### Restart Services

```bash
cd /opt/homehub/deployment
docker-compose restart

# Or restart specific service
docker-compose restart backend
```

## HTTPS Setup (Recommended for Push Notifications)

For push notifications to work on mobile devices, you need HTTPS. Options:

### Option 1: Use Caddy (Easiest)

```bash
# Install Caddy
sudo apt install -y debian/keyring
sudo apt install -y caddy

# Configure Caddyfile
sudo nano /etc/caddy/Caddyfile
```

Add:
```
homehub.yourdomain.com {
    reverse_proxy localhost:3000
}
```

Caddy automatically handles HTTPS with Let's Encrypt.

### Option 2: Use nginx + Certbot

```bash
# Install nginx and certbot
sudo apt install -y nginx certbot python3-certbot-nginx

# Configure nginx
sudo nano /etc/nginx/sites-available/homehub
```

Add:
```nginx
server {
    listen 80;
    server_name homehub.yourdomain.com;
    
    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

Enable and get certificate:
```bash
sudo ln -s /etc/nginx/sites-available/homehub /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
sudo certbot --nginx -d homehub.yourdomain.com
```

## Troubleshooting

### Containers won't start

```bash
# Check logs
docker-compose logs

# Rebuild
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Can't access from other devices

1. Check firewall:
   ```bash
   sudo ufw status
   sudo ufw allow 3000
   ```

2. Verify server IP:
   ```bash
   ip addr show
   ```

3. Test locally first:
   ```bash
   curl http://localhost:3000
   ```

### Database issues

```bash
# Check database exists
ls -lh backend/data/homehub.db

# Re-seed if needed (WARNING: deletes all data)
rm backend/data/homehub.db
cd backend
source venv/bin/activate
python -m app.seed
```

## Security Checklist

- [ ] Changed default admin password
- [ ] Generated new VAPID keys
- [ ] Set strong SECRET_KEY in .env
- [ ] Configured HTTPS (for push notifications)
- [ ] Set up automated backups
- [ ] Restricted network access to LAN only
- [ ] Created individual user accounts for family members

## Performance Tuning

For better performance on resource-constrained systems:

1. **Reduce scheduler interval:**
   ```env
   SCHEDULER_INTERVAL_SECONDS=120  # Check every 2 minutes instead of 1
   ```

2. **Limit notification history:**
   - Add cleanup job to remove old records

3. **Monitor resource usage:**
   ```bash
   docker stats
   ```

## Support

For issues:
1. Check logs: `docker-compose logs -f`
2. Verify configuration in `.env`
3. Test database connectivity
4. Check network connectivity

---

**Deployment Checklist:**
- [ ] Server prepared with Docker
- [ ] Repository cloned
- [ ] Environment configured
- [ ] VAPID keys generated
- [ ] Database seeded
- [ ] Containers running
- [ ] Accessible from LAN
- [ ] Default password changed
- [ ] Family members created
- [ ] HTTPS configured (if needed)
- [ ] Backups configured
