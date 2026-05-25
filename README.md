# MEMORA - Phase 3: Memory Relationship Graph ✅

## Project Overview

MEMORA is a premium personal memory assistant application with **semantic memory retrieval**, **knowledge graph visualization**, **hybrid search**, and intelligent memory relationships.

**Current Phase:** Phase 3 - Memory Relationship Graph (COMPLETE ✅)  
**Overall Status:** Multi-phase system delivering progressive feature enhancements

---


## Screenshots

### Login Page
![Login Page](screenshots/login.png)

### Signup Page
![Signup Page](screenshots/signup.png)

### Dashboard
![Dashboard](screenshots/dashboard.png)

### Memory Page
![Memory Page](screenshots/memory.png)

### Reminders Page
![Reminders Page](screenshots/remainders.png)

### Email Notification
![Email Notification](screenshots/email-notification.png)

### Graph Page
![Graph Page](screenshots/graph.png)

### Settings Page
![Settings Page](screenshots/settings.png)


## Project Structure

```
Memora final/
├── backend/                    # FastAPI Backend
│   ├── main.py                # FastAPI app with auth endpoints
│   ├── database.py            # SQLAlchemy database setup
│   ├── models.py              # User database model
│   ├── schemas.py             # Pydantic schemas
│   ├── auth.py                # Authentication utilities (JWT, bcrypt)
│   ├── requirements.txt        # Python dependencies
│   └── .env.example           # Environment variables template
│
├── frontend/                   # React + Vite Frontend
│   ├── src/
│   │   ├── pages/
│   │   │   ├── LoginPage.jsx  # Login page
│   │   │   ├── RegisterPage.jsx # Register page
│   │   │   └── DashboardPage.jsx # Dashboard (Protected Route)
│   │   ├── components/
│   │   │   ├── AuthForm.jsx   # Reusable auth form
│   │   │   └── ProtectedRoute.jsx # Route protection
│   │   ├── styles/
│   │   │   └── globals.css    # Global styles + Tailwind
│   │   ├── App.jsx            # Main app with routing
│   │   └── main.jsx           # React entry point
│   ├── index.html             # HTML template
│   ├── package.json           # NPM dependencies
│   ├── vite.config.js         # Vite configuration
│   ├── tailwind.config.js     # Tailwind CSS config
│   ├── postcss.config.js      # PostCSS config
│   └── .env.example           # Environment variables template
│
└── README.md                   # This file
```

---

## Tech Stack

### Backend
- **Framework**: FastAPI (Python)
- **Database**: SQLite with SQLAlchemy ORM
- **Authentication**: JWT + bcrypt
- **AI/ML**:
  - **FAISS** (Facebook AI Similarity Search) - Vector indexing
  - **Sentence Transformers** (all-MiniLM-L6-v2) - 384-dim embeddings
  - **L2 Normalization** - Cosine similarity computation
- **Graph Processing**: Adjacency list (JSON-based)
- **Server**: Uvicorn

### Frontend
- **Library**: React 18
- **Build Tool**: Vite
- **Styling**: TailwindCSS
- **Routing**: React Router v6
- **HTTP Client**: Axios
- **Graph Visualization**: Cytoscape.js (force-directed layouts)
- **Theme**: Premium black (#0B0B0B) & gold (#D4AF37)

---

## Features

### Phase 1: Authentication ✅
- ✅ JWT-based user authentication
- ✅ Bcrypt password hashing
- ✅ Protected routes
- ✅ User isolation

### Phase 2: Memory Management ✅
- ✅ Create, read, update, delete memories
- ✅ Memory categories (7 types)
- ✅ Importance ratings (1-5 stars)
- ✅ Mood tracking
- ✅ Reminders and timestamps
- ✅ Professional dashboard with memory grid
- ✅ Quick memory addition form
- ✅ Input validation and error handling

### Phase 3: Memory Relationship Graph ✅
- ✅ **Semantic embeddings** using Sentence Transformers (all-MiniLM-L6-v2)
- ✅ **FAISS vector search** with cosine similarity (IndexFlatIP)
- ✅ **Hybrid search** combining:
  - 60% Semantic similarity (FAISS embeddings)
  - 30% Keyword matching (SQLite LIKE)
  - 10% Recency scoring
- ✅ **Memory relationship graph** using adjacency list structure
- ✅ **Automatic connection building**:
  - Creates edges for top 3 most similar memories
  - Threshold: similarity > 0.55
  - Efficient O(1) neighbor lookup
- ✅ **Interactive graph visualization** with Cytoscape.js:
  - Force-directed layout
  - Node selection with details sidebar
  - Graph statistics (nodes, edges, density)
  - Hover effects and highlighting
  - Drag/zoom/pan interactions
- ✅ **Graph persistence** using JSON adjacency list
- ✅ **Advanced analytics**:
  - Graph density calculation
  - Average degree computation
  - Connected component discovery
✅ Login page with email & password inputs
✅ Register page with validation
✅ JWT token storage in localStorage
✅ Protected routes (Dashboard)
✅ Responsive design
✅ Error messages and loading states
✅ Logout functionality

---

## Installation & Setup

### Prerequisites
- Python 3.8+
- Node.js 16+
- npm or yarn
- Git

### Backend Setup

1. **Navigate to the backend folder**:
```bash
cd "c:\Users\BAVISHYA\Desktop\Memora final\backend"
```

2. **Create a Python virtual environment**:
```bash
python -m venv venv
```

3. **Activate the virtual environment**:
```bash
# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

4. **Install dependencies**:
```bash
pip install -r requirements.txt
```

5. **Create a `.env` file** (optional, for production):
```bash
# Copy the example
copy .env.example .env

# Edit .env with your configurations (or use defaults)
```

6. **Run the backend server**:
```bash
python main.py
```

or use Uvicorn directly:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

✅ Backend will run at: **http://localhost:8000**
📖 API Documentation: **http://localhost:8000/docs** (Swagger UI)

---

### Frontend Setup

1. **Open a new terminal and navigate to the frontend folder**:
```bash
cd "c:\Users\BAVISHYA\Desktop\Memora final\frontend"
```

2. **Install dependencies**:
```bash
npm install
```

3. **Create a `.env` file** (optional):
```bash
# Copy the example
copy .env.example .env

# Edit .env if your backend is on a different URL
# Default: http://localhost:8000
```

4. **Start the development server**:
```bash
npm run dev
```

✅ Frontend will run at: **http://localhost:5173**

---

## Usage

### 1. **Register a New User**
- Navigate to `http://localhost:5173/register`
- Enter email and password (minimum 8 characters)
- Click "Register"
- JWT token is automatically stored in localStorage
- You'll be redirected to the Dashboard

### 2. **Login**
- Navigate to `http://localhost:5173/login`
- Enter your registered email and password
- Click "Login"
- JWT token is automatically stored in localStorage
- You'll be redirected to the Dashboard

### 3. **Dashboard**
- Protected route - only accessible if you have a valid JWT token
- Click "Logout" to clear the token and return to login

---

## API Endpoints

All endpoints are prefixed with `http://localhost:8000`

### Authentication Endpoints

#### 1. **Register User**
```
POST /register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "password123"
}

Response (201):
{
  "access_token": "eyJhbGci...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "email": "user@example.com",
    "created_at": "2026-03-11T10:30:00"
  }
}
```

#### 2. **Login User**
```
POST /login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "password123"
}

Response (200):
{
  "access_token": "eyJhbGci...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "email": "user@example.com",
    "created_at": "2026-03-11T10:30:00"
  }
}
```

### Other Endpoints

#### 3. **Health Check**
```
GET /health

Response:
{
  "status": "healthy",
  "message": "MEMORA API is running"
}
```

#### 4. **Root Endpoint**
```
GET /

Response:
{
  "message": "Welcome to MEMORA API",
  "description": "Premium Personal Memory Assistant",
  "docs": "/docs",
  "version": "1.0.0"
}
```

---

## Database Schema

### Users Table

```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email VARCHAR UNIQUE NOT NULL,
    hashed_password VARCHAR NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

---

## Design Theme

### Colors
- **Background**: #0B0B0B (Premium Black)
- **Cards**: #121212 (Slightly lighter black)
- **Accent**: #D4AF37 (Gold)
- **Accent Dark**: #B8960F (Gold Dark)

### Typography
- **Font**: System default (Inter fallback)
- **Heading**: Bold with gold gradient
- **Body**: Regular gray text

### UI Elements
- Gold borders on cards
- Smooth transitions on hover
- Glowing gold effect on focus
- Modern Linear/Notion-inspired design

---

## Environment Variables

### Backend (.env)
```
SECRET_KEY=your-super-secret-key-change-this-in-production
DATABASE_URL=sqlite:///./memora.db
```

### Frontend (.env)
```
VITE_API_URL=http://localhost:8000
```

---

## Troubleshooting

### Backend Issues

**1. Port Already in Use**
```bash
# If port 8000 is already in use, use a different port:
uvicorn main:app --reload --host 0.0.0.0 --port 8001
```

**2. Database Errors**
```bash
# The database is automatically created on first run
# Delete memora.db if you want to reset:
rm memora.db  # On macOS/Linux
del memora.db  # On Windows
```

**3. Dependency Issues**
```bash
# Ensure you're in the virtual environment
pip install --upgrade pip
pip install -r requirements.txt
```

### Frontend Issues

**1. Port Already in Use**
```bash
# Vite will automatically use the next available port (5174, 5175, etc.)
```

**2. CORS Errors**
- Ensure backend is running on http://localhost:8000
- Check `.env` in frontend (VITE_API_URL)
- Backend has CORS enabled for http://localhost:5173

**3. Node Modules Issues**
```bash
rm -r node_modules
npm install
```

---

## Phase 3: Memory Relationship Graph Architecture

### Overview
Phase 3 extends MEMORA with semantic memory retrieval, hybrid search, and interactive knowledge graph visualization using FAISS embeddings and Cytoscape.js.

### Core Components

#### 1. Semantic Embeddings (Sentence Transformers)
- **Model**: `all-MiniLM-L6-v2` (384-dimensional vectors)
- **Purpose**: Convert memory text into semantic vectors
- **Features**:
  - Lightweight (33M parameters)
  - Fast inference (~50ms per memory)
  - Pre-trained on semantic similarity

#### 2. Vector Indexing (FAISS)
- **Type**: `IndexFlatIP` (Inner Product)
- **Why IP?**: Uses normalized L2 vectors to compute cosine similarity
- **Range**: 0-1 (0=orthogonal, 1=identical)
- **Performance**: 
  - 10 memories: ~1ms query
  - 100 memories: ~10ms query
  - 1000 memories: ~100ms query

#### 3. Memory Relationship Graph
- **Structure**: Adjacency list (JSON)
- **Edges**: Created for semantic matches (similarity > 0.55)
- **Constraints**: Max 3 neighbors per memory (prevents dense graphs)
- **Storage**: `graph.json` in backend directory

#### 4. Hybrid Search Engine
```
Final Score = (0.6 × Semantic) + (0.3 × Keyword) + (0.1 × Recency)
```
- **Semantic**: FAISS cosine similarity
- **Keyword**: SQLite LIKE pattern matching
- **Recency**: Time decay over 180 days
- **Threshold**: 0.30 (returns all meaningful matches)

### API Endpoints (Phase 3)

#### Memory Management (Updated)
```
POST /add-memory
- Creates memory in database
- Generates 384-dim embedding with Sentence Transformers
- Builds graph edges to top 3 most similar existing memories
- Threshold: similarity > 0.55
- Response: Memory object with ID

DELETE /delete-memory/:id
- Removes memory from database
- Deletes embedding from FAISS index
- Removes node from graph (adjacency list)
- Cleans up all edges connected to node

GET /memories
- Returns all memories for authenticated user
- Includes semantic metadata

PUT /edit-memory/:id
- Updates memory content
- Re-generates embedding and FAISS entry
- Updates graph relationships
```

#### New Graph Endpoints
```
GET /graph-data
- Returns graph in Cytoscape.js format
- Response includes:
  - nodes: Array of {id, label, category, mood, importance}
  - edges: Array of {source, target}
  - stats: {total_nodes, total_edges, avg_degree, density}

GET /search?q=query
- Hybrid search combining semantic + keyword + recency
- Returns ranked results with scores
- Uses threshold 0.30 for broad matching
```

### Graph Data Structure

**Adjacency List Format (graph.json):**
```json
{
  "1": [3, 5, 7],
  "3": [1, 2],
  "5": [1, 8],
  "7": [1],
  "2": [3],
  "8": [5]
}
```

**Conversion to Cytoscape Format:**
```javascript
{
  "nodes": [
    {"id": 1, "label": "Memory Title", "category": "Personal", ...},
    {"id": 3, "label": "Another Memory", "category": "Work", ...},
    ...
  ],
  "edges": [
    {"source": 1, "target": 3},
    {"source": 1, "target": 5},
    ...
  ]
}
```

### User Interface

#### Memory Graph Page
- **Layout**: Force-directed (Cose algorithm)
- **Node Styling**:
  - Color: Gold (#D4AF37)
  - Size: 60×60px (75×75px on hover)
  - Label: Memory title (truncated)
  - Category metadata on click

- **Edge Styling**:
  - Color: Gray (#666666)
  - Width: 1px
  - Undirected (no arrows)

- **Interactions**:
  - Click node → Show details in sidebar
  - Hover node → Enlarge and highlight
  - Drag → Pan canvas
  - Scroll → Zoom in/out
  - Click canvas → Deselect

- **Right Sidebar**:
  - Graph statistics (nodes, edges, degree, density)
  - Legend (color meanings)
  - Selected node details
  - Interactive instructions

### Example Workflow

**Create Semantic Relationships:**
```
Memory 1: "Exam anxiety about next week"
Memory 2: "Study session preparation"
Memory 3: "Made coffee this morning"

Embedding Similarities:
- Similarity(1, 2) = 0.87 ✅ Connect (> 0.55)
- Similarity(1, 3) = 0.18 ❌ Ignore (< 0.55)
- Similarity(2, 3) = 0.15 ❌ Ignore

Result Graph:
1 ↔ 2
3 (isolated)
```

### Performance Metrics

**Graph Building (add-memory):**
- Embedding generation: 50ms
- N similarity calculations: 100ms × N
- Graph update: 10ms
- Total: ~50ms + 100ms×N

**Example Times:**
- 10 existing memories: ~1.05s
- 50 existing memories: ~5.05s
- 100 existing memories: ~10.05s

**Graph Query (get neighbors):**
- O(1) average case (hash table lookup)
- Essentially instant

### Files Modified/Created

**New Files:**
- `backend/graph.py` - MemoryGraph class (400+ lines)
- `MEMORY_GRAPH_DOCUMENTATION.md` - Complete guide
- `MEMORY_GRAPH_STATUS.md` - Implementation status

**Modified Files:**
- `backend/main.py` - graph integration, new /graph-data endpoint
- `backend/embeddings.py` - get_cosine_similarity() function
- `frontend/package.json` - Added cytoscape dependency
- `frontend/src/pages/MemoryGraphPage.jsx` - Complete Cytoscape implementation

### Configuration

**Threshold Settings (backend/graph.py):**
```python
SIMILARITY_THRESHOLD = 0.55  # Edge creation threshold
MAX_NEIGHBORS = 3            # Max connections per memory
```

**Search Settings (backend/embeddings.py):**
```python
RELEVANCE_THRESHOLD = 0.30   # Minimum score for search results
SEMANTIC_WEIGHT = 0.6        # Weight for FAISS similarity
KEYWORD_WEIGHT = 0.3         # Weight for keyword matching
RECENCY_WEIGHT = 0.1         # Weight for time decay
```

### Testing Phase 3

**Quick Test:**
1. Start backend: `python main.py`
2. Start frontend: `npm run dev`
3. Create 5+ related memories with similar content
4. Navigate to Memory Graph page
5. Verify:
   - Nodes appear for each memory
   - Edges connect similar memories (visible lines)
   - Statistics update correctly
   - Node click shows details in sidebar
   - Hover effects work
   - Drag/zoom interactions respond

### Next Steps (Phase 4+)

- **Phase 4**: Edit memory page
- **Phase 5**: To-do list integration
- **Phase 6**: Mood analysis dashboard
- **Phase 7**: Contextual search expansion using graph traversal
- **Phase 8**: Smart reminders system
- **Phase 9**: Dual chatbot system

---

## Next Steps (Future Phases)

**Phase 1** ✅: Authentication - COMPLETE
**Phase 2** ✅: Memory Management - COMPLETE
**Phase 3** ✅: Memory Relationship Graph - COMPLETE
**Phase 4**: Edit memory page & delete confirmation UI
**Phase 5**: To-do list management
**Phase 6**: Mood analysis dashboard
**Phase 7**: Contextual search expansion (graph-based)
**Phase 8**: Smart reminders system
**Phase 9**: Dual chatbot system (retrieval + generation)

---

## Development Tips

### Running Both Services Simultaneously

**On Windows (PowerShell)**:
```powershell
# Terminal 1 - Backend
cd "c:\Users\BAVISHYA\Desktop\Memora final\backend"
venv\Scripts\activate
python main.py

# Terminal 2 - Frontend
cd "c:\Users\BAVISHYA\Desktop\Memora final\frontend"
npm run dev
```

**On macOS/Linux**:
```bash
# Terminal 1 - Backend
cd ~/Desktop/"Memora final"/backend
source venv/bin/activate
python main.py

# Terminal 2 - Frontend
cd ~/Desktop/"Memora final"/frontend
npm run dev
```

### Testing the API

Use **Postman** or **cURL**:

```bash
# Register
curl -X POST "http://localhost:8000/register" \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'

# Login
curl -X POST "http://localhost:8000/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'
```

---

## License

© 2026 MEMORA. All rights reserved.

---

## Support

For issues or questions, please refer to the project documentation or create an issue in the repository.
