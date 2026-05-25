"""
Reminders Module for MEMORA
Handles reminder scheduling with email notifications using a Min Heap.

Features:
- Min heap based event scheduling: (timestamp, event_type, memory_id)
- Email notifications sent 1 hour before reminder
- In-app reminders at exact reminder time
- SMTP email sending with memory details
- Background scheduler runs every minute
"""

import heapq
import asyncio
import smtplib
import threading
import os
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional, List, Dict
from sqlalchemy.orm import Session

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

print(f"\n[REMINDERS - MODULE LOAD] Loading environment configuration...")

# Global reminder heap
reminder_heap = []
scheduler_running = False
scheduler_thread = None

# SMTP Configuration - Loaded from environment variables (.env file)
# This approach ensures credentials are not hardcoded in the source code
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))

# Gmail Email Configuration
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")

print(f"[REMINDERS - MODULE LOAD] SMTP_SERVER: {SMTP_SERVER}:{SMTP_PORT}")
print(f"[REMINDERS - MODULE LOAD] SENDER_EMAIL: {SENDER_EMAIL if SENDER_EMAIL else '❌ NOT FOUND'}")
print(f"[REMINDERS - MODULE LOAD] SENDER_PASSWORD: {'✅ Configured' if SENDER_PASSWORD else '❌ NOT FOUND'}")

# Validate that required credentials are configured
if not SENDER_EMAIL or not SENDER_PASSWORD:
    import warnings
    warnings.warn(
        "[WARNING] SMTP credentials not configured. Email notifications will fail. "
        "Please set SENDER_EMAIL and SENDER_PASSWORD in .env file. "
        "See GMAIL_SETUP.md for instructions.",
        RuntimeWarning
    )
    print("[REMINDERS] ⚠️  WARNING: Email credentials not configured in .env file")
    print("[REMINDERS] Email notifications will not work until credentials are set")


class ReminderEvent:
    """Represents a reminder event in the heap"""
    
    def __init__(self, timestamp: datetime, event_type: str, memory_id: int, user_email: str, memory_title: str):
        """
        Initialize a reminder event.
        
        Args:
            timestamp: When the event should trigger
            event_type: "email" or "reminder"
            memory_id: ID of the associated memory
            user_email: Email address of the user
            memory_title: Title of the memory
        """
        self.timestamp = timestamp
        self.event_type = event_type  # "email" or "reminder"
        self.memory_id = memory_id
        self.user_email = user_email
        self.memory_title = memory_title
    
    def __lt__(self, other):
        """Min heap comparison - earlier timestamps come first"""
        return self.timestamp < other.timestamp
    
    def __repr__(self):
        return f"ReminderEvent({self.timestamp}, {self.event_type}, memory_id={self.memory_id})"


def add_reminder(
    reminder_date: datetime,
    memory_id: int,
    user_email: str,
    memory_title: str
) -> None:
    """
    Add a reminder event to the heap.
    
    Creates ONE event:
    - Email notification at reminder_date (exact time user set in their timezone)
    
    Args:
        reminder_date: When the reminder should trigger (user's local time)
        memory_id: ID of the memory
        user_email: User's email address
        memory_title: Title of the memory
    """
    global reminder_heap
    from datetime import timezone as tz
    
    # Handle string ISO format - treat as user's local time
    if isinstance(reminder_date, str):
        # Parse as naive datetime (user's local time)
        reminder_date = datetime.fromisoformat(reminder_date.replace('Z', '+00:00'))
    
    # If it's timezone-aware, convert to naive (remove timezone info)
    if reminder_date.tzinfo is not None:
        # Remove timezone info to treat as local time
        reminder_date = reminder_date.replace(tzinfo=None)
    
    print(f"\n[REMINDERS] ➕ ADDING REMINDER")
    print(f"[REMINDERS]    Memory ID: {memory_id}")
    print(f"[REMINDERS]    Title: {memory_title}")
    print(f"[REMINDERS]    User: {user_email}")
    print(f"[REMINDERS]    Reminder time (User Local): {reminder_date.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Create single event - email at exact reminder time
    reminder_event = ReminderEvent(reminder_date, "email", memory_id, user_email, memory_title)
    heapq.heappush(reminder_heap, reminder_event)
    print(f"[REMINDERS]    📧 Email will be sent at: {reminder_date.strftime('%Y-%m-%d %H:%M:%S')}")
    
    print(f"[REMINDERS] Total events in heap: {len(reminder_heap)}")


def remove_reminder(memory_id: int) -> None:
    """
    Remove all events associated with a memory.
    
    Args:
        memory_id: ID of the memory to remove
    """
    global reminder_heap
    
    # Filter out events for this memory
    reminder_heap = [event for event in reminder_heap if event.memory_id != memory_id]
    heapq.heapify(reminder_heap)
    print(f"[REMINDERS] Removed all events for memory {memory_id}")


def send_email_notification(user_email: str, memory_title: str, reminder_time: datetime) -> bool:
    """
    Send an email notification to the user at the exact reminder time.
    
    Args:
        user_email: Recipient email address (User's login email)
        memory_title: Title of the memory
        reminder_time: When the reminder was scheduled (user's local time)
    
    Returns:
        True if email was sent successfully, False otherwise
    """
    # Reload environment variables to ensure credentials are fresh
    from dotenv import load_dotenv
    load_dotenv()
    
    # Get credentials
    sender_email = os.getenv("SENDER_EMAIL")
    sender_password = os.getenv("SENDER_PASSWORD")
    
    print(f"\n[REMINDERS] 📧 SENDING EMAIL NOTIFICATION")
    print(f"[REMINDERS]    Recipient: {user_email} (Your login email)")
    print(f"[REMINDERS]    Memory: {memory_title}")
    print(f"[REMINDERS]    Scheduled time: {reminder_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"[REMINDERS]    From: {sender_email}")
    
    try:
        # Validate email credentials are configured
        if not sender_email or not sender_password:
            print(f"[REMINDERS] ❌ Email NOT SENT - Credentials not configured")
            print(f"[REMINDERS]    SENDER_EMAIL: {sender_email if sender_email else '❌ MISSING'}")
            print(f"[REMINDERS]    SENDER_PASSWORD: {'✅ Set' if sender_password else '❌ MISSING'}")
            print(f"[REMINDERS]    Please set credentials in .env file")
            return False
        
        # Create message
        message = MIMEMultipart("alternative")
        message["Subject"] = f"📬 Reminder - {memory_title}"
        message["From"] = sender_email
        message["To"] = user_email
        
        # Plain text version
        text = f"""
Hello,

This is your reminder!

Memory: {memory_title}
Scheduled Time: {reminder_time.strftime('%Y-%m-%d %H:%M:%S')}

Please review this memory now.

Best regards,
MEMORA Assistant
"""
        
        # HTML version
        html = f"""\
        <html>
            <body style="font-family: Arial, sans-serif; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                    <h2 style="color: #D4AF37;">📬 Reminder Notification</h2>
                    
                    <p>This is your scheduled reminder!</p>
                    
                    <div style="background-color: #f5f5f5; padding: 15px; border-left: 4px solid #D4AF37; margin: 20px 0;">
                        <p><strong>Memory:</strong> {memory_title}</p>
                        <p><strong>Scheduled Time:</strong> {reminder_time.strftime('%Y-%m-%d %H:%M:%S')}</p>
                    </div>
                    
                    <p>Please review this memory now.</p>
                    
                    <hr style="border-color: #D4AF37;">
                    <p style="color: #666; font-size: 12px;">
                        Best regards,<br/>
                        MEMORA Assistant 🧠
                    </p>
                </div>
            </body>
        </html>
        """
        
        # Attach both plain text and HTML
        part1 = MIMEText(text, "plain")
        part2 = MIMEText(html, "html")
        message.attach(part1)
        message.attach(part2)
        
        # Send email via SMTP
        print(f"[REMINDERS]    Connecting to {SMTP_SERVER}:{SMTP_PORT}...")
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            print(f"[REMINDERS]    Authenticating with {sender_email}...")
            server.login(sender_email, sender_password)
            print(f"[REMINDERS]    Sending message...")
            server.send_message(message)
            
        print(f"[REMINDERS] ✅ EMAIL SENT SUCCESSFULLY")
        print(f"[REMINDERS]    To: {user_email}")
        print(f"[REMINDERS]    Subject: {memory_title}")
        return True
        
    except smtplib.SMTPAuthenticationError as e:
        print(f"[REMINDERS] ❌ SMTP AUTHENTICATION FAILED")
        print(f"[REMINDERS]    To: {user_email}")
        print(f"[REMINDERS]    Error: Invalid SENDER_EMAIL or SENDER_PASSWORD")
        print(f"[REMINDERS]    Details: {str(e)}")
        print(f"[REMINDERS]    Check your .env file configuration")
        return False
        
    except smtplib.SMTPException as e:
        print(f"[REMINDERS] ❌ SMTP ERROR")
        print(f"[REMINDERS]    To: {user_email}")
        print(f"[REMINDERS]    Error: {str(e)}")
        return False
        
    except Exception as e:
        print(f"[REMINDERS] ❌ FAILED TO SEND EMAIL")
        print(f"[REMINDERS]    To: {user_email}")
        print(f"[REMINDERS]    Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def trigger_in_app_reminder(memory_id: int, user_email: str, memory_title: str) -> None:
    """
    Log an in-app reminder event.
    
    Args:
        memory_id: ID of the memory
        user_email: User's email
        memory_title: Title of the memory
    """
    print(f"\n[REMINDERS] 🔔 IN-APP REMINDER TRIGGERED")
    print(f"[REMINDERS]    Memory ID: {memory_id}")
    print(f"[REMINDERS]    User: {user_email}")
    print(f"[REMINDERS]    Title: {memory_title}")
    print(f"[REMINDERS]    Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    # In a real application, this could trigger:
    # - WebSocket notification to connected client
    # - Push notification
    # - Database event log entry


async def scheduler_task(db_session_maker) -> None:
    """
    Background task that checks the reminder heap every 10 seconds.
    Sends emails at the exact local time user set for reminder.
    
    Args:
        db_session_maker: Database session factory function
    """
    global reminder_heap, scheduler_running
    
    print(f"\n[REMINDERS] ✅ Reminder scheduler started")
    print(f"[REMINDERS] Checking for due reminders every 10 seconds...")
    
    while scheduler_running:
        try:
            # Use naive datetime (server's local time) to match stored reminders
            now = datetime.now()
            
            print(f"[REMINDERS] [Check] Current time: {now.strftime('%H:%M:%S')} | Events in heap: {len(reminder_heap)}")
            
            # Process all events that are due
            while reminder_heap and reminder_heap[0].timestamp <= now:
                event = heapq.heappop(reminder_heap)
                
                print(f"\n[REMINDERS] 🎯 REMINDER TIME REACHED - SENDING EMAIL")
                print(f"[REMINDERS]    Memory: {event.memory_title}")
                print(f"[REMINDERS]    User: {event.user_email}")
                print(f"[REMINDERS]    Scheduled for: {event.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
                
                # Send email at exact reminder time
                send_email_notification(
                    event.user_email,
                    event.memory_title,
                    event.timestamp
                )
            
            # Sleep for 10 seconds before next check
            await asyncio.sleep(10)
            
        except Exception as e:
            print(f"[REMINDERS] ❌ Scheduler error: {str(e)}")
            import traceback
            traceback.print_exc()
            await asyncio.sleep(10)


def start_scheduler(db_session_maker) -> None:
    """
    Start the background reminder scheduler.
    
    Args:
        db_session_maker: Database session factory function
    """
    global scheduler_running, scheduler_thread
    
    if scheduler_running:
        print(f"[REMINDERS] ⚠️  Scheduler already running")
        return
    
    scheduler_running = True
    
    # Run scheduler in background
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    scheduler_thread = threading.Thread(
        target=lambda: loop.run_until_complete(scheduler_task(db_session_maker)),
        daemon=True
    )
    scheduler_thread.start()
    print(f"[REMINDERS] Started reminder scheduler thread")


def stop_scheduler() -> None:
    """Stop the background reminder scheduler."""
    global scheduler_running, scheduler_thread
    
    scheduler_running = False
    print(f"[REMINDERS] ✅ Reminder scheduler stopped")
    print(f"[REMINDERS] Total events in heap: {len(reminder_heap)}")


def get_upcoming_reminders(user_id: int, db: Session, hours_ahead: int = 24) -> List[Dict]:
    """
    Get upcoming reminders for a user (next N hours).
    
    Args:
        user_id: User ID
        db: Database session
        hours_ahead: How many hours ahead to look (default: 24)
    
    Returns:
        List of upcoming reminders with countdown info
    """
    from models import Memory
    
    # Use naive datetime (local time) to match stored reminders
    now = datetime.now()
    cutoff_time = now + timedelta(hours=hours_ahead)
    
    print(f"\n[UPCOMING-REMINDERS] Fetching reminders for user {user_id}")
    print(f"[UPCOMING-REMINDERS] Current time: {now.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"[UPCOMING-REMINDERS] Cutoff time: {cutoff_time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Get all memories with reminders within the timeframe
    memories_with_reminders = db.query(Memory).filter(
        Memory.user_id == user_id,
        Memory.reminder_date.isnot(None),
        Memory.reminder_date > now,
        Memory.reminder_date <= cutoff_time
    ).order_by(Memory.reminder_date.asc()).all()
    
    print(f"[UPCOMING-REMINDERS] Found {len(memories_with_reminders)} upcoming reminders")
    
    upcoming = []
    for memory in memories_with_reminders:
        time_until = memory.reminder_date - now
        total_seconds = max(0, time_until.total_seconds())  # Ensure non-negative
        hours = int(total_seconds // 3600)
        minutes = int((total_seconds % 3600) // 60)
        seconds = int(total_seconds % 60)
        
        reminder_data = {
            "id": memory.id,
            "title": memory.title,
            "category": memory.category,
            "reminder_date": memory.reminder_date.isoformat() if memory.reminder_date else None,
            "time_until_hours": hours,
            "time_until_minutes": minutes,
            "time_until_seconds": seconds,
            "time_until_display": f"{hours}h {minutes}m" if hours > 0 else f"{minutes}m",
            "is_due_soon": hours == 0,  # Due within the next hour
        }
        upcoming.append(reminder_data)
        print(f"[UPCOMING-REMINDERS]   - {memory.title}: {reminder_data['time_until_display']} remaining")
    
    return upcoming


def get_heap_status() -> Dict:
    """
    Get the current status of the reminder heap.
    
    Returns:
        Dictionary with heap statistics
    """
    global reminder_heap
    
    if not reminder_heap:
        return {
            "total_events": 0,
            "next_event": None,
            "status": "No reminders scheduled"
        }
    
    next_event = reminder_heap[0]
    return {
        "total_events": len(reminder_heap),
        "next_event": {
            "timestamp": next_event.timestamp.isoformat(),
            "type": next_event.event_type,
            "memory_id": next_event.memory_id,
            "user_email": next_event.user_email,
            "title": next_event.memory_title,
        },
        "status": "Scheduler is running" if scheduler_running else "Scheduler is stopped"
    }
