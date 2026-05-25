# MEMORA Phase 6: Smart Task Planner - Testing Guide

## Overview

This comprehensive testing guide covers all functionality of the Smart Task Planner system including backend API endpoints, frontend components, and automated features.

## Test Environment Setup

### Prerequisites
- Both backend and frontend running
- Test user account created
- Email configured (optional, for email reminder tests)
- Database in clean state (recommended)

### Start Services
```bash
# Terminal 1: Backend
cd backend
python -m uvicorn main:app --reload

# Terminal 2: Frontend
cd frontend
npm run dev
```

## Unit Tests: API Endpoints

### Test Group 1: Task Creation

#### Test 1.1: Create Single-Day Task
```bash
curl -X POST http://localhost:8000/add-task \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "task_text": "Test single day task",
    "start_date": "2025-03-16",
    "priority": "high"
  }'
```

**Expected**:
- Status: 201
- Response includes: id, task_text, start_date, end_date (same as start), priority, completed=false

#### Test 1.2: Create Multi-Day Task
```bash
curl -X POST http://localhost:8000/add-task \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "task_text": "Multi day project",
    "start_date": "2025-03-16",
    "end_date": "2025-03-20",
    "priority": "medium"
  }'
```

**Expected**:
- Status: 201
- Response: end_date is 2025-03-20 (not defaulted)

#### Test 1.3: Create Task with Deadline
```bash
curl -X POST http://localhost:8000/add-task \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "task_text": "Task with deadline",
    "start_date": "2025-03-16",
    "deadline": "2025-03-16T18:30:00",
    "priority": "high"
  }'
```

**Expected**:
- Status: 201
- Response: deadline timestamp present
- Server logs: "Added task ID to min-heap"

#### Test 1.4: Invalid Priority
```bash
curl -X POST http://localhost:8000/add-task \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "task_text": "Bad priority task",
    "start_date": "2025-03-16",
    "priority": "urgent"
  }'
```

**Expected**:
- Status: 422 (Validation Error)
- Response: Error message about invalid priority

#### Test 1.5: End Date Before Start Date
```bash
curl -X POST http://localhost:8000/add-task \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "task_text": "Invalid dates",
    "start_date": "2025-03-20",
    "end_date": "2025-03-16",
    "priority": "low"
  }'
```

**Expected**:
- Status: 422 (Validation Error)
- Response: Error about end_date must be after start_date

### Test Group 2: Task Retrieval

#### Test 2.1: Get Today's Tasks
```bash
curl -X GET http://localhost:8000/tasks/today \
  -H "Authorization: Bearer TOKEN"
```

**Expected**:
- Status: 200
- Response: Array of tasks where start_date <= today AND end_date >= today
- Only incomplete tasks included (unless otherwise marked complete)

#### Test 2.2: Get All Tasks
```bash
curl -X GET http://localhost:8000/tasks \
  -H "Authorization: Bearer TOKEN"
```

**Expected**:
- Status: 200
- Response: Array of all incomplete tasks for user
- Tasks ordered by start_date ascending

#### Test 2.3: User Isolation
**Scenario**: Create task as User A, try to fetch as User B

```bash
# User A creates task
curl -X POST http://localhost:8000/add-task \
  -H "Authorization: Bearer TOKEN_A" \
  ... (creates task with id=999)

# User B tries to see it
curl -X GET http://localhost:8000/tasks \
  -H "Authorization: Bearer TOKEN_B"
```

**Expected**:
- User B should NOT see task 999
- Task does not appear in their task list

### Test Group 3: Task Completion

#### Test 3.1: Mark Task Complete
```bash
# Create task first
TASK_ID=$(curl -s -X POST ... | jq '.id')

# Complete it
curl -X PUT http://localhost:8000/complete-task/$TASK_ID \
  -H "Authorization: Bearer TOKEN"
```

**Expected**:
- Status: 200
- Response: task object with completed=true
- Task disappears from GET /tasks (only active tasks)
- Task appears in frontend "Completed Tasks" section

#### Test 3.2: Multiple Completions
```bash
# Try completing same task twice
curl -X PUT http://localhost:8000/complete-task/1 \
  -H "Authorization: Bearer TOKEN"
# First succeeds
curl -X PUT http://localhost:8000/complete-task/1 \
  -H "Authorization: Bearer TOKEN"
# Second should also succeed (idempotent)
```

**Expected**:
- Both return 200
- Both show completed=true
- No errors

### Test Group 4: Task Editing

#### Test 4.1: Edit Task Text
```bash
curl -X PUT http://localhost:8000/edit-task/1 \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "task_text": "Updated task description"
  }'
```

**Expected**:
- Status: 200
- Response: updated task with new text
- Other fields unchanged

#### Test 4.2: Edit Priority
```bash
curl -X PUT http://localhost:8000/edit-task/1 \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "priority": "low"
  }'
```

**Expected**:
- Status: 200
- Priority changed in response

#### Test 4.3: Edit completed flag
```bash
curl -X PUT http://localhost:8000/edit-task/1 \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "completed": true
  }'
```

**Expected**:
- Status: 200
- Task marked as complete

### Test Group 5: Task Deletion

#### Test 5.1: Delete Task
```bash
curl -X DELETE http://localhost:8000/delete-task/1 \
  -H "Authorization: Bearer TOKEN"
```

**Expected**:
- Status: 200
- Response: {"message": "Task deleted successfully", "id": 1}
- Task no longer appears in GET /tasks
- Database: task row removed

#### Test 5.2: Delete Non-Existent Task
```bash
curl -X DELETE http://localhost:8000/delete-task/99999 \
  -H "Authorization: Bearer TOKEN"
```

**Expected**:
- Status: 404
- Response: {"detail": "Task not found"}

#### Test 5.3: Cannot Delete Another User's Task
**Scenario**: User A creates task, User B tries to delete

```bash
# User A creates
curl -X POST -H "Authorization: Bearer TOKEN_A" ... (id=888)

# User B deletes
curl -X DELETE http://localhost:8000/delete-task/888 \
  -H "Authorization: Bearer TOKEN_B"
```

**Expected**:
- Status: 404
- Message: "Task not found"
- Task still exists in User A's list

### Test Group 6: Task Progress

#### Test 6.1: Get Progress Summary
```bash
curl -X GET http://localhost:8000/task-progress \
  -H "Authorization: Bearer TOKEN"
```

**Expected Response**:
```json
{
  "total_tasks": 10,
  "completed_tasks": 3,
  "today_tasks": 5,
  "today_completed": 2,
  "percentage": 30
}
```

**Verification**:
- percentage = (completed_tasks / total_tasks) × 100
- All counts are non-negative integers

#### Test 6.2: Progress After Completing Task
```bash
# Create 5 tasks for today
# Get progress -> should show 5 today_tasks, 0 today_completed
# Complete 2 tasks
# Get progress -> should show 5 today_tasks, 2 today_completed
```

**Expected**:
- Progress updates immediately after completing task

## Integration Tests: Frontend UI

### Test Group 7: Page Loading

#### Test 7.1: Navigate to Smart Planner
1. Login to MEMORA
2. Click "Smart Planner" in sidebar
3. Wait for page to load

**Expected**:
- Page loads without errors
- All sections visible: Today's, Upcoming, Multi-Day, Completed
- Progress bar displays
- "Add Task" button visible

#### Test 7.2: Error Handling
**Scenario**: Backend is down

1. Stop backend server
2. Try to navigate to Smart Planner
3. Page should show error message

**Expected**:
- Error banner displayed
- Message: "Failed to load tasks"
- Page doesn't crash

### Test Group 8: Task Creation UI

#### Test 8.1: Add Task Form Submission
1. Click "Add Task" button
2. Fill in required fields:
   - Task: "UI Test Task"
   - Start Date: Today
   - Priority: High
3. Click "Create Task"

**Expected**:
- Form closes
- Task appears in appropriate section
- Success occurs without page refresh

#### Test 8.2: Form Validation
1. Click "Add Task"
2. Leave "Task" field empty
3. Click "Create Task"

**Expected**:
- Form doesn't submit
- Error message shows: "Task text is required"

#### Test 8.3: Multi-Day Task Creation UI
1. Click "Add Task"
2. Fill in:
   - Task: "3-day project"
   - Start Date: Today
   - End Date: 3 days from today
   - Priority: Medium
3. Click "Create Task"

**Expected**:
- Task appears in "Multi-Day Tasks" section
- Shows date range: "Start to End"
- Does NOT appear in "Today's Tasks"

### Test Group 9: Task Display & Organization

#### Test 9.1: Today's Tasks Section
**Setup**: Create 2 tasks for today with different priorities

**Test**:
1. Verify both tasks appear in "Today's Tasks"
2. Verify high priority task appears first (sorted by priority)
3. Count badge shows "2" next to section title

**Expected**:
- Correct ordering
- Accurate count
- Both tasks visible

#### Test 9.2: Upcoming Tasks Section
**Setup**: Create tasks for tomorrow and 5 days from now

**Test**:
1. Both should appear in "Upcoming Tasks"
2. Sorted by date (tomorrow first)
3. Should NOT appear in "Today's Tasks"

**Expected**:
- Correct organization
- Proper sorting
- Date display format correct (YYYY-MM-DD)

#### Test 9.3: Multi-Day Tasks Section
**Setup**: Create task spanning Monday-Friday

**Test**:
1. Task appears in "Multi-Day Tasks"
2. Shows range: "Monday to Friday"
3. Does NOT appear in other sections

**Expected**:
- Proper categorization
- Date range displayed

### Test Group 10: Completed Tasks

#### Test 10.1: Complete Task via Checkbox
1. Find task in "Today's Tasks"
2. Click checkbox (☐)
3. Verify task moves to "Completed Tasks"

**Expected**:
- Task disappears from "Today's Tasks"
- Task appears in "Completed Tasks section
- Task text has strikethrough styling
- Progress bar updates

#### Test 10.2: Delete Completed Task
1. Find task in "Completed Tasks"
2. Click trash icon
3. Confirm deletion

**Expected**:
- Task removed from completed section
- Deleted successfully

### Test Group 11: Progress Bar & Metrics

#### Test 11.1: Progress Bar Visual
1. Create 5 tasks for today
2. Complete 2 tasks

**Expected**:
- Progress bar fills 40% (2/5)
- Shows "2 / 5" next to bar
- Gold color (#D4AF37) for filled portion
- Smooth animation on update

#### Test 11.2: Motivational Messages
**Scenario A**: 3 incomplete tasks
- Message: "You have 3 tasks remaining. Let's complete them together!"

**Scenario B**: All tasks completed (5/5)
- Message: "🎉 Excellent! You've completed all tasks for today!"

**Scenario C**: No tasks created
- No motivational message shown (correct)

**Expected**:
- Appropriate message for each scenario
- Proper emoji usage
- Professional styling

#### Test 11.3: Overall Progress
1. Create 10 total tasks
2. Complete 3 tasks
3. Check progress percentage

**Expected**:
- Shows: "Overall: 3 / 10 tasks completed (30%)"
- Calculation correct
- Updates after completing task

### Test Group 12: Responsive Design

#### Test 12.1: Mobile View (< 768px)
1. Open Smart Planner on mobile or resize to mobile
2. Verify layout

**Expected**:
- Single column layout
- Cards full width
- Text readable
- Buttons clickable
- Forms functional

#### Test 12.2: Tablet View (768px - 1024px)
1. Resize to tablet width
2. Verify layout

**Expected**:
- Single column (still responsive)
- Cards readable
- Forms functional

#### Test 12.3: Desktop View (> 1024px)
1. View on desktop or resize
2. Verify layout

**Expected**:
- Two-column grid
- Cards appropriately sized
- Maximum width: ~1440px

### Test Group 13: Priority Visualization

#### Test 13.1: Color-Coded Badges
1. Create tasks with each priority:
   - High (red - #EF4444)
   - Medium (yellow - #F59E0B)
   - Low (green - #10B981)
2. Verify badge colors

**Expected**:
- High: Red badge
- Medium: Yellow badge
- Low: Green badge
- Text: White
- Readable contrast

#### Test 13.2: Priority Sorting
1. Create 3 tasks with mixed priorities in one section
2. Verify sort order

**Expected**:
- High priority first
- Medium priority second
- Low priority last
- Sorted within "Today's Tasks"

## Automated Features Tests

### Test Group 14: Scheduler & Carry-Forward

#### Test 14.1: Manual Carry-Forward Test
**Note**: Cannot easily test 23:59 trigger in development

**Alternative**: Check scheduler initialization
1. Start backend server
2. Check logs for: `[TASKS - SCHEDULER] Task scheduler started`

**Expected**:
- Scheduler thread starts (would check every 60 seconds in production)
- No errors in logs

#### Test 14.2: Scheduler Thread Status
1. Backend running
2. Check backend logs periodically

**Expected Log Messages**:
```
[TASKS - SCHEDULER] Task scheduler started
[TASKS - SCHEDULER] Checking deadlines...
[TASKS - CARRY FORWARD] Starting carry-forward process at [timestamp]
```

### Test Group 15: Email Notifications

#### Test 15.1: Email Configuration Check
1. Verify `.env` has `SENDER_EMAIL` and `SENDER_PASSWORD`
2. Check backend logs on startup

**Expected**:
```
[REMINDERS - MODULE LOAD] SENDER_EMAIL: your@email.com
[REMINDERS - MODULE LOAD] SENDER_PASSWORD: ✅ Configured
```

#### Test 15.2: Deadline Email Trigger
**If email configured**:

1. Create task with deadline = current time + 2 minutes
2. Wait for deadline to pass
3. Check email inbox

**Expected**:
- Email received within 2 minutes of deadline
- Subject: "Memora Task Deadline Reminder: [Task Name]"
- Professional HTML formatting
- Task details in body

#### Test 15.3: End-of-Day Email
**Production test only**: Configure to test 23:59 carry-forward

1. Create incomplete tasks
2. At 23:59, system checks and sends email
3. Check email

**Expected**:
- Email with subject: "Memora Daily Task Reminder"
- Lists all incomplete tasks
- Professional format
- Sent to user's email

## Edge Cases & Stress Tests

### Test Group 16: Edge Cases

#### Test 16.1: Empty Task List
1. Delete all tasks
2. Navigate to Smart Planner

**Expected**:
- All sections show "No tasks" message
- Progress bar shows 0/0
- No errors

#### Test 16.2: Very Long Task Text
1. Create task with 500 character text (max allowed)
2. Verify display

**Expected**:
- Text truncated in card view
- Full text visible on hover/expand
- No layout breaks

#### Test 16.3: Many Tasks (100+)
1. Create 100+ tasks (data generation script helpful)
2. Load Smart Planner

**Expected**:
- Page loads without lag
- All tasks visible (consider pagination for future)
- Scrolling smooth

#### Test 16.4: Special Characters in Task Text
1. Create task: "Task with émojis 🎉 and spëcial çharacters!"
2. Verify display and saving

**Expected**:
- Special characters preserved
- Display correctly
- No encoding issues

#### Test 16.5: Duplicate Task Text
1. Create 2 tasks with identical text
2. Verify IDs are different
3. Can edit/delete independently

**Expected**:
- Both tasks separate in database
- Can manage independently
- No conflicts

### Test 17: Performance Tests

#### Test 17.1: Task Creation Speed
1. Time the creation of 10 tasks through UI
2. Should complete in < 5 seconds total

#### Test 17.2: Task Loading Speed
1. Load page with 50 tasks
2. Should load within 2 seconds

#### Test 17.3: Completion Speed
1. Complete 10 tasks sequentially
2. Each should complete in < 500ms

## Authentication & Security Tests

### Test Group 18: Security

#### Test 18.1: Unauthorized Access
1. Attempt to call `/tasks/today` without token
2. Attempt with invalid token

**Expected**:
- Status: 401 Unauthorized
- Response: "Missing authorization header" or "Invalid token"

#### Test 18.2: Task Access Control
1. User A creates task
2. Remove User A's token, use User B's token
3. Try to modify User A's task

**Expected**:
- Status: 404 (not found, not 403)
- User B cannot see/modify task

#### Test 18.3: SQL Injection
1. Create task with text: `'; DROP TABLE tasks; --`

**Expected**:
- Text saved as-is (not executed)
- Pydantic/SQLAlchemy prevents injection
- Task text displays correctly

## Final Integration Test

### End-to-End Workflow

1. **Plan**: Create 7 tasks for the week in Smart Planner
2. **Execute**: Complete 3 tasks throughout the day
3. **Track**: Check progress bar (3/7 = 43%)
4. **Review**: Look at upcoming tasks
5. **Edit**: Change priorities of some tasks
6. **Delete**: Remove completed tasks
7. **Verify**: All data persists after page refresh
8. **Check**: Motivational message updates appropriately

**Success Criteria**:
- ✅ All operations succeed
- ✅ No errors in browser console
- ✅ No errors in backend logs
- ✅ Data persists after refresh
- ✅ UI remains responsive
- ✅ Calculations accurate

## Test Report Template

```
Test Date: [Date]
Tester: [Name]
Backend Version: [version]
Frontend Version: [version]

## Summary
- Total Tests: X
- Passed: X
- Failed: X
- Skipped: X

## Failed Tests
[List any failures with details]

## Notes
[Any issues or observations]

## Sign-Off
[] All critical tests passed
[] Ready for staging deployment
[] Ready for production deployment
```

## Conclusion

This comprehensive testing guide ensures the Smart Task Planner meets all functional, performance, and security requirements. Execute tests methodically and document results for quality assurance.
