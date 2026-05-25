# Phase 2 Quick Start Guide

## System Overview

```
MEMORA - Personal Memory Assistant
├── Frontend (React + TailwindCSS + Vite)
│   ├── Login/Register Pages (Phase 1)
│   ├── Dashboard (Phase 2) - Shows all user memories
│   ├── Add Memory Page (Phase 2) - Form to create memories
│   ├── Sidebar Navigation (Phase 2) - 7 navigation items
│   └── Placeholder Pages (Chatbot, Graph, Settings, etc)
└── Backend (FastAPI + SQLAlchemy + SQLite)
    ├── Auth System (Phase 1) - JWT tokens
    ├── Memory CRUD API (Phase 2) - Add, List, Edit, Delete
    └── User Isolation - Each user sees only their own memories
```

## Starting the Application

### 1. Backend Setup

```bash
cd backend

# Install dependencies (if not done)
pip install -r requirements.txt

# Run the server
python -m uvicorn main:app --reload --port 8000
```

Expected output:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies (if not done)
npm install

# Run dev server
npm run dev
```

Expected output:
```
  ➜  Local:   http://localhost:5173/
```

### 3. Access the App

Open browser: `http://localhost:5173`

## User Journey

### New User
1. Click "Register" link
2. Enter email and password (8+ characters)
3. Click "Register"
4. Redirected to login

### Existing User
1. Enter credentials
2. Click "Login"
3. Dashboard loads with sidebar

### Adding a Memory
1. Click "Add Memory" in sidebar
2. Fill form:
   - **Title**: "Project Meeting Notes"
   - **Content**: "Discussed Q2 roadmap..."
   - **Category**: Select "Work"
   - **Importance**: Drag slider to 4
   - **Mood**: Select "Excited"
   - **Reminder**: Pick a date (optional)
3. Click "Save Memory"
4. Redirected to dashboard and memory appears

### Viewing Memories
- Each card shows: Title, category badge, mood, importance stars, preview, view count
- Hover over card to see Edit/Delete buttons
- Card highlight on hover shows it's interactive

### Deleting a Memory
- Click trash icon 🗑️ on card
- Confirm deletion
- Card removed from grid
- Stats updated

## Troubleshooting

### Port Already in Use
```bash
# Kill process on port 8000 (backend)
lsof -i :8000
kill -9 <PID>

# Kill process on port 5173 (frontend)
lsof -i :5173
kill -9 <PID>
```

### Token Issues
- Check Authorization header format: `Bearer <token>`
- Token should be JWT with email in "sub" claim
- Tokens expire after 24 hours

### CORS Errors
- Backend CORS is configured for localhost:5173
- Check `main.py` for allowed origins
- Frontend makes requests to `http://localhost:8000`

### Database Issues
- SQLite database auto-creates on first run
- Check `backend/` directory for `memora.db`
- Delete `.db` file to reset database

### Empty State Issues
- Check browser console for API errors
- Verify token is being sent in Authorization header
- Check backend logs for 401/403 Unauthorized

## API Endpoints Reference

| Method | Endpoint | Auth | Purpose |
|--------|----------|------|---------|
| POST | /register | ❌ | Create user account |
| POST | /login | ❌ | Get JWT token |
| GET | /health | ❌ | Health check |
| POST | /add-memory | ✅ | Create memory |
| GET | /memories | ✅ | List user memories |
| PUT | /edit-memory/{id} | ✅ | Update memory |
| DELETE | /delete-memory/{id} | ✅ | Delete memory |

## Key Features Implemented

### Dashboard
- [x] Sidebar with navigation
- [x] Memory cards grid
- [x] Quick stats (4 cards)
- [x] Add memory button
- [x] Delete memory with confirm
- [x] Loading states
- [x] Empty state UI
- [x] Responsive design

### Add Memory
- [x] Title input
- [x] Content textarea
- [x] Category dropdown
- [x] Importance slider (1-5)
- [x] Mood selector
- [x] Reminder date picker
- [x] Save/Cancel buttons
- [x] Form validation

### Backend
- [x] Memory model with all fields
- [x] 4 CRUD endpoints
- [x] JWT authentication
- [x] User isolation
- [x] Input validation
- [x] Error handling

## Debugging Tips

### Check Backend Logs
```bash
# Backend logs will show:
[ADD-MEMORY] New memory addition for user user@email.com
[GET-MEMORIES] Retrieved 3 memories for user user@email.com
[DELETE-MEMORY] Memory 1 deleted successfully
```

### Check Frontend Network Requests
1. Open DevTools (F12)
2. Go to Network tab
3. Add a memory
4. Check requests:
   - POST /add-memory (200 OK)
   - Authorization header present
   - Response has memory object with ID

### Check Browser Console
- Look for fetch errors
- Check if token is stored: `localStorage.getItem('token')`
- Check user data: `localStorage.getItem('user')`

## Testing Checklist

- [ ] Can register new account
- [ ] Can login with credentials
- [ ] Sidebar appears and navigates
- [ ] Can add memory with all fields
- [ ] New memory appears on dashboard
- [ ] Memory card shows all info correctly
- [ ] Can delete memory
- [ ] Stats update after add/delete
- [ ] Empty state shows initially
- [ ] Edit button appears on hover (UI only, edit page coming Phase 3)

## Performance Notes

- Dashboard loads memories on mount
- No pagination (optimize if >1000 memories)
- Memories ordered by timestamp (newest first)
- Each fetch hits backend endpoint
- Consider caching for next phase

---

**Need help?** Check backend logs and browser DevTools network tab for API issues!
