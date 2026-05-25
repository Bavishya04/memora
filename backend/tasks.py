"""
Smart Task Planner Module for MEMORA
Handles task scheduling, carry-forward logic, and end-of-day reminders.

Features:
- Single-day and multi-day task support
- Automatic carry-forward of incomplete tasks at 23:59 daily
- End-of-day email reminders for incomplete tasks
- Min-heap based deadline scheduler (checks every minute)
- Priority-based task visualization
"""

import heapq
import smtplib
import threading
import os
from datetime import datetime, timedelta, date
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional, List, Dict
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from dotenv import load_dotenv

from models import Task, User

load_dotenv()

# Global task scheduler state
task_scheduler_running = False
task_scheduler_thread = None
task_heap = []  # Min heap for deadline tracking: (deadline_timestamp, task_id)

# SMTP Configuration
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")

print(f"[TASKS - MODULE LOAD] SMTP configured: {SENDER_EMAIL}")


def send_task_email(
    recipient_email: str,
    subject: str,
    task_list: List[str]
) -> bool:
    """
    Send an email notification about tasks.
    
    Returns True if successful, False otherwise.
    """
    if not SENDER_EMAIL or not SENDER_PASSWORD:
        print("[TASKS] ⚠️  Email credentials not configured, skipping email")
        return False
    
    try:
        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = SENDER_EMAIL
        message["To"] = recipient_email
        
        # Create email body
        task_items = "\n".join([f"• {task}" for task in task_list])
        
        html = f"""
        <html>
            <body style="font-family: Arial, sans-serif; background-color: #f4f4f4;">
                <div style="max-width: 600px; margin: 20px auto; background-color: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                    <h2 style="color: #D4AF37; margin-bottom: 20px;">MEMORA Task Reminder</h2>
                    <p style="color: #333; font-size: 16px;">You have incomplete tasks for today:</p>
                    <div style="background-color: #f9f9f9; padding: 15px; border-left: 4px solid #D4AF37; margin: 20px 0;">
                        {task_items}
                    </div>
                    <p style="color: #666; font-size: 14px; margin-top: 20px;">
                        Don't worry! These tasks will be carried forward to tomorrow so you can complete them then.
                    </p>
                    <hr style="border: none; border-top: 1px solid #ddd; margin: 20px 0;">
                    <p style="color: #999; font-size: 12px;">This is an automated message from MEMORA. Please do not reply to this email.</p>
                </div>
            </body>
        </html>
        """
        
        part = MIMEText(html, "html")
        message.attach(part)
        
        # Send email
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.sendmail(SENDER_EMAIL, recipient_email, message.as_string())
        
        print(f"[TASKS] Email sent successfully to {recipient_email}")
        return True
        
    except Exception as e:
        print(f"[TASKS] Error sending email to {recipient_email}: {str(e)}")
        return False


def get_user_tasks_for_date(db: Session, user_id: int, target_date: date) -> List[Task]:
    """
    Get all tasks for a user on a specific date.
    Includes single-day and multi-day tasks that span the target date.
    """
    return db.query(Task).filter(
        and_(
            Task.user_id == user_id,
            Task.start_date <= target_date,
            or_(
                Task.end_date.is_(None),
                Task.end_date >= target_date
            )
        )
    ).all()


def get_user_incomplete_tasks_for_date(db: Session, user_id: int, target_date: date) -> List[Task]:
    """Get all incomplete tasks for a user on a specific date."""
    return db.query(Task).filter(
        and_(
            Task.user_id == user_id,
            Task.completed == False,
            Task.start_date <= target_date,
            or_(
                Task.end_date.is_(None),
                Task.end_date >= target_date
            )
        )
    ).all()


def carry_forward_incomplete_tasks(db: Session) -> int:
    """
    Carry forward all incomplete tasks to the next day.
    This is called daily at 23:59.
    
    Returns the number of tasks carried forward.
    """
    print(f"\n[TASKS - CARRY FORWARD] Starting carry-forward process at {datetime.now()}")
    
    today = date.today()
    tomorrow = today + timedelta(days=1)
    
    # Find all incomplete tasks where:
    # - start_date <= today
    # - end_date >= today
    # - completed = False
    
    incomplete_tasks = db.query(Task).filter(
        and_(
            Task.completed == False,
            Task.start_date <= today,
            or_(
                Task.end_date.is_(None),
                Task.end_date >= today
            )
        )
    ).all()
    
    print(f"[TASKS - CARRY FORWARD] Found {len(incomplete_tasks)} incomplete tasks")
    
    carried_count = 0
    
    for task in incomplete_tasks:
        # For single-day tasks, update them to tomorrow
        if task.end_date is None or task.end_date == task.start_date:
            task.start_date = tomorrow
            task.end_date = tomorrow
            carried_count += 1
            print(f"[TASKS - CARRY FORWARD] Carried forward task: {task.task_text}")
        # For multi-day tasks, move to the next day range
        elif task.end_date == today:
            # End date is today, so move to next day
            task.start_date = tomorrow
            task.end_date = tomorrow
            carried_count += 1
            print(f"[TASKS - CARRY FORWARD] Carried forward task: {task.task_text}")
        else:
            # Multi-day task that spans multiple days, move start date to tomorrow
            task.start_date = tomorrow
            carried_count += 1
            print(f"[TASKS - CARRY FORWARD] Carried forward multi-day task: {task.task_text}")
    
    # Send end-of-day emails for incomplete tasks
    users_with_incomplete = {}
    for task in incomplete_tasks:
        if task.user_id not in users_with_incomplete:
            users_with_incomplete[task.user_id] = []
        users_with_incomplete[task.user_id].append(task.task_text)
    
    for user_id, tasks in users_with_incomplete.items():
        user = db.query(User).filter(User.id == user_id).first()
        if user:
            print(f"[TASKS - EMAIL] Sending end-of-day reminder to {user.email}")
            send_task_email(
                user.email,
                "Memora Daily Task Reminder",
                tasks
            )
    
    db.commit()
    print(f"[TASKS - CARRY FORWARD] Completed: {carried_count} tasks carried forward")
    return carried_count


def check_deadline_reminders(db: Session) -> int:
    """
    Check for task deadlines and send reminders.
    Uses min-heap to efficiently track deadlines.
    
    Returns the number of reminders sent.
    """
    if not task_heap:
        return 0
    
    now = datetime.now()
    reminders_sent = 0
    
    # Process all events in heap that have reached their deadline
    while task_heap and task_heap[0][0] <= now:
        deadline_time, task_id = heapq.heappop(task_heap)
        
        task = db.query(Task).filter(Task.id == task_id).first()
        if task and not task.completed:
            user = db.query(User).filter(User.id == task.user_id).first()
            if user:
                print(f"[TASKS - DEADLINE] Task deadline reached: {task.task_text}")
                send_task_email(
                    user.email,
                    f"Memora Task Deadline Reminder: {task.task_text}",
                    [task.task_text]
                )
                reminders_sent += 1
    
    return reminders_sent


def add_deadline_to_heap(deadline: datetime, task_id: int) -> None:
    """Add a task deadline to the min-heap."""
    heapq.heappush(task_heap, (deadline, task_id))
    print(f"[TASKS - HEAP] Added task {task_id} with deadline {deadline}")


def task_scheduler_loop(SessionLocal) -> None:
    """
    Background scheduler that runs every minute.
    Checks for deadline reminders and carry-forward at 23:59.
    """
    print("[TASKS - SCHEDULER] Task scheduler started")
    
    last_carry_forward_date = None
    
    while task_scheduler_running:
        try:
            db = SessionLocal()
            
            now = datetime.now()
            
            # Check deadlines every minute
            check_deadline_reminders(db)
            
            # Check carry-forward once per day at 23:59
            current_date = date.today()
            if last_carry_forward_date != current_date and now.hour == 23 and now.minute == 59:
                carry_forward_incomplete_tasks(db)
                last_carry_forward_date = current_date
            
            db.close()
            
            # Sleep for 60 seconds before next check
            import time
            time.sleep(60)
            
        except Exception as e:
            print(f"[TASKS - SCHEDULER] Error in scheduler loop: {str(e)}")
            try:
                db.close()
            except:
                pass


def start_task_scheduler(SessionLocal) -> None:
    """Start the background task scheduler."""
    global task_scheduler_running, task_scheduler_thread
    
    if task_scheduler_running:
        print("[TASKS - SCHEDULER] Scheduler already running")
        return
    
    print("[TASKS - SCHEDULER] Starting task scheduler...")
    task_scheduler_running = True
    task_scheduler_thread = threading.Thread(
        target=task_scheduler_loop,
        args=(SessionLocal,),
        daemon=True
    )
    task_scheduler_thread.start()
    print("[TASKS - SCHEDULER] Task scheduler started successfully")


def stop_task_scheduler() -> None:
    """Stop the background task scheduler."""
    global task_scheduler_running, task_scheduler_thread
    
    print("[TASKS - SCHEDULER] Stopping task scheduler...")
    task_scheduler_running = False
    
    if task_scheduler_thread and task_scheduler_thread.is_alive():
        task_scheduler_thread.join(timeout=5)
    
    print("[TASKS - SCHEDULER] Task scheduler stopped")
