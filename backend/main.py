from fastapi import FastAPI, Depends, HTTPException, status, Header, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import timedelta, date

from database import engine, Base, get_db
from models import User, Memory, Task
from schemas import (
    UserCreate, UserLogin, TokenResponse, UserResponse,
    MemoryCreate, MemoryUpdate, MemoryResponse,
    TaskCreate, TaskUpdate, TaskResponse, TaskProgressResponse
)
from auth import hash_password, verify_password, create_access_token
import embeddings
import graph
import reminders
import tasks

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize embeddings
embeddings.initialize_model()

# Initialize FastAPI app
app = FastAPI(
    title="MEMORA API",
    description="Premium Personal Memory Assistant API with Semantic Search",
    version="1.1.0"
)

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize embeddings, graph, and reminders on server startup"""
    print("[STARTUP] Initializing embeddings...")
    embeddings.initialize_model()
    embeddings.initialize_index()
    print("[STARTUP] Embeddings initialized successfully")
    
    print("[STARTUP] Initializing memory relationship graph...")
    graph.initialize_graph()
    
    # Get database session and rebuild graph from all existing memories
    print("[STARTUP] Rebuilding graph from all existing memories in database...")
    from database import SessionLocal
    db = SessionLocal()
    try:
        graph.rebuild_graph(db, embeddings.get_cosine_similarity)
    finally:
        db.close()
    
    print("[STARTUP] Graph initialized successfully")
    
    # Start reminder scheduler
    print("[STARTUP] Starting reminder scheduler...")
    from database import SessionLocal
    reminders.start_scheduler(SessionLocal)
    print("[STARTUP] Reminder scheduler started successfully")
    
    # Start task scheduler
    print("[STARTUP] Starting task scheduler...")
    tasks.start_task_scheduler(SessionLocal)
    print("[STARTUP] Task scheduler started successfully")


# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Clean up resources on server shutdown"""
    print("[SHUTDOWN] Stopping reminder scheduler...")
    reminders.stop_scheduler()
    print("[SHUTDOWN] Reminder scheduler stopped")
    
    print("[SHUTDOWN] Stopping task scheduler...")
    tasks.stop_task_scheduler()
    print("[SHUTDOWN] Task scheduler stopped")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173", 
        "http://localhost:5174",  # Added - Vite dev server alternate port
        "http://localhost:3000", 
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",  # Added - Vite dev server alternate port
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health Check Endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    """Check API health status"""
    return {"status": "healthy", "message": "MEMORA API is running"}

# Register Endpoint
@app.post("/register", response_model=TokenResponse, tags=["Auth"])
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """
    Register a new user.
    
    - **name**: User's full name
    - **email**: User email address
    - **password**: User password (must be at least 8 characters)
    """
    
    print(f"\n[REGISTER] New registration attempt for: {user_data.name} ({user_data.email})")
    
    try:
        # Check if email already exists
        existing_user = db.query(User).filter(User.email == user_data.email).first()
        if existing_user:
            print(f"[REGISTER] Email already exists: {user_data.email}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Validate password length
        if len(user_data.password) < 8:
            print(f"[REGISTER] Password too short for: {user_data.email}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Password must be at least 8 characters long"
            )
        
        # Create new user
        print(f"[REGISTER] Creating new user: {user_data.name} ({user_data.email})")
        hashed_password = hash_password(user_data.password)
        db_user = User(
            name=user_data.name,
            email=user_data.email,
            hashed_password=hashed_password
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        print(f"[REGISTER] User created successfully with ID: {db_user.id}")
        
        # Create JWT token
        access_token = create_access_token(data={"sub": db_user.email})
        print(f"[REGISTER] JWT token created for: {user_data.email}")
        
        response = {
            "access_token": access_token,
            "token_type": "bearer",
            "user": UserResponse.model_validate(db_user)
        }
        print(f"[REGISTER] Registration successful for: {user_data.name} ({user_data.email})")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        import traceback
        error_msg = str(e)
        print(f"[REGISTER] ERROR: {error_msg}")
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {error_msg}"
        )

# Login Endpoint
@app.post("/login", response_model=TokenResponse, tags=["Auth"])
async def login(user_data: UserLogin, db: Session = Depends(get_db)):
    """
    Login with email and password.
    
    - **email**: User email address
    - **password**: User password
    """
    
    print(f"\n[LOGIN] Login attempt for: {user_data.email}")
    
    # Find user by email
    db_user = db.query(User).filter(User.email == user_data.email).first()
    
    if not db_user:
        print(f"[LOGIN] User not found: {user_data.email}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Verify password
    if not verify_password(user_data.password, db_user.hashed_password):
        print(f"[LOGIN] Invalid password for: {user_data.email}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Create JWT token
    access_token = create_access_token(data={"sub": db_user.email})
    print(f"[LOGIN] Successful login for: {user_data.email}")
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": UserResponse.model_validate(db_user)
    }


# Dependency to get current user from Authorization header
async def get_current_user_from_header(
    authorization: str = Header(None),
    db: Session = Depends(get_db)
):
    """Extract user from Authorization header"""
    from jose import jwt
    from auth import SECRET_KEY, ALGORITHM
    
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization header"
        )
    
    try:
        # Extract bearer token
        parts = authorization.split()
        if len(parts) != 2 or parts[0].lower() != "bearer":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authorization header format"
            )
        
        token = parts[1]
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        
        if not email:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
        
        user = db.query(User).filter(User.email == email).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )
        
        return user
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Authentication failed: {str(e)}"
        )


# Memory Endpoints
@app.post("/add-memory", response_model=MemoryResponse, tags=["Memory"])
async def add_memory(
    memory_data: MemoryCreate, 
    current_user: User = Depends(get_current_user_from_header),
    db: Session = Depends(get_db)
):
    """
    Create a new memory entry.
    
    - **title**: Memory title
    - **content**: Memory content
    - **category**: Memory category
    - **importance**: Importance level (1-5)
    - **mood**: Associated mood
    - **reminder_date**: Optional reminder date
    """
    print(f"\n[ADD-MEMORY] New memory addition for user {current_user.email}")
    
    try:
        # Create new memory
        db_memory = Memory(
            title=memory_data.title,
            content=memory_data.content,
            category=memory_data.category,
            importance=memory_data.importance,
            mood=memory_data.mood,
            reminder_date=memory_data.reminder_date,
            user_id=current_user.id,
            access_count=0
        )
        db.add(db_memory)
        db.commit()
        db.refresh(db_memory)
        
        # Generate and store embedding
        text_for_embedding = f"{db_memory.title} {db_memory.content}"
        embeddings.add_embedding(db_memory.id, text_for_embedding)
        
        # Build graph edges: compare with existing memories
        print(f"[ADD-MEMORY] Building graph edges for memory {db_memory.id}...")
        existing_memories = db.query(Memory).filter(
            Memory.user_id == current_user.id,
            Memory.id != db_memory.id
        ).all()
        
        # Calculate similarity with all existing memories
        similarities = []
        for existing_memory in existing_memories:
            existing_text = f"{existing_memory.title} {existing_memory.content}"
            sim_score = embeddings.get_cosine_similarity(text_for_embedding, existing_text)
            similarities.append((existing_memory.id, sim_score))
        
        # Sort by similarity descending
        similarities.sort(key=lambda x: x[1], reverse=True)
        
        # Build graph edges
        graph_instance = graph.get_graph()
        graph_instance.build_edges_for_memory(db_memory.id, similarities)
        
        # Schedule reminder if reminder_date is set
        if db_memory.reminder_date:
            reminders.add_reminder(
                db_memory.reminder_date,
                db_memory.id,
                current_user.email,
                db_memory.title
            )
        
        print(f"[ADD-MEMORY] Memory created successfully with ID: {db_memory.id}")
        return MemoryResponse.model_validate(db_memory)
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"[ADD-MEMORY] ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create memory: {str(e)}"
        )


@app.get("/memories", response_model=list[MemoryResponse], tags=["Memory"])
async def get_memories(
    current_user: User = Depends(get_current_user_from_header),
    db: Session = Depends(get_db)
):
    """
    Get all memories for the current user.
    """
    print(f"\n[GET-MEMORIES] Fetching memories for user {current_user.email}")
    
    try:
        # Get all memories for the user
        memories = db.query(Memory).filter(Memory.user_id == current_user.id).order_by(Memory.timestamp.desc()).all()
        
        print(f"[GET-MEMORIES] Retrieved {len(memories)} memories for user {current_user.email}")
        return [MemoryResponse.model_validate(mem) for mem in memories]
        
    except Exception as e:
        print(f"[GET-MEMORIES] ERROR: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch memories: {str(e)}"
        )


@app.get("/upcoming-reminders", tags=["Memory"])
async def get_upcoming_reminders(
    hours_ahead: int = Query(24, ge=1, le=168, description="Hours ahead to look for reminders (1-168)"),
    current_user: User = Depends(get_current_user_from_header),
    db: Session = Depends(get_db)
):
    """
    Get upcoming reminders for the current user.
    
    - **hours_ahead**: Number of hours to look ahead (default: 24, max: 168 = 1 week)
    
    Returns list of memories with reminders and countdown information.
    """
    print(f"\n[UPCOMING-REMINDERS] Fetching reminders for user {current_user.email} ({hours_ahead}h ahead)")
    
    try:
        upcoming = reminders.get_upcoming_reminders(current_user.id, db, hours_ahead)
        
        print(f"[UPCOMING-REMINDERS] Found {len(upcoming)} upcoming reminders for user {current_user.email}")
        return {
            "user_id": current_user.id,
            "hours_ahead": hours_ahead,
            "count": len(upcoming),
            "reminders": upcoming
        }
        
    except Exception as e:
        print(f"[UPCOMING-REMINDERS] ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch upcoming reminders: {str(e)}"
        )


@app.put("/edit-memory/{memory_id}", response_model=MemoryResponse, tags=["Memory"])
async def edit_memory(
    memory_id: int,
    memory_data: MemoryUpdate,
    current_user: User = Depends(get_current_user_from_header),
    db: Session = Depends(get_db)
):
    """
    Update an existing memory entry.
    
    - **memory_id**: Memory ID to update
    """
    print(f"\n[EDIT-MEMORY] Editing memory {memory_id} for user {current_user.email}")
    
    try:
        # Find memory
        memory = db.query(Memory).filter(
            Memory.id == memory_id,
            Memory.user_id == current_user.id
        ).first()
        
        if not memory:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Memory not found"
            )
        
        # Check if reminder_date is being changed
        old_reminder_date = memory.reminder_date
        
        # Update fields
        update_data = memory_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(memory, key, value)
        
        db.commit()
        db.refresh(memory)
        
        # Handle reminder changes
        new_reminder_date = memory.reminder_date
        
        # If reminder_date was changed, update the scheduler
        if old_reminder_date != new_reminder_date:
            # Remove old reminders if they existed
            if old_reminder_date:
                reminders.remove_reminder(memory_id)
                print(f"[EDIT-MEMORY] Old reminder removed for memory {memory_id}")
            
            # Add new reminders if reminder_date is now set
            if new_reminder_date:
                reminders.add_reminder(
                    new_reminder_date,
                    memory_id,
                    current_user.email,
                    memory.title
                )
                print(f"[EDIT-MEMORY] New reminder scheduled for memory {memory_id}")
        
        print(f"[EDIT-MEMORY] Memory {memory_id} updated successfully")
        return MemoryResponse.model_validate(memory)
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"[EDIT-MEMORY] ERROR: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update memory: {str(e)}"
        )


@app.delete("/delete-memory/{memory_id}", tags=["Memory"])
async def delete_memory(
    memory_id: int,
    current_user: User = Depends(get_current_user_from_header),
    db: Session = Depends(get_db)
):
    """
    Delete a memory entry.
    
    - **memory_id**: Memory ID to delete
    """
    print(f"\n[DELETE-MEMORY] Deleting memory {memory_id} for user {current_user.email}")
    
    try:
        # Find memory
        memory = db.query(Memory).filter(
            Memory.id == memory_id,
            Memory.user_id == current_user.id
        ).first()
        
        if not memory:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Memory not found"
            )
        
        db.delete(memory)
        db.commit()
        
        # Delete embedding from FAISS
        embeddings.delete_memory_embedding(memory_id)
        
        # Remove from graph
        graph_instance = graph.get_graph()
        graph_instance.remove_memory(memory_id)
        
        # Remove from reminders
        reminders.remove_reminder(memory_id)
        
        print(f"[DELETE-MEMORY] Memory {memory_id} deleted successfully (also removed from graph and reminders)")
        return {"message": "Memory deleted successfully", "id": memory_id}
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"[DELETE-MEMORY] ERROR: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete memory: {str(e)}"
        )


# Search Endpoint
@app.get("/search", tags=["Memory"])
async def search_memories(
    q: str = Query(..., min_length=1, description="Search query"),
    top_k: int = Query(10, ge=1, le=50, description="Number of results to return"),
    current_user: User = Depends(get_current_user_from_header),
    db: Session = Depends(get_db)
):
    """
    Hybrid search across user's memories combining semantic and keyword search.
    
    Uses weighted scoring:
    - 60% semantic similarity (FAISS embeddings)
    - 30% keyword matching (exact text match)
    - 10% recency (timestamp based)
    
    Only returns memories with final score >= 0.40
    
    - **q**: Search query
    - **top_k**: Number of top results to return (default: 10, max: 50)
    """
    print(f"\n[SEARCH] Hybrid search initiated for: '{q}' (top_k={top_k}) by user {current_user.email}")
    
    try:
        # Perform hybrid search
        results = embeddings.hybrid_search(q, db, current_user.id, top_k=top_k)
        
        print(f"[SEARCH] Returning {len(results)} results for query: '{q}'")
        return {
            "query": q,
            "count": len(results),
            "results": results,
            "user_id": current_user.id,
            "search_type": "hybrid"
        }
        
    except Exception as e:
        print(f"[SEARCH] ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Search failed: {str(e)}"
        )


# Memory Graph Endpoint
@app.get("/graph-data", tags=["Graph"])
async def get_graph_data(
    current_user: User = Depends(get_current_user_from_header),
    db: Session = Depends(get_db)
):
    """
    Get memory relationship graph data for visualization.
    
    Returns nodes (memories) and edges (semantic relationships).
    
    Response format:
    {
        "nodes": [
            {"id": 1, "label": "Exam Anxiety", "category": "Personal", ...},
            {"id": 2, "label": "Study Plan", "category": "Learning", ...}
        ],
        "edges": [
            {"source": 1, "target": 2}
        ],
        "stats": {
            "total_nodes": 10,
            "total_edges": 24,
            "avg_degree": 4.8,
            "density": 0.267
        }
    }
    """
    print(f"\n[GRAPH] Fetching graph data for user {current_user.email}")
    
    try:
        # Get all memories for current user
        user_memories = db.query(Memory).filter(
            Memory.user_id == current_user.id
        ).all()
        
        print(f"[GRAPH] User {current_user.email} has {len(user_memories)} memories")
        
        # Get graph instance
        graph_instance = graph.get_graph()
        
        # Check if graph is empty or missing user's memories
        current_graph_nodes = set(graph_instance.get_nodes())
        user_memory_ids = {mem.id for mem in user_memories}
        missing_memories = user_memory_ids - current_graph_nodes
        
        # If graph is empty or missing memories, rebuild graph for this user
        if not current_graph_nodes or missing_memories:
            print(f"[GRAPH] Graph empty or missing {len(missing_memories)} memories, rebuilding...")
            graph.rebuild_graph_for_user(db, current_user.id, embeddings.get_cosine_similarity)
            # Get fresh instance after rebuild
            graph_instance = graph.get_graph()
        
        # Get graph data for visualization
        graph_data = graph_instance.get_graph_data(user_memories)
        
        # Get graph statistics
        stats = graph_instance.get_graph_stats()
        
        print(f"[GRAPH] Returning {len(graph_data['nodes'])} nodes and {len(graph_data['edges'])} edges for user {current_user.email}")
        
        return {
            "nodes": graph_data["nodes"],
            "edges": graph_data["edges"],
            "stats": stats
        }
        
    except Exception as e:
        print(f"[GRAPH] ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch graph data: {str(e)}"
        )


# Task Endpoints - Smart Task Planner
@app.post("/add-task", response_model=TaskResponse, tags=["Tasks"])
async def add_task(
    task_data: TaskCreate,
    current_user: User = Depends(get_current_user_from_header),
    db: Session = Depends(get_db)
):
    """
    Create a new task.
    
    - **task_text**: Task description
    - **start_date**: Task start date (YYYY-MM-DD)
    - **end_date**: Task end date for multi-day tasks (optional, YYYY-MM-DD)
    - **deadline**: Exact deadline with time (optional, ISO format)
    - **priority**: low, medium, or high
    """
    print(f"\n[ADD-TASK] New task creation for user {current_user.email}")
    
    try:
        # Create new task
        db_task = Task(
            task_text=task_data.task_text,
            start_date=task_data.start_date,
            end_date=task_data.end_date or task_data.start_date,  # Default to single-day if not specified
            deadline=task_data.deadline,
            priority=task_data.priority,
            user_id=current_user.id,
            completed=False
        )
        
        db.add(db_task)
        db.commit()
        db.refresh(db_task)
        
        # Add deadline to scheduler if specified
        if db_task.deadline:
            tasks.add_deadline_to_heap(db_task.deadline, db_task.id)
        
        print(f"[ADD-TASK] Task created successfully with ID: {db_task.id}")
        return TaskResponse.model_validate(db_task)
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"[ADD-TASK] ERROR: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create task: {str(e)}"
        )


@app.get("/tasks/today", response_model=list[TaskResponse], tags=["Tasks"])
async def get_today_tasks(
    current_user: User = Depends(get_current_user_from_header),
    db: Session = Depends(get_db)
):
    """
    Get all tasks for today (including multi-day tasks that span today).
    """
    print(f"\n[GET-TODAY-TASKS] Fetching today's tasks for user {current_user.email}")
    
    try:
        today = date.today()
        user_tasks = tasks.get_user_tasks_for_date(db, current_user.id, today)
        
        print(f"[GET-TODAY-TASKS] Retrieved {len(user_tasks)} tasks for today")
        return [TaskResponse.model_validate(task) for task in user_tasks]
        
    except Exception as e:
        print(f"[GET-TODAY-TASKS] ERROR: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch today's tasks: {str(e)}"
        )


@app.get("/tasks", response_model=list[TaskResponse], tags=["Tasks"])
async def get_all_tasks(
    current_user: User = Depends(get_current_user_from_header),
    db: Session = Depends(get_db)
):
    """
    Get all active tasks for the current user.
    """
    print(f"\n[GET-TASKS] Fetching all tasks for user {current_user.email}")
    
    try:
        user_tasks = db.query(Task).filter(
            Task.user_id == current_user.id,
            Task.completed == False
        ).order_by(Task.start_date.asc()).all()
        
        print(f"[GET-TASKS] Retrieved {len(user_tasks)} active tasks")
        return [TaskResponse.model_validate(task) for task in user_tasks]
        
    except Exception as e:
        print(f"[GET-TASKS] ERROR: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch tasks: {str(e)}"
        )


@app.put("/complete-task/{task_id}", response_model=TaskResponse, tags=["Tasks"])
async def complete_task(
    task_id: int,
    current_user: User = Depends(get_current_user_from_header),
    db: Session = Depends(get_db)
):
    """
    Mark a task as completed.
    
    - **task_id**: ID of the task to complete
    """
    print(f"\n[COMPLETE-TASK] Marking task {task_id} as completed for user {current_user.email}")
    
    try:
        # Find task
        task = db.query(Task).filter(
            Task.id == task_id,
            Task.user_id == current_user.id
        ).first()
        
        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )
        
        # Mark as completed
        task.completed = True
        db.commit()
        db.refresh(task)
        
        print(f"[COMPLETE-TASK] Task {task_id} marked as completed")
        return TaskResponse.model_validate(task)
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"[COMPLETE-TASK] ERROR: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to complete task: {str(e)}"
        )


@app.put("/edit-task/{task_id}", response_model=TaskResponse, tags=["Tasks"])
async def edit_task(
    task_id: int,
    task_data: TaskUpdate,
    current_user: User = Depends(get_current_user_from_header),
    db: Session = Depends(get_db)
):
    """
    Update an existing task.
    
    - **task_id**: ID of the task to update
    """
    print(f"\n[EDIT-TASK] Editing task {task_id} for user {current_user.email}")
    
    try:
        # Find task
        task = db.query(Task).filter(
            Task.id == task_id,
            Task.user_id == current_user.id
        ).first()
        
        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )
        
        # Update fields
        update_data = task_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(task, key, value)
        
        db.commit()
        db.refresh(task)
        
        print(f"[EDIT-TASK] Task {task_id} updated successfully")
        return TaskResponse.model_validate(task)
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"[EDIT-TASK] ERROR: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update task: {str(e)}"
        )


@app.delete("/delete-task/{task_id}", tags=["Tasks"])
async def delete_task(
    task_id: int,
    current_user: User = Depends(get_current_user_from_header),
    db: Session = Depends(get_db)
):
    """
    Delete a task.
    
    - **task_id**: ID of the task to delete
    """
    print(f"\n[DELETE-TASK] Deleting task {task_id} for user {current_user.email}")
    
    try:
        # Find task
        task = db.query(Task).filter(
            Task.id == task_id,
            Task.user_id == current_user.id
        ).first()
        
        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )
        
        db.delete(task)
        db.commit()
        
        print(f"[DELETE-TASK] Task {task_id} deleted successfully")
        return {"message": "Task deleted successfully", "id": task_id}
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"[DELETE-TASK] ERROR: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete task: {str(e)}"
        )


@app.get("/task-progress", response_model=TaskProgressResponse, tags=["Tasks"])
async def get_task_progress(
    current_user: User = Depends(get_current_user_from_header),
    db: Session = Depends(get_db)
):
    """
    Get task progress summary for the current user.
    
    Returns:
    - total_tasks: Total number of tasks (completed + incomplete)
    - completed_tasks: Number of completed tasks
    - today_tasks: Number of tasks for today
    - today_completed: Number of completed tasks today
    - percentage: Overall completion percentage (0-100)
    """
    print(f"\n[TASK-PROGRESS] Fetching task progress for user {current_user.email}")
    
    try:
        today = date.today()
        
        # Get all tasks
        all_tasks = db.query(Task).filter(Task.user_id == current_user.id).all()
        total_tasks = len(all_tasks)
        completed_tasks = len([t for t in all_tasks if t.completed])
        
        # Get today's tasks
        today_tasks_list = tasks.get_user_tasks_for_date(db, current_user.id, today)
        today_tasks = len(today_tasks_list)
        today_completed = len([t for t in today_tasks_list if t.completed])
        
        # Calculate percentage
        percentage = int((completed_tasks / total_tasks * 100)) if total_tasks > 0 else 0
        
        progress = TaskProgressResponse(
            total_tasks=total_tasks,
            completed_tasks=completed_tasks,
            today_tasks=today_tasks,
            today_completed=today_completed,
            percentage=percentage
        )
        
        print(f"[TASK-PROGRESS] Progress: {completed_tasks}/{total_tasks} ({percentage}%)")
        return progress
        
    except Exception as e:
        print(f"[TASK-PROGRESS] ERROR: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch task progress: {str(e)}"
        )


@app.post("/debug/echo", tags=["Debug"])
async def debug_echo(data: dict = None):
    """Echo endpoint to test connectivity from frontend"""
    print(f"\n[DEBUG/ECHO] Request received: {data}")
    return {
        "message": "✅ Backend is reachable",
        "received_data": data,
        "api_url": "http://0.0.0.0:8000"
    }

# Root Endpoint
@app.get("/", tags=["Info"])
async def root():
    """MEMORA API Root Endpoint"""
    return {
        "message": "Welcome to MEMORA API",
        "description": "Premium Personal Memory Assistant with Semantic Search",
        "docs": "/docs",
        "version": "1.1.0",
        "features": [
            "User authentication with JWT",
            "Memory CRUD operations",
            "Semantic search with embeddings",
            "FAISS vector indexing",
            "Real-time memory management"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
