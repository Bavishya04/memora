# Email Reminder System - Testing Guide

## Quick Start Testing

### Prerequisites

1. **Backend running**: `python -m uvicorn main:app --reload`
2. **Frontend running**: `npm run dev`
3. **SMTP configured**: See [REMINDERS_IMPLEMENTATION.md](REMINDERS_IMPLEMENTATION.md#smtp-configuration)
4. **User logged in**: Use existing credentials or create new account

## Test Scenario 1: Basic Reminder Creation (5 minutes ahead)

### Step 1: Create Memory with Reminder

Navigate to **Add Memory** page and fill in:

```
Title: Test Reminder
Content: This is a test reminder notification
Category: Personal
Importance: 5
Mood: Happy
Reminder Date: Today + 5 minutes (e.g., 2:05 PM if it's 2:00 PM)
```

### Step 2: Verify Scheduler Added Events

Check backend console for:

```
[REMINDERS] Adding reminder for memory X
[REMINDERS]   Title: Test Reminder
[REMINDERS]   User: your-email@gmail.com
[REMINDERS]   Reminder Time: 2026-03-14 14:05:00
[REMINDERS]   📧 Email event scheduled for: 2026-03-14 14:04:00
[REMINDERS]   🔔 Reminder event scheduled for: 2026-03-14 14:05:00
[REMINDERS] Heap size: 2
```

### Step 3: Check Dashboard

Go to **Dashboard**, you should see:

- **Upcoming Reminders** section visible
- Card showing: "Test Reminder" with "5m" countdown
- Category badge: "Personal"
- Time until reminder displayed

### Step 4: Wait for Email (minus 1 hour)

In this test, wait 1 minute to see if scheduler processes it.

Check console for:

```
[REMINDERS] Processing event: ReminderEvent(2026-03-14 14:04:00, email, memory_id=X)
[REMINDERS] 📧 Sending email notification...
[REMINDERS] ✅ Email sent successfully to your-email@gmail.com
```

### Step 5: Wait for Reminder

After the email event, wait for reminder event (1 minute later):

Check console for:

```
[REMINDERS] Processing event: ReminderEvent(2026-03-14 14:05:00, reminder, memory_id=X)
[REMINDERS] 🔔 IN-APP REMINDER TRIGGERED
[REMINDERS]    Memory ID: X
[REMINDERS]    User: your-email@gmail.com
[REMINDERS]    Title: Test Reminder
[REMINDERS]    Timestamp: 2026-03-14 14:05:00
```

### Step 6: Verify Email

Check your inbox (may take 30 seconds to arrive):

- **Subject**: `📬 Memory Reminder Coming - Test Reminder`
- **From**: `memora.assistant.notifications@gmail.com`
- **Message**: Shows memory title and reminder time
- **Note**: Email arrives 1 hour before actual reminder time

✅ **Test Passed**: If all steps successful

---

## Test Scenario 2: Edit Reminder Date

### Step 1: Edit Memory from Dashboard

Click **Edit** (✏️) on a memory with reminder

### Step 2: Change Reminder Date

Update reminder to **10 minutes from now**

### Step 3: Verify Scheduler Updated

Console should show:

```
[EDIT-MEMORY] Old reminder removed for memory X
[EDIT-MEMORY] New reminder scheduled for memory X
```

### Step 4: Check Dashboard

Upcoming reminders should show updated countdown time

✅ **Test Passed**: If countdown updated correctly

---

## Test Scenario 3: Delete Memory with Reminder

### Step 1: Delete Memory from Dashboard

Click **Delete** (🗑️) on a memory with reminder and confirm

### Step 2: Verify Scheduler Cleaned Up

Console should show:

```
[DELETE-MEMORY] Memory X deleted successfully (also removed from graph and reminders)
[REMINDERS] Removed all events for memory X
```

### Step 3: Check Dashboard

Reminder should no longer appear in Upcoming Reminders section

✅ **Test Passed**: If reminder was cleaned up

---

## Test Scenario 4: Multiple Reminders

### Step 1: Create 3 Memories with Different Reminder Times

- Memory A: 10 minutes from now
- Memory B: 20 minutes from now
- Memory C: 45 minutes from now

### Step 2: Check Dashboard

All three should appear in Upcoming Reminders section, sorted by time

### Step 3: Wait and Observe

Watch countdown timers update every minute:

```
A: 10m -> 9m -> 8m -> ... -> 1m
B: 20m -> 19m -> 18m -> ... -> 2m -> 1m (email sent @ 19m remaining)
C: 45m -> 44m -> 43m -> ...
```

### Step 4: Verify Emails

Should receive 3 emails (for B and C) when their email events trigger

✅ **Test Passed**: If all reminders processed correctly

---

## Test Scenario 5: Reminder Due Soon Highlight

### Step 1: Create Memory with Reminder

Set reminder date to **55 minutes from now**

### Step 2: Check Dashboard After 1 Hour

Memory should appear but:
- NOT highlighted red (still has 55m)

### Step 3: Wait Until Within 1 Hour

When countdown reaches **59 minutes remaining** (minus 1 hour):

- Card border turns RED
- Shows "Due Soon!" badge
- Countdown text becomes red

### Step 4: Verify Email Sent

Around this time, console should show:

```
[REMINDERS] ✅ Email sent successfully to your-email@gmail.com
```

✅ **Test Passed**: If highlighting and email both work

---

## Test Scenario 6: SMTP Error Handling

### Step 1: Break SMTP Credentials

In `reminders.py`, change `SENDER_PASSWORD` to invalid value

### Step 2: Create Memory with Reminder

Set reminder 1 minute ahead

### Step 3: Wait for Email Event

Console should show:

```
[REMINDERS] ⚠️ SMTP Authentication failed. Check SENDER_EMAIL and SENDER_PASSWORD.
[REMINDERS]    To: your-email@gmail.com
```

### Step 4: Fix Credentials

Restore correct SMTP password

### Step 5: Restart Server

Server will load correct credentials

✅ **Test Passed**: If error was caught and logged

---

## Automated Testing Script

Create `test_reminders.py`:

```python
#!/usr/bin/env python3
"""
Automated test script for MEMORA reminder system
"""

import requests
import json
import time
from datetime import datetime, timedelta

BASE_URL = "http://localhost:8000"
EMAIL = "test@example.com"
PASSWORD = "testpassword123"
TOKEN = None

def setup():
    """Register/Login and get token"""
    global TOKEN
    
    print("\n[TEST] Registering user...")
    resp = requests.post(f"{BASE_URL}/register", json={
        "email": EMAIL,
        "password": PASSWORD
    })
    
    if resp.status_code == 200:
        TOKEN = resp.json()["access_token"]
        print(f"✅ Registered: {EMAIL}")
    else:
        # Already registered, try login
        resp = requests.post(f"{BASE_URL}/login", json={
            "email": EMAIL,
            "password": PASSWORD
        })
        TOKEN = resp.json()["access_token"]
        print(f"✅ Logged in: {EMAIL}")

def create_memory_with_reminder(mins_ahead):
    """Create a memory with reminder X minutes ahead"""
    reminder_time = (datetime.now() + timedelta(minutes=mins_ahead)).isoformat()
    
    payload = {
        "title": f"Test Reminder ({mins_ahead}m)",
        "content": f"Test reminder for {mins_ahead} minutes ahead",
        "category": "Personal",
        "importance": 3,
        "reminder_date": reminder_time
    }
    
    headers = {"Authorization": f"Bearer {TOKEN}"}
    resp = requests.post(f"{BASE_URL}/add-memory", json=payload, headers=headers)
    
    if resp.status_code == 200:
        memory = resp.json()
        print(f"✅ Created memory: {memory['id']}")
        return memory
    else:
        print(f"❌ Failed: {resp.text}")
        return None

def check_upcoming_reminders():
    """Check upcoming reminders"""
    headers = {"Authorization": f"Bearer {TOKEN}"}
    resp = requests.get(f"{BASE_URL}/upcoming-reminders?hours_ahead=1", headers=headers)
    
    if resp.status_code == 200:
        data = resp.json()
        print(f"✅ Found {data['count']} upcoming reminders")
        for r in data['reminders']:
            print(f"   - {r['title']}: {r['time_until_display']}")
        return data['reminders']
    else:
        print(f"❌ Failed: {resp.text}")
        return []

def test_scenario_1():
    """Test basic reminder (5 minutes)"""
    print("\n=== Test Scenario 1: Basic Reminder (5 min) ===")
    
    memory = create_memory_with_reminder(5)
    if not memory:
        return False
    
    print("✅ Scenario 1 passed")
    return True

def test_scenario_2():
    """Test multiple reminders"""
    print("\n=== Test Scenario 2: Multiple Reminders ===")
    
    m1 = create_memory_with_reminder(10)
    m2 = create_memory_with_reminder(20)
    m3 = create_memory_with_reminder(30)
    
    if not (m1 and m2 and m3):
        return False
    
    reminders = check_upcoming_reminders()
    if len(reminders) < 3:
        print(f"❌ Expected 3 reminders, got {len(reminders)}")
        return False
    
    print("✅ Scenario 2 passed")
    return True

def main():
    """Run all tests"""
    print("\n" + "="*50)
    print("MEMORA REMINDER SYSTEM - AUTOMATED TESTS")
    print("="*50)
    
    setup()
    
    tests = [
        test_scenario_1,
        test_scenario_2,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"❌ Test error: {e}")
            failed += 1
    
    print("\n" + "="*50)
    print(f"RESULTS: {passed} passed, {failed} failed")
    print("="*50 + "\n")

if __name__ == "__main__":
    main()
```

Run with:
```bash
python test_reminders.py
```

---

## Backend Console Monitoring

Keep this command running in a separate terminal to watch logs:

```bash
# Windows PowerShell
Get-Content -Path "server.log" -Tail 20 -Wait

# Or watch all REMINDERS logs
python -m uvicorn main:app --reload 2>&1 | grep "\[REMINDERS\]"
```

---

## Common Issues & Fixes

| Issue | Cause | Fix |
|-------|-------|-----|
| No reminders showing | Scheduler not started | Check startup logs for `✅ Reminder scheduler started` |
| Email never arrives | SMTP error | Check `⚠️ SMTP` in console, fix credentials |
| Countdown not updating | Frontend cache | Hard refresh page (Ctrl+F5) |
| Old reminders still showing | Stale data | Refresh browser and API call |
| Scheduler crash | Exception in task | Check console for `❌ Scheduler error` |

---

## Summary

✅ All tests documented above
✅ Clear step-by-step instructions
✅ Console output indicators
✅ Test automation script included
✅ Common issues with fixes

**Estimated test completion time**: 15-20 minutes
**Required SMTP setup**: ~5 minutes (one-time)

Once tests pass, the reminder system is production-ready!
