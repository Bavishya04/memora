# MEMORA Phase 6: Smart Task Planner - Quick Start Guide

## Quick Setup (< 5 minutes)

### Prerequisites
- Python 3.8+ (backend)
- Node.js 16+ (frontend)
- SQLite 3
- Gmail configured (see [GMAIL_SETUP.md](GMAIL_SETUP.md) for email reminders)

### Backend Setup

```bash
# Navigate to backend
cd backend

# Install dependencies (if not already installed)
pip install -r requirements.txt

# Ensure .env is configured with email credentials
# See GMAIL_SETUP.md for instructions

# Run the server
python -m uvicorn main:app --reload
```

**Expected Output**:
```
[STARTUP] Initializing embeddings...
[STARTUP] Embeddings initialized successfully
[STARTUP] Initializing memory relationship graph...
[STARTUP] Graph initialized successfully
[STARTUP] Starting reminder scheduler...
[STARTUP] Reminder scheduler started successfully
[STARTUP] Starting task scheduler...
[STARTUP] Task scheduler started successfully
```

### Frontend Setup

```bash
# Navigate to frontend
cd frontend

# Install dependencies (if not already installed)
npm install

# Run development server
npm run dev
```

**Expected Output**:
```
VITE v4.x.x  ready in xxx ms
➜  Local:   http://localhost:5173/
➜  Press h to show help
```

### Access the Application

1. Open browser: `http://localhost:5173/`
2. Login with your credentials
3. Click "Smart Planner" in sidebar (📋 icon)
4. Start creating tasks!

## Testing the Smart Planner

### Test 1: Create Single-Day Task

1. Click "Add Task" button
2. Fill in:
   - Task: "Finish daily standup"
   - Start Date: Today
   - Priority: High
3. Click "Create Task"
4. Should appear in "Today's Tasks" section

### Test 2: Create Multi-Day Task

1. Click "Add Task"
2. Fill in:
   - Task: "Prepare quarterly presentation"
   - Start Date: Today
   - End Date: 3 days from today
   - Priority: High
3. Click "Create Task"
4. Should appear in "Multi-Day Tasks" section
5. Should show date range: "Start to End"

### Test 3: Create Task with Deadline

1. Click "Add Task"
2. Fill in:
   - Task: "Submit project report"
   - Start Date: Today
   - Deadline: Today at 6:00 PM
   - Priority: Medium
3. Click "Create Task"
4. Task should show deadline time in card

### Test 4: Complete a Task

1. Find task in any section
2. Click checkbox (☐)
3. Task should:
   - Move to "Completed Tasks" section
   - Get strikethrough styling
   - Update progress bar

### Test 5: Delete a Task

1. Find task in any section
2. Click trash icon (🗑️)
3. Confirm deletion
4. Task should disappear
5. Progress stats should update

### Test 6: Check Progress Bar

1. Create 5 tasks for today
2. Complete 3 of them
3. Progress bar should show: 3/5 (60%)
4. Message should show remaining tasks

### Test 7: All Tasks Completed

1. Create 3 tasks for today
2. Complete all 3
3. Progress bar should be full (100%)
4. Success message: "🎉 Excellent! You've completed all tasks for today!"

### Test 8: Upcoming Tasks Organization

1. Create tasks with different start dates:
   - Task A: Today
   - Task B: Tomorrow
   - Task C: 5 days from now
2. Verify organization:
   - Task A: "Today's Tasks"
   - Task B: "Upcoming Tasks"
   - Task C: "Upcoming Tasks"

### Test 9: Priority Sorting

1. Create 3 tasks with different priorities:
   - Low priority
   - Medium priority
   - High priority
2. In "Today's Tasks", verify High appears first (sorted by priority)

### Test 10: Email Reminders (if configured)

1. Create task with deadline in 1 minute
2. Wait for deadline
3. Check email for reminder notification
4. Check email format:
   - Professional subject
   - Task listed with priority badge
   - HTML formatted

## API Testing with cURL

### Get Today's Tasks
```bash
curl -X GET http://localhost:8000/tasks/today \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Get All Tasks
```bash
curl -X GET http://localhost:8000/tasks \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Create Task
```bash
curl -X POST http://localhost:8000/add-task \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "task_text": "Complete project",
    "start_date": "2025-03-16",
    "end_date": "2025-03-18",
    "deadline": "2025-03-18T18:00:00",
    "priority": "high"
  }'
```

### Complete Task
```bash
curl -X PUT http://localhost:8000/complete-task/1 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Edit Task
```bash
curl -X PUT http://localhost:8000/edit-task/1 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "priority": "medium",
    "task_text": "Updated task name"
  }'
```

### Delete Task
```bash
curl -X DELETE http://localhost:8000/delete-task/1 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Get Progress
```bash
curl -X GET http://localhost:8000/task-progress \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## Troubleshooting

### Tasks Not Showing Up

**Problem**: Created tasks don't appear on frontend
**Solution**:
1. Check browser console for errors (F12)
2. Verify JWT token is valid
3. Check backend logs for 401/403 errors
4. Ensure CORS is properly configured

### Email Reminders Not Working

**Problem**: Deadline reminder emails not received
**Solution**:
1. Verify `.env` has `SENDER_EMAIL` and `SENDER_PASSWORD`
2. Check backend logs for email send errors
3. Verify Gmail app password (not regular password)
4. Check spam/junk folder
5. See [GMAIL_SETUP.md](GMAIL_SETUP.md) for detailed setup

### Progress Bar Not Updating

**Problem**: Completing task doesn't update progress bar
**Solution**:
1. Page refresh (F5) to sync with backend
2. Check backend database directly
3. Look for errors in browser console

### Carry-Forward Not Working

**Problem**: Incomplete tasks not carried forward at 23:59
**Solution**:
1. Keep server running at 23:59
2. Check backend logs for scheduler messages
3. Manually test by calling endpoint (not production)

## Database Inspection

### View Tasks Table
```bash
sqlite3 backend/memora.db

# SQL Commands
SELECT * FROM tasks WHERE user_id = 1;
SELECT COUNT(*) as total, SUM(CASE WHEN completed THEN 1 ELSE 0 END) as done FROM tasks WHERE user_id = 1;
SELECT * FROM tasks WHERE user_id = 1 AND completed = 0;
```

### Check Task Scheduler Status
Check backend logs for:
```
[TASKS - SCHEDULER] Task scheduler started
[TASKS - SCHEDULER] Checking deadlines...
[TASKS - CARRY FORWARD] Starting carry-forward process
```

## Performance Tips

1. **Limit tasks per page**: Frontend loads all tasks (consider pagination for 1000+)
2. **Index optimization**: Database uses indexes on user_id, completed, start_date
3. **Scheduler efficiency**: Min-heap provides O(log n) deadline tracking
4. **Email throttling**: Consider rate limiting email in production

## Common Workflows

### Workflow 1: Daily Standup

1. Open Smart Planner
2. Review "Today's Tasks"
3. Check progress bar
4. Add any new priorities
5. Mark completed tasks as done
6. Check "Upcoming Tasks" for planning

### Workflow 2: Project Planning

1. Click "Add Task"
2. Enter project name
3. Set start and end date (multi-day)
4. Set high priority
5. Optionally add deadline
6. Appear in "Multi-Day Tasks" section
7. Track completion across days

### Workflow 3: End-of-Day Review

1. Open Smart Planner at end of day
2. Complete any finished tasks
3. Review uncompleted tasks
4. System will carry forward incomplete tasks
5. Receive email reminder if configured

## Next Steps

After testing the Smart Planner:

1. **Customize**: Adjust colors/styling in `SmartPlannerPage.jsx`
2. **Integrate**: Add task widgets to Dashboard
3. **Enhance**: Implement recurring tasks (coming later)
4. **Deploy**: Push to production with proper environment config
5. **Monitor**: Track scheduler performance in logs

## Support

For detailed implementation details, see [PHASE6_IMPLEMENTATION.md](PHASE6_IMPLEMENTATION.md)

For database schema reference, see [DATABASE_API_REFERENCE.md](DATABASE_API_REFERENCE.md)

For email configuration, see [GMAIL_SETUP.md](GMAIL_SETUP.md)
