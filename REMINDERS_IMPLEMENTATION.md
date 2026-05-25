# MEMORA Email Reminder System - Implementation Guide

## Overview

The MEMORA reminder system has been extended to support email notifications with a Min Heap-based scheduler. When a user sets a reminder for a memory, the system automatically generates two events:

1. **Email Notification** - Sent 1 hour before the reminder time
2. **In-App Reminder Alert** - Triggered at the exact reminder time

## Architecture

### Backend Components

#### 1. `reminders.py` - Core Reminder Module

This module handles all reminder functionality:

```python
# Min Heap Structure
min_heap = [
    (timestamp, event_type, memory_id, user_email, memory_title),
    ...
]
```

**Key Components:**

- **ReminderEvent Class**: Represents a single event in the heap
  - `timestamp`: When the event should trigger
  - `event_type`: "email" or "reminder"
  - `memory_id`: Associated memory ID
  - `user_email`: User's email address
  - `memory_title`: Memory title (included in email subject)

- **Core Functions**:
  - `add_reminder()`: Adds both email and reminder events for a memory
  - `remove_reminder()`: Removes all events associated with a memory
  - `send_email_notification()`: Sends SMTP email with memory details
  - `trigger_in_app_reminder()`: Logs reminder event for WebSocket/push notifications
  - `scheduler_task()`: Background task that checks heap every minute
  - `start_scheduler()`: Initializes background thread
  - `stop_scheduler()`: Gracefully shuts down the scheduler
  - `get_upcoming_reminders()`: Returns reminders for user with countdown info

#### 2. `main.py` - API Integration

**Updated Endpoints:**

- **POST /add-memory**: Creates memory and schedules reminders if reminder_date is set
- **PUT /edit-memory/{id}**: Updates memory and adjusts reminders if reminder_date changes
- **DELETE /delete-memory/{id}**: Deletes memory and removes all associated reminders
- **GET /upcoming-reminders**: Returns upcoming reminders with countdown timers

**Startup/Shutdown:**

- `@app.on_event("startup")`: Initializes reminder scheduler
- `@app.on_event("shutdown")`: Gracefully stops scheduler

### Frontend Components

#### DashboardPage.jsx Updates

**New State Variables:**
```javascript
const [upcomingReminders, setUpcomingReminders] = useState([])
const [remindersLoading, setRemindersLoading] = useState(true)
```

**New Functions:**
- `fetchUpcomingReminders()`: Fetches reminders from API with countdown info
- Auto-refresh interval: Updates countdown timers every 60 seconds

**UI Features:**
- Reminders section displays next 24 hours of reminders
- Shows countdown in "Xh Ym" format
- Highlights reminders due within 1 hour in red
- Displays memory category, title, and exact reminder time

## Scheduler Logic

### Event Flow

```
1. User sets reminder_date when creating/editing memory
2. add_reminder() called with memory details
3. Two events created:
   - Email event at (reminder_date - 1 hour)
   - Reminder event at reminder_date
4. Events added to min_heap via heapq.heappush()
5. Sorted by timestamp automatically
```

### Polling Mechanism

```
Every 60 seconds:
1. Check heap[0] (earliest event)
2. If event.timestamp <= now:
   a) Pop event from heap
   b) If event_type == "email":
      - Send email via SMTP
      - Log email sent
   c) If event_type == "reminder":
      - Log in-app reminder
      - Ready for WebSocket broadcast
   d) Process next event if available
3. Sleep for 60 seconds
4. Loop continues
```

## SMTP Configuration

### Gmail Setup (Recommended)

1. **Enable 2-Factor Authentication** on your Gmail account
2. **Generate App Password**:
   - Visit: https://myaccount.google.com/apppasswords
   - Select Mail and Windows (or your app)
   - Google generates a 16-character password
3. **Update `reminders.py`**:

```python
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = "your-email@gmail.com"
SENDER_PASSWORD = "your-app-password-here"  # 16-character password
```

### Production Deployment

For production, use environment variables:

```python
import os

SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")
```

Set environment variables before starting the server:
```bash
export SMTP_SERVER="smtp.gmail.com"
export SMTP_PORT="587"
export SENDER_EMAIL="your-email@gmail.com"
export SENDER_PASSWORD="your-app-password"
python -m uvicorn main:app --reload
```

## Email Format

### Email Structure

**Subject**: `📬 Memory Reminder Coming - [Memory Title]`

**Content**:
- Plain text version (fallback)
- HTML version (preferred)
- Includes memory title
- Shows reminder time
- Professional MEMORA branding

**Preview**:
```
Dear User,

Your memory reminder is coming up in 1 hour!

Memory Title: [Title]
Reminder Time: 2026-03-20 10:00:00

Please make sure to review this memory on time.

Best regards,
MEMORA Assistant 🧠
```

## API Endpoints

### Create Memory with Reminder

```http
POST /add-memory
Authorization: Bearer <token>
Content-Type: application/json

{
  "title": "Team Meeting",
  "content": "Follow up on project timeline",
  "category": "Work",
  "importance": 4,
  "mood": "excited",
  "reminder_date": "2026-03-20T10:00:00"
}
```

### Get Upcoming Reminders

```http
GET /upcoming-reminders?hours_ahead=24
Authorization: Bearer <token>
```

**Response**:
```json
{
  "user_id": 1,
  "hours_ahead": 24,
  "count": 3,
  "reminders": [
    {
      "id": 5,
      "title": "Meeting Notes",
      "category": "Work",
      "reminder_date": "2026-03-20T10:00:00",
      "time_until_hours": 2,
      "time_until_minutes": 30,
      "time_until_display": "2h 30m",
      "is_due_soon": false
    },
    {
      "id": 8,
      "title": "Birthday Call",
      "category": "Personal",
      "reminder_date": "2026-03-20T15:00:00",
      "time_until_hours": 0,
      "time_until_minutes": 45,
      "time_until_display": "0h 45m",
      "is_due_soon": true
    }
  ]
}
```

## Logging

### Console Output Examples

**Memory Creation with Reminder**:
```
[REMINDERS] Adding reminder for memory 42
[REMINDERS]   Title: Important Meeting
[REMINDERS]   User: user@example.com
[REMINDERS]   Reminder Time: 2026-03-20 10:00:00
[REMINDERS]   📧 Email event scheduled for: 2026-03-20 09:00:00
[REMINDERS]   🔔 Reminder event scheduled for: 2026-03-20 10:00:00
[REMINDERS] Heap size: 47
```

**Email Sent**:
```
[REMINDERS] Processing event: ReminderEvent(2026-03-20 09:00:00, email, memory_id=42)
[REMINDERS] 📧 Sending email notification...
[REMINDERS] ✅ Email sent successfully to user@example.com
[REMINDERS]    Subject: Important Meeting
```

**In-App Reminder Triggered**:
```
[REMINDERS] 🔔 IN-APP REMINDER TRIGGERED
[REMINDERS]    Memory ID: 42
[REMINDERS]    User: user@example.com
[REMINDERS]    Title: Important Meeting
[REMINDERS]    Timestamp: 2026-03-20 10:00:00
```

## Error Handling

### SMTP Authentication Error

If SMTP authentication fails:

```
[REMINDERS] ⚠️ SMTP Authentication failed. Check SENDER_EMAIL and SENDER_PASSWORD.
[REMINDERS]    To: user@example.com
```

**Solution**: Verify Gmail app password and 2-factor authentication enabled

### Network Error

```
[REMINDERS] ⚠️ SMTP Error: Connection timed out
```

**Solution**: Check internet connection and SMTP server availability

## Testing the System

### 1. Create a Memory with Reminder (5 minutes from now)

```bash
curl -X POST http://localhost:8000/add-memory \
  -H "Authorization: Bearer <your_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Reminder",
    "content": "This is a test reminder",
    "category": "Personal",
    "importance": 3,
    "reminder_date": "2026-03-14T13:05:00"
  }'
```

### 2. Check Server Logs

Watch the console output for:
- `[REMINDERS] Adding reminder...`
- `[REMINDERS] Heap size: X`

### 3. Check Upcoming Reminders

```bash
curl http://localhost:8000/upcoming-reminders \
  -H "Authorization: Bearer <your_token>"
```

### 4. Wait for Email

Once the scheduler processes the event:
- Check inbox for email 1 hour before reminder time
- Check console logs for email delivery confirmation

### 5. Verify In-App Reminder

After reminder time passes:
- Console will show `🔔 IN-APP REMINDER TRIGGERED`
- Frontend can use this via WebSocket (Phase 3 enhancement)

## Frontend Integration

### Display Upcoming Reminders

Dashboard automatically:
1. Fetches reminders on page load
2. Shows countdown for next 24 hours
3. Updates timers every 60 seconds
4. Highlights reminders due soon (< 1 hour)

### Styling

- **Normal Reminders**: Gold border-left, dark card background
- **Due Soon**: Red border-left, red background tint
- **Badge**: Shows countdown time (e.g., "2h 30m")

## Future Enhancements

### Phase 3 Planned Features

1. **WebSocket Notifications**: Real-time alerts to connected clients
2. **Push Notifications**: Browser/mobile push notifications
3. **Reminder History**: Database log of sent reminders
4. **Snooze Feature**: Postpone reminder by 15/30/60 minutes
5. **Email Preferences**: User can disable email reminders
6. **Rich Email Templates**: Include memory context in email body
7. **Multiple Reminders**: Set multiple reminder times per memory

## Database Model

The `Memory` model includes:

```python
reminder_date = Column(DateTime(timezone=True), nullable=True)
```

- Stores when the reminder should trigger
- Optional (nullable) - not all memories require reminders
- Indexed for efficient querying of upcoming reminders

## Performance Considerations

- **Heap Size**: O(log n) for push/pop operations
- **Polling Interval**: 60 seconds balances responsiveness & CPU usage
- **Memory Database**: Efficiently queries upcoming reminders
- **SMTP**: Asynchronous email sending (no blocking)

## Troubleshooting

### Reminders Not Triggering

1. Check server logs for scheduler errors
2. Verify `reminder_date` is set correctly (future date)
3. Ensure scheduler started: `[STARTUP] Reminder scheduler started successfully`
4. Check heap size: `[REMINDERS] Heap size: X`

### Emails Not Received

1. Verify SMTP credentials are correct
2. Check spam/junk folder
3. Verify sender email address is valid
4. Check console for SMTP errors: `⚠️ SMTP Error:`
5. Test SMTP manually:
   ```python
   import smtplib
   with smtplib.SMTP("smtp.gmail.com", 587) as server:
       server.starttls()
       server.login("email@gmail.com", "app_password")
   ```

### Countdown Timer Not Updating

1. Clear browser cache
2. Hard refresh page (Ctrl+F5)
3. Check if API endpoint is accessible
4. Verify token is valid

## Summary

The MEMORA email reminder system provides:

✅ **Reliable Scheduling**: Min heap ensures accurate timing
✅ **Email Notifications**: SMTP integration with professional templates
✅ **User-Friendly Schedule**: Dual events (email + reminder) with 1-hour advance notice
✅ **Live Countdown**: Dashboard shows time until reminders with auto-refresh
✅ **Comprehensive Logging**: Detailed console output for debugging
✅ **Production Ready**: Error handling and graceful shutdown

The system is now ready for real-world use and can be extended with WebSocket notifications in Phase 3.
