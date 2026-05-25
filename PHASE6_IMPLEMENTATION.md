# MEMORA Phase 6: Smart Task Planner Implementation

## Overview

Successfully implemented a comprehensive Smart Task Planner system for MEMORA that extends beyond simple to-do lists with intelligent task management, automatic carry-forward, and deadline tracking.

## Features Implemented

### 1. **Database Design**
- **Table**: `tasks` with columns:
  - `id`: Primary key
  - `task_text`: Task description (max 500 chars)
  - `start_date`: When task begins (DATE)
  - `end_date`: Optional end date for multi-day tasks (DATE)
  - `deadline`: Optional specific deadline with time (DATETIME)
  - `priority`: low / medium / high
  - `completed`: Boolean flag
  - `user_id`: User isolation
  - `created_at`: Timestamp

### 2. **Task Types Supported**

#### Single-Day Tasks
```
Example: "Finish assignment today"
- start_date = 2025-03-16
- end_date = 2025-03-16 (or NULL, defaults to start_date)
```

#### Multi-Day Tasks
```
Example: "Prepare project presentation"
- start_date = 2025-03-16 (Monday)
- end_date = 2025-03-20 (Friday)
- Task appears every day in this range
```

### 3. **Smart Carry-Forward System**

**When**: Every night at 23:59
**Logic**:
1. Query all incomplete tasks where `end_date >= today`
2. For single-day tasks: Move `start_date` and `end_date` to tomorrow
3. For multi-day tasks: Move `start_date` to tomorrow, keep `end_date`
4. Automatically maintain task continuity without user intervention

**Email Notification**:
- Sends end-of-day reminder email listing all incomplete tasks
- Informs user that tasks will be carried forward
- HTML-formatted professional email with MEMORA branding

### 4. **Min-Heap Deadline Scheduler**

**Implementation**: `tasks.py`
- Uses Python's `heapq` for efficient deadline tracking
- Structure: `(deadline_timestamp, task_id)` pairs
- **Checks every minute** for reached deadlines
- Sends email reminder if deadline reached and task incomplete

**Performance**: 
- O(log n) insertion/deletion
- O(1) min deadline check
- Efficient for thousands of tasks

### 5. **Priority-Based Visualization**

| Priority | Color | RGB Value | Icon |
|----------|-------|-----------|------|
| High | Red | `bg-red-500` | ⚠️ |
| Medium | Yellow | `bg-yellow-500` | ⏳ |
| Low | Green | `bg-green-500` | ✓ |

### 6. **Frontend Features**

#### Dashboard Sections
1. **Today's Tasks** - All tasks for today (sorted by priority)
2. **Upcoming Tasks** - Future single-day tasks
3. **Multi-Day Tasks** - Tasks spanning multiple days
4. **Completed Tasks** - Finished tasks with strikethrough styling

#### Progress Tracking
- **Daily Progress Bar**: Visual representation of today's completion
- **Overall Progress**: Percentage of all tasks completed
- **Task Count**: Display format `3 / 5` (completed / total)

#### Motivational Messages
- **Pending Tasks**: "You have 2 tasks remaining. Let's complete them together!"
- **All Completed**: "🎉 Excellent! You've completed all tasks for today!"

#### Task Cards
- Task title with truncation for long text
- Priority badge with color-coding
- Start date display
- Optional deadline with formatted time
- Multi-day range display
- Checkbox for quick completion
- Delete button with confirmation

### 7. **Task Operations**

#### Create Task
```bash
POST /add-task
Body: {
  "task_text": "Finish AI assignment",
  "start_date": "2025-03-16",
  "end_date": "2025-03-16",  # Optional
  "deadline": "2025-03-16T18:00:00",  # Optional
  "priority": "high"
}
```

#### Get Today's Tasks
```bash
GET /tasks/today
Response: Array of tasks for today
```

#### Get All Tasks
```bash
GET /tasks
Response: Array of all incomplete tasks
```

#### Complete Task
```bash
PUT /complete-task/{task_id}
Response: Updated task object
```

#### Edit Task
```bash
PUT /edit-task/{task_id}
Body: Partial update of task fields
```

#### Delete Task
```bash
DELETE /delete-task/{task_id}
```

#### Task Progress
```bash
GET /task-progress
Response: {
  "total_tasks": 25,
  "completed_tasks": 15,
  "today_tasks": 5,
  "today_completed": 3,
  "percentage": 60
}
```

## Backend Implementation

### File: `backend/tasks.py`

**Core Functions**:
1. `send_task_email()` - Email notifications
2. `get_user_tasks_for_date()` - Query tasks by date range
3. `get_user_incomplete_tasks_for_date()` - Query incomplete tasks
4. `carry_forward_incomplete_tasks()` - Nightly carry-forward logic
5. `check_deadline_reminders()` - Deadline checking
6. `add_deadline_to_heap()` - Add to min-heap
7. `task_scheduler_loop()` - Background scheduler thread
8. `start_task_scheduler()` - Initialize scheduler
9. `stop_task_scheduler()` - Clean shutdown

**Scheduler Details**:
- Runs in background daemon thread
- Checks every 60 seconds
- Carry-forward check at 23:59 once per day
- Graceful shutdown on server stop

### File: `backend/main.py` (Updated)

**New Imports**:
```python
from models import Task
from schemas import TaskCreate, TaskUpdate, TaskResponse, TaskProgressResponse
import tasks
```

**New Endpoints**:
- `POST /add-task` - Create task
- `GET /tasks/today` - Today's tasks
- `GET /tasks` - All incomplete tasks
- `PUT /complete-task/{task_id}` - Mark complete
- `PUT /edit-task/{task_id}` - Update task
- `DELETE /delete-task/{task_id}` - Delete task
- `GET /task-progress` - Progress summary

**Startup/Shutdown**:
- Initializes task scheduler on startup
- Stops scheduler gracefully on shutdown

### File: `backend/models.py` (Updated)

```python
class Task(Base):
    __tablename__ = "tasks"
    
    id = Column(Integer, primary_key=True)
    task_text = Column(String, nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=True)
    deadline = Column(DateTime, nullable=True)
    priority = Column(String, default="medium")
    completed = Column(Boolean, default=False)
    user_id = Column(Integer, nullable=False)
    created_at = Column(DateTime, server_default=func.now())
```

### File: `backend/schemas.py` (Updated)

```python
class TaskCreate(BaseModel):
    task_text: str  # 1-500 chars
    start_date: date
    end_date: Optional[date] = None
    deadline: Optional[datetime] = None
    priority: str  # "low", "medium", "high"

class TaskResponse(BaseModel):
    id: int
    task_text: str
    start_date: date
    end_date: Optional[date]
    deadline: Optional[datetime]
    priority: str
    completed: bool
    user_id: int
    created_at: datetime

class TaskProgressResponse(BaseModel):
    total_tasks: int
    completed_tasks: int
    today_tasks: int
    today_completed: int
    percentage: int
```

## Frontend Implementation

### File: `frontend/src/pages/SmartPlannerPage.jsx`

**Component Structure**:
```jsx
SmartPlannerPage
├── Header (Title + Description)
├── Error Message Display
├── Progress Bar Section
│   ├── Daily Progress Visual
│   ├── Overall Progress Stats
│   └── Motivational Message
├── Add Task Button
├── Add Task Form (Conditional)
│   ├── Task Text Input
│   ├── Start Date Picker
│   ├── End Date Picker (Optional)
│   ├── Deadline Picker (Optional)
│   ├── Priority Dropdown
│   └── Submit/Cancel Buttons
└── Tasks Grid (2 columns)
    ├── Today's Tasks
    ├── Upcoming Tasks
    ├── Multi-Day Tasks
    └── Completed Tasks
```

**Key Features**:
- Real-time API integration
- Task filtering and organization
- Priority-based sorting
- Responsive grid layout (1 column mobile, 2 columns desktop)
- Loading states and error handling
- Confirmation dialogs for destructive actions
- Local date formatting for internationalization

### File: `frontend/src/App.jsx` (Updated)

```jsx
<Route
  path="/smart-planner"
  element={
    <ProtectedRoute>
      <SmartPlannerPage />
    </ProtectedRoute>
  }
/>
```

### File: `frontend/src/components/Sidebar.jsx` (Updated)

```jsx
{ path: '/smart-planner', label: 'Smart Planner', icon: '📋' }
```

## User Interface

### Color Scheme
- **Background**: `#0B0B0B` (Black)
- **Card Background**: `#111111` (Dark Gray)
- **Primary Accent**: `#D4AF37` (Gold)
- **Secondary**: `#666666` (Medium Gray)
- **Text**: `#E8E8E8` (Light Gray)
- **Success**: `#10B981` (Green)
- **Warning**: `#F59E0B` (Amber)
- **Error**: `#EF4444` (Red)

### Typography
- **Headers**: 24px bold, Gold color
- **Section Title**: 20px bold, Gold color
- **Task Text**: 16px normal, Light Gray
- **Labels**: 14px medium, Light Gray
- **Helper Text**: 12px normal, Medium Gray

### Spacing
- **Page Padding**: 32px (8 × 4)
- **Section Margin**: 32px
- **Card Padding**: 16px
- **Gap Between Items**: 12px

### Responsive Behavior
- **Mobile**: Single column layout
- **Tablet**: Single column with wider cards
- **Desktop**: Two-column grid layout
- **Max Width**: 1440px

## Email Notifications

### End-of-Day Reminder Email

**Subject**: `Memora Daily Task Reminder`

**Body** (HTML):
```
You still have unfinished tasks today:

• Task 1
• Task 2
• Task 3

These tasks will be carried forward to tomorrow.
```

**Styling**: 
- Professional format with MEMORA branding
- Gold accent color (#D4AF37)
- Proper spacing and typography
- Footer with automatic note

### Deadline Reminder Email

**Subject**: `Memora Task Deadline Reminder: {Task Name}`

**Triggered**: When deadline time is reached and task incomplete

## Technical Specifications

### Dependencies
- **Backend**: FastAPI, SQLAlchemy, SQLite, APScheduler
- **Frontend**: React, React Router, Tailwind CSS, Lucide Icons

### Performance
- **Database**: Indexed on `user_id`, `completed`, `start_date`
- **Min-Heap**: O(log n) complexity
- **Email**: Asynchronous, non-blocking
- **Scheduler**: Single background thread, checks every 60 seconds

### Security
- **User Isolation**: All tasks filtered by `user_id`
- **Authentication**: JWT Bearer token required
- **Input Validation**: Pydantic schemas with constraints
- **Email Credentials**: Environment variables (.env)

## Testing & Verification

### Functional Testing
1. ✅ Create single-day task
2. ✅ Create multi-day task
3. ✅ Complete task
4. ✅ Delete task
5. ✅ Edit task properties
6. ✅ View today's tasks
7. ✅ View upcoming tasks
8. ✅ View multi-day tasks
9. ✅ View completed tasks
10. ✅ Progress calculation

### Endpoint Testing
```bash
# Create task
curl -X POST http://localhost:8000/add-task \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"task_text":"Sample task","start_date":"2025-03-16","priority":"high"}'

# Get today's tasks
curl -X GET http://localhost:8000/tasks/today \
  -H "Authorization: Bearer YOUR_TOKEN"

# Mark complete
curl -X PUT http://localhost:8000/complete-task/1 \
  -H "Authorization: Bearer YOUR_TOKEN"

# Get progress
curl -X GET http://localhost:8000/task-progress \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Workflow Example

### Scenario: Project Deadline (3 Days)

**Day 1 (Monday)**:
1. User creates task: "Prepare project presentation" (Mar 16-18, High priority, Deadline: Mar 18 6PM)
2. Task appears in "Multi-Day Tasks" section
3. Task shows date range: "Mar 16 to Mar 18"
4. Min-heap adds deadline to scheduler

**Day 2 (Tuesday)**:
1. Task still visible in "Multi-Day Tasks"
2. Start date remains Mar 16 (entire range shown)
3. User can mark complete early if finished

**Day 3 (Wednesday)**:
1. Task shows as final day in range
2. At 18:00 (6 PM), deadline reminder email sent
3. If not completed at 23:59, carry-forward logic checks

**Post 23:59**:
1. If incomplete, task would normally carry forward
2. But since end_date is today, it becomes complete or gets moved based on user preference

## Future Enhancements

1. **Recurring Tasks**: Weekly/monthly repetition
2. **Task Categories**: Organize by project/area
3. **Subtasks**: Break down complex tasks
4. **Time Tracking**: Track hours spent
5. **Task Dependencies**: Task A must complete before Task B
6. **Calendar View**: Visual timeline of tasks
7. **Smart Suggestions**: AI-powered insights
8. **Collaboration**: Share tasks with others
9. **Mobile App**: Native iOS/Android apps
10. **Offline Support**: Sync when online

## Conclusion

The Smart Task Planner transforms MEMORA from a memory assistant into a comprehensive personal productivity platform. With automatic carry-forward, intelligent scheduling, and beautiful UI, users can manage their daily work with confidence.

The system is designed to be:
- **Intelligent**: Automatic carry-forward reduces manual management
- **Reliable**: Min-heap scheduler ensures deadline accuracy
- **Beautiful**: Premium gold/black theme maintains MEMORA aesthetic
- **Efficient**: Optimized database queries and background processing
- **Secure**: Full user isolation and JWT authentication
