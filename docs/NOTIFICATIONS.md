# HomeHub Notification System

## Overview

HomeHub includes a comprehensive notification and reminder system that proactively alerts household members about upcoming, due, and overdue tasks.

## Features

✅ **Task Reminders** - Configurable reminders at due time, 1 hour before, or 1 day before  
✅ **Overdue Notifications** - Alerts when tasks pass their due time  
✅ **Daily Summary** - Configurable daily digest of tasks  
✅ **Per-User Preferences** - Each user has independent notification settings  
✅ **Multi-Device Support** - Multiple devices per user  
✅ **Shared Task Notifications** - Notify all household members for shared tasks  
✅ **Recurring Task Support** - Each occurrence gets its own reminder schedule  

## Architecture

### Backend Components

1. **Models** (`app/models/models.py`)
   - `UserPushSubscription` - Device push subscriptions
   - `TaskReminderConfig` - Per-task reminder settings
   - `UserNotificationPreferences` - Per-user notification settings
   - `ScheduledReminder` - Scheduled reminder instances
   - `NotificationHistory` - Delivery tracking

2. **Services** (`app/services/`)
   - `notification.py` - Reminder scheduling and management
   - `push.py` - Web Push API integration
   - `scheduler.py` - Background reminder processor

3. **API** (`app/api/notifications.py`)
   - Push subscription management
   - Notification preferences
   - Task reminder configuration
   - Notification history

### Frontend Components

1. **Service Worker** (`src/sw.ts`)
   - Handles push notifications
   - Manages notification clicks
   - Opens HomeHub from notifications

2. **Hooks** (`src/hooks/useNotifications.ts`)
   - Permission management
   - Push subscription
   - Preference updates

3. **Components** (`src/components/NotificationSettings.tsx`)
   - Permission request UI
   - Preference toggles
   - Subscription management

## Setup

### 1. Install Dependencies First

Before generating VAPID keys, install the backend dependencies:

```bash
cd backend
python3 -m venv venv        # Create virtual environment
source venv/bin/activate    # Activate it (now use 'python' not 'python3')
pip install -r requirements.txt
```

### 2. Generate VAPID Keys

```bash
cd backend
# Make sure venv is activated (you should see '(venv)' in your prompt)
source venv/bin/activate  # if not already activated
python -m app.generate_vapid
```

**Note:** 
- On macOS, use `python3` to create the venv, but `python` once it's activated
- The virtual environment isolates dependencies from your system Python

This will output keys to add to your `.env` file:
```
VAPID_PUBLIC_KEY=your-public-key-here
VAPID_PRIVATE_KEY=your-private-key-here
```

### 2. Configure Environment

Update `backend/.env`:
```env
VAPID_PUBLIC_KEY=<generated-public-key>
VAPID_PRIVATE_KEY=<generated-private-key>
VAPID_SUBJECT=mailto:your-email@homehub.local
SCHEDULER_ENABLED=true
SCHEDULER_INTERVAL_SECONDS=60
```

### 3. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

New dependencies:
- `apscheduler` - Background task scheduler
- `pywebpush` - Web Push protocol implementation
- `py-vapid` - VAPID key generation

### 4. HTTPS Requirement

**Important:** Push notifications require HTTPS (or localhost for development).

For production deployment:
- Use a reverse proxy (nginx, Caddy) with SSL/TLS
- Or use Let's Encrypt for free certificates
- Local development works on `localhost` without HTTPS

### 5. Start the Backend

```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

The scheduler starts automatically with the application.

## Usage

### For Users

1. **Enable Notifications**
   - Go to Settings → Notification Settings
   - Click "Enable Notifications"
   - Grant permission in browser prompt

2. **Configure Preferences**
   - Toggle push notifications on/off
   - Enable/disable task reminders
   - Enable/disable overdue reminders
   - Configure daily summary time

3. **Task Reminders**
   - When creating/editing a task, enable reminders
   - Choose timing: at due time, 1 hour before, or 1 day before
   - For shared tasks, optionally notify all members

### For Developers

#### API Endpoints

```bash
# Get VAPID public key
GET /api/notifications/vapid-public-key

# Subscribe to push notifications
POST /api/notifications/subscribe
{
  "endpoint": "https://push.example.com/...",
  "keys": {
    "p256dh": "...",
    "auth": "..."
  },
  "device_name": "My Phone"
}

# Get notification preferences
GET /api/notifications/preferences

# Update notification preferences
PUT /api/notifications/preferences
{
  "push_enabled": true,
  "task_reminders_enabled": true,
  "daily_summary_enabled": false
}

# Configure task reminders
PUT /api/notifications/task-config/{task_id}
{
  "reminders_enabled": true,
  "timing": "one_hour_before",
  "notify_all_members": false
}
```

#### Scheduler Configuration

The background scheduler runs automatically and checks for due reminders every 60 seconds (configurable).

To disable:
```env
SCHEDULER_ENABLED=false
```

## Notification Types

### 1. Task Reminders
- Sent based on task reminder configuration
- Respects user preferences
- Cancelled when task is completed

### 2. Overdue Reminders
- Sent when tasks pass their due time
- Configurable interval (default: 60 minutes)
- Stops when task is completed

### 3. Daily Summary
- Configurable time per user
- Lists today's tasks with status
- Includes completed and pending tasks

## Recurring Tasks

Each recurring task occurrence gets its own reminder schedule:

1. Task is created with recurrence rule
2. Occurrences are generated (e.g., daily for 90 days)
3. Each occurrence gets reminders scheduled independently
4. Completing an occurrence cancels its reminders
5. Changing reminder settings reschedules future reminders

## Security

- ✅ VAPID private keys never exposed to clients
- ✅ Push subscriptions tied to authenticated users
- ✅ Notification payloads contain minimal sensitive data
- ✅ Subscription credentials protected in database
- ✅ Deduplication prevents duplicate notifications

## Troubleshooting

### Notifications Not Working

1. **Check permission status**
   - Browser may have blocked notifications
   - Check site permissions in browser settings

2. **Verify HTTPS**
   - Push requires HTTPS (except localhost)
   - Check browser console for errors

3. **Check VAPID keys**
   - Ensure keys are set in `.env`
   - Regenerate if needed

4. **Scheduler running?**
   - Check backend logs for scheduler messages
   - Verify `SCHEDULER_ENABLED=true`

5. **User preferences**
   - Check user has notifications enabled
   - Verify task has reminders enabled

### Common Errors

**"Push notifications not configured on server"**
- VAPID keys not set in `.env`
- Run `python -m app.generate_vapid`

**"Notification permission denied"**
- User blocked notifications
- Check browser site settings

**"Failed to subscribe to push"**
- Service worker not registered
- Check browser console for errors
- Verify HTTPS is working

## Testing

### Manual Testing

1. Create a task with a due time in the next few minutes
2. Enable reminders for the task
3. Wait for the reminder to fire
4. Check notification appears on device

### Scheduler Testing

Check backend logs:
```bash
# Watch for reminder processing
tail -f backend.log | grep "reminder"
```

### Database Inspection

```sql
-- Check scheduled reminders
SELECT * FROM scheduled_reminders WHERE status = 'pending';

-- Check notification history
SELECT * FROM notification_history ORDER BY created_at DESC LIMIT 10;

-- Check user subscriptions
SELECT * FROM user_push_subscriptions WHERE is_active = 1;
```

## Production Deployment

### Docker Compose

The scheduler runs automatically in the backend container. Ensure:

1. **Persistent storage** for database
2. **Environment variables** set correctly
3. **HTTPS configured** via reverse proxy
4. **Scheduler enabled** in production config

### Monitoring

Monitor scheduler health:
- Check logs for errors
- Verify reminders are being processed
- Monitor database for pending reminders

## Future Enhancements

- [ ] Snooze notifications
- [ ] Complete tasks from notifications
- [ ] Quiet hours
- [ ] Notification escalation for shared tasks
- [ ] AI-generated daily summaries
- [ ] Smart reminder timing based on history

## References

- [Web Push API](https://developer.mozilla.org/en-US/docs/Web/API/Push_API)
- [Service Worker API](https://developer.mozilla.org/en-US/docs/Web/API/Service_Worker_API)
- [VAPID Protocol](https://developers.google.com/web/projects/fcm/webpush/vapid-protocol)
- [APScheduler Documentation](https://apscheduler.readthedocs.io/)
