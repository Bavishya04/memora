# Environment Variables Security Implementation - Quick Setup

## What Was Changed

### 1. Created `.env` File
**Location**: `backend/.env`

Contains email credentials and SMTP configuration:
```env
SENDER_EMAIL=memora.assistant.notifications@gmail.com
SENDER_PASSWORD=your_app_password_here
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
```

✅ **Already in .gitignore** - won't be committed to git

### 2. Updated `requirements.txt`
Added `python-dotenv>=1.0.0` for loading environment variables

### 3. Modified `backend/reminders.py`

**Added imports:**
```python
import os
from dotenv import load_dotenv

load_dotenv()  # Load .env file at startup
```

**Replaced hardcoded credentials:**
```python
# BEFORE (hardcoded - security risk)
SENDER_EMAIL = "memora.assistant.notifications@gmail.com"
SENDER_PASSWORD = "your_app_password_here"

# AFTER (from environment variables - secure)
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
```

**Added validation warning:**
```python
if not SENDER_EMAIL or not SENDER_PASSWORD:
    warnings.warn(
        "[WARNING] SMTP credentials not configured. Email notifications will fail. "
        "Please set SENDER_EMAIL and SENDER_PASSWORD in .env file.",
        RuntimeWarning
    )
```

**Added detailed Gmail comments:**
```python
# IMPORTANT: Gmail requires an App Password instead of your regular Gmail password
# 
# To generate a Gmail App Password:
# 1. Go to https://myaccount.google.com/apppasswords
# 2. Enable 2-Factor Authentication (if not already enabled)
# 3. Select "Mail" and "Windows Computer"
# 4. Google will generate a 16-character password
# 5. Copy this password to SENDER_PASSWORD in the .env file
```

### 4. Verified `.gitignore`
Already includes `.env` exclusion:
```
# Environment variables
.env
.env.local
.env.*.local
```

---

## Quick Start (5 minutes)

### Step 1: Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

This will install `python-dotenv>=1.0.0`

### Step 2: Configure Email Credentials

1. **Get Gmail App Password:**
   - Go to https://myaccount.google.com/apppasswords
   - Select "Mail" and "Windows Computer"
   - Generate password (16 characters)

2. **Update `backend/.env`:**
   ```env
   SENDER_EMAIL=your-email@gmail.com
   SENDER_PASSWORD=your-16-character-app-password
   ```

3. **Remove spaces from password** (if Google generates them)
   ```
   Before: abcd 1234 efgh 5678
   After:  abcd1234efgh5678
   ```

### Step 3: Restart Backend
```bash
python -m uvicorn main:app --reload
```

Watch console for:
```
✅ [REMINDERS] Reminder scheduler started
```

(No warning means credentials loaded successfully)

### Step 4: Test Email
1. Create a memory with reminder 2 minutes from now
2. Check console for email sent message
3. Check inbox for email notification

---

## Security Improvements

✅ **Credentials no longer hardcoded** - stored in .env file
✅ **Environment-based configuration** - different credentials per environment
✅ **Git-safe** - .env already in .gitignore
✅ **Production ready** - uses App Password, not Gmail password
✅ **Validation** - warns if credentials missing
✅ **Well documented** - code comments explain Gmail requirements

---

## File Summary

| File | Change | Importance |
|------|--------|------------|
| `backend/.env` | Created with placeholder credentials | ✅ Must update with real credentials |
| `backend/reminders.py` | Updated to load from environment variables | ✅ Code now uses os.getenv() |
| `backend/requirements.txt` | Added python-dotenv | ✅ Must install via pip |
| `.gitignore` | Already includes .env | ✅ File is safe from git commits |
| `GMAIL_SETUP.md` | Complete Gmail App Password guide | 📖 Reference guide |

---

## Environment Variables Reference

### Required Variables
```env
SENDER_EMAIL=        # Your Gmail address
SENDER_PASSWORD=     # 16-character App Password from Google
```

### Optional Variables (have defaults)
```env
SMTP_SERVER=smtp.gmail.com    # SMTP server address
SMTP_PORT=587                  # SMTP port (TLS)
```

---

## Usage Example

The code now automatically loads environment variables:

```python
from reminders import add_reminder

# The module automatically loads credentials from .env
add_reminder(
    reminder_date="2026-03-20T10:00:00",
    memory_id=42,
    user_email="user@example.com",
    memory_title="Important Meeting"
)
# Email will be sent using credentials from .env
```

---

## Error Messages

### If credentials are missing:
```
[REMINDERS] ⚠️ WARNING: Email credentials not configured in .env file
[REMINDERS] Email notifications will not work until credentials are set
```

**Fix**: Add credentials to `backend/.env`

### If SMTP authentication fails:
```
[REMINDERS] ⚠️ SMTP Authentication failed. Check SENDER_EMAIL and SENDER_PASSWORD.
```

**Fix**: Verify credentials in `.env` are correct (see GMAIL_SETUP.md)

---

## Next Steps

1. ✅ Read `GMAIL_SETUP.md` for detailed Gmail App Password instructions
2. ✅ Generate your App Password from Google
3. ✅ Update `backend/.env` with your credentials
4. ✅ Install dependencies: `pip install -r requirements.txt`
5. ✅ Start backend and test email sending
6. ✅ Use MEMORA with secure email reminders!

---

## Best Practices

✅ **Development**: Use a dev Gmail account dedicate d to MEMORA
✅ **Production**: Use a separate production Gmail account
✅ **Never**: Commit `.env` file to git
✅ **Rotate**: Change App Password every 90 days
✅ **Revoke**: Delete old App Passwords after rotation
✅ **Restrict**: Share .env only with team members who need it

See `GMAIL_SETUP.md` for complete security guide.
