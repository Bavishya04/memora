# MEMORA Database & API Reference

## Database Schema

### Users Table
```
users (from Phase 1)
├── id (Integer, PK)
├── email (String, Unique)
├── hashed_password (String)
└── created_at (DateTime)
```

### Memories Table (NEW - Phase 2)
```
memories
├── id (Integer, PK, Auto-increment)
├── title (String, Indexed) - Max 255 chars
├── content (Text) - Full content
├── category (String, Indexed) - 'General', 'Work', 'Personal', 'Learning', 'Ideas', 'Health', 'Relationships'
├── importance (Integer) - 1-5 scale, Default: 3
├── mood (String, Optional) - 'Happy', 'Sad', 'Angry', 'Neutral', 'Excited', 'Calm', 'Anxious'
├── timestamp (DateTime) - Auto-created, Server-side
├── access_count (Integer) - Tracking views, Default: 0
├── user_id (Integer, FK→users.id, Indexed) - Owner of memory
└── reminder_date (DateTime, Optional) - For future reminders
```

## API Specifications

### Authentication
All memory endpoints require Bearer token in Authorization header:
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

Token format: JWT with `sub` claim containing user email

### POST /add-memory
**Create new memory**

Request:
```json
{
  "title": "string (required, 1-255 chars)",
  "content": "string (required, non-empty)",
  "category": "string (required)",
  "importance": "integer (1-5, default: 3)",
  "mood": "string (optional)",
  "reminder_date": "ISO-8601 datetime (optional)"
}
```

Response (200):
```json
{
  "id": 1,
  "title": "Learning React",
  "content": "Started learning React hooks...",
  "category": "Learning",
  "importance": 4,
  "mood": "Excited",
  "timestamp": "2026-03-13T10:30:00",
  "access_count": 0,
  "user_id": 1,
  "reminder_date": "2026-03-20T10:00:00"
}
```

Errors:
- 401: Missing or invalid Authorization header
- 400: Invalid input data
- 500: Server error

### GET /memories
**List all user memories**

Query Parameters: None

Response (200):
```json
[
  {
    "id": 1,
    "title": "Learning React",
    "content": "Started learning React hooks...",
    "category": "Learning",
    "importance": 4,
    "mood": "Excited",
    "timestamp": "2026-03-13T10:30:00",
    "access_count": 0,
    "user_id": 1,
    "reminder_date": null
  },
  {
    "id": 2,
    "title": "Team Meeting",
    "content": "Q2 planning session...",
    "category": "Work",
    "importance": 5,
    "mood": "Neutral",
    "timestamp": "2026-03-12T14:00:00",
    "access_count": 3,
    "user_id": 1,
    "reminder_date": null
  }
]
```

Notes:
- Ordered by timestamp DESC (newest first)
- Empty array if no memories
- All memories belong to authenticated user

### PUT /edit-memory/{memory_id}
**Update memory (partial update)**

Path Parameters:
- `memory_id` (integer, required)

Request (all fields optional):
```json
{
  "title": "string",
  "content": "string",
  "category": "string",
  "importance": "integer (1-5)",
  "mood": "string",
  "reminder_date": "ISO-8601 datetime or null"
}
```

Response (200):
```json
{
  "id": 1,
  "title": "Updated Title",
  "content": "Updated content...",
  "category": "Learning",
  "importance": 5,
  "mood": "Excited",
  "timestamp": "2026-03-13T10:30:00",
  "access_count": 0,
  "user_id": 1,
  "reminder_date": "2026-03-20T10:00:00"
}
```

Errors:
- 401: Unauthorized
- 404: Memory not found or doesn't belong to user
- 400: Invalid input data
- 500: Server error

### DELETE /delete-memory/{memory_id}
**Delete memory**

Path Parameters:
- `memory_id` (integer, required)

Response (200):
```json
{
  "message": "Memory deleted successfully",
  "id": 1
}
```

Errors:
- 401: Unauthorized
- 404: Memory not found or doesn't belong to user
- 500: Server error

## Field Validation

### Title
- Type: String
- Required: Yes
- Min length: 1
- Max length: 255
- Not all whitespace

### Content
- Type: String (can be very long)
- Required: Yes
- Min length: 1
- Not all whitespace

### Category
- Type: String
- Required: Yes
- Expected values: 'General', 'Work', 'Personal', 'Learning', 'Ideas', 'Health', 'Relationships'
- Case-sensitive

### Importance
- Type: Integer
- Required: No (defaults to 3)
- Valid range: 1-5
- 1 = Low, 5 = High

### Mood
- Type: String
- Required: No
- Expected values: 'Happy', 'Sad', 'Angry', 'Neutral', 'Excited', 'Calm', 'Anxious'
- Can be any string (not validated strictly)

### Reminder Date
- Type: ISO-8601 timestamp
- Required: No
- Format: 2026-03-20T10:00:00 or with timezone
- Future dates recommended

## Pydantic Models

### MemoryBase
```python
class MemoryBase(BaseModel):
    title: str (min=1, max=255)
    content: str (min=1)
    category: str
    importance: int = 3 (ge=1, le=5)
    mood: Optional[str] = None
    reminder_date: Optional[datetime] = None
```

### MemoryCreate
Inherits from MemoryBase - no additional fields

### MemoryUpdate
All fields optional:
```python
class MemoryUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    category: Optional[str] = None
    importance: Optional[int] = None
    mood: Optional[str] = None
    reminder_date: Optional[datetime] = None
```

### MemoryResponse
Full memory object returned from API:
```python
class MemoryResponse(MemoryBase):
    id: int
    user_id: int
    timestamp: datetime
    access_count: int
```

## Example cURL Commands

### Login
```bash
curl -X POST http://localhost:8000/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123"
  }' | jq .access_token
```

### Add Memory
```bash
curl -X POST http://localhost:8000/add-memory \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Learning Python",
    "content": "Started with decorators and async/await",
    "category": "Learning",
    "importance": 4,
    "mood": "Excited"
  }'
```

### Get All Memories
```bash
curl -X GET http://localhost:8000/memories \
  -H "Authorization: Bearer <TOKEN>" | jq .
```

### Update Memory
```bash
curl -X PUT http://localhost:8000/edit-memory/1 \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "importance": 5,
    "mood": "Happy"
  }'
```

### Delete Memory
```bash
curl -X DELETE http://localhost:8000/delete-memory/1 \
  -H "Authorization: Bearer <TOKEN>"
```

## Rate Limits & Constraints

- No rate limiting in Phase 2
- No pagination (gets all memories at once)
- Memory size: No hard limit (depends on SQLite)
- String field limits: 255 chars for title, unlimited for content
- Importance: 1-5 only
- 1 user can have unlimited memories

## Indexing Strategy

```
users
├── id (Primary Key)
└── email (Unique Index)

memories
├── id (Primary Key)
├── category (Index) - for filtering by category
├── user_id (Index) - for fetching user's memories
└── title (Index) - for potential future search
```

---

Last Updated: Phase 2 Implementation
