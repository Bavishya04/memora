import os
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from typing import Tuple, List, Dict
import pickle
from datetime import datetime

# Initialize the embedding model
MODEL_NAME = "all-MiniLM-L6-v2"
INDEX_PATH = "vector.index"
METADATA_PATH = "vector_metadata.pkl"
RELEVANCE_THRESHOLD = 0.30  # Broader threshold for better semantic matching (0.25-0.30)
SEMANTIC_WEIGHT = 0.6  # Weight for semantic similarity
KEYWORD_WEIGHT = 0.3   # Weight for keyword match
RECENCY_WEIGHT = 0.1   # Weight for recency

# Global variables
model = None
index = None
memory_to_id_map = {}  # Maps FAISS index position to memory ID

def initialize_model():
    """Initialize the sentence transformer model"""
    global model
    if model is None:
        print(f"[EMBEDDINGS] Loading model: {MODEL_NAME}")
        model = SentenceTransformer(MODEL_NAME)
        print("[EMBEDDINGS] Model loaded successfully")
    return model

def generate_embedding(text: str) -> np.ndarray:
    """Generate embedding for given text"""
    if model is None:
        initialize_model()
    
    embedding = model.encode(text, convert_to_numpy=True)
    return embedding.astype(np.float32)

def get_cosine_similarity(text1: str, text2: str) -> float:
    """
    Calculate cosine similarity between two text strings.
    
    Args:
        text1: First text
        text2: Second text
    
    Returns:
        Cosine similarity score (0-1)
    """
    embedding1 = generate_embedding(text1)
    embedding2 = generate_embedding(text2)
    
    # Normalize embeddings
    embedding1_norm = embedding1 / (np.linalg.norm(embedding1) + 1e-10)
    embedding2_norm = embedding2 / (np.linalg.norm(embedding2) + 1e-10)
    
    # Calculate cosine similarity as dot product of normalized vectors
    cosine_sim = np.dot(embedding1_norm, embedding2_norm)
    return float(cosine_sim)

def initialize_index():
    """Initialize or load FAISS index using cosine similarity (IndexFlatIP with normalization)"""
    global index, memory_to_id_map
    
    if os.path.exists(INDEX_PATH) and os.path.exists(METADATA_PATH):
        print("[EMBEDDINGS] Loading existing FAISS index (cosine similarity)...")
        try:
            index = faiss.read_index(INDEX_PATH)
            with open(METADATA_PATH, 'rb') as f:
                memory_to_id_map = pickle.load(f)
            print(f"[EMBEDDINGS] Index loaded with {index.ntotal} normalized vectors")
            return index
        except Exception as e:
            print(f"[EMBEDDINGS] Error loading index: {e}. Creating new index.")
    
    # Create new index using Inner Product (cosine similarity with normalized vectors)
    print("[EMBEDDINGS] Creating new FAISS index (cosine similarity)...")
    embedding_dim = 384  # all-MiniLM-L6-v2 produces 384-dimensional embeddings
    index = faiss.IndexFlatIP(embedding_dim)  # Inner Product for cosine similarity
    memory_to_id_map = {}
    print("[EMBEDDINGS] New index created (IndexFlatIP for normalized cosine similarity)")
    return index

def add_embedding(memory_id: int, text: str) -> bool:
    """Add embedding for a memory with L2 normalization for cosine similarity"""
    global index, memory_to_id_map
    
    try:
        if index is None:
            initialize_index()
        
        # Generate embedding
        embedding = generate_embedding(text)
        
        # Normalize embedding for cosine similarity (required for IndexFlatIP)
        embedding_normalized = np.array([embedding])
        faiss.normalize_L2(embedding_normalized)
        
        # Add normalized embedding to FAISS index
        index.add(embedding_normalized)
        
        # Store mapping (position in index -> memory_id)
        position = index.ntotal - 1
        memory_to_id_map[position] = memory_id
        
        # Save index and metadata
        save_index()
        
        print(f"[EMBEDDINGS] Added embedding for memory {memory_id} (cosine similarity normalized)")
        return True
        
    except Exception as e:
        print(f"[EMBEDDINGS] Error adding embedding: {e}")
        return False

def search_similar(query: str, top_k: int = 10) -> List[Tuple[int, float]]:
    """
    Search for semantically similar memories using FAISS with cosine similarity.
    
    Uses normalized embeddings and IndexFlatIP for proper cosine similarity scoring.
    Inner product of normalized vectors = cosine similarity (-1 to 1, typically 0 to 1).
    
    Returns:
        List of (memory_id, cosine_similarity_score) tuples sorted by similarity descending
    """
    if index is None:
        initialize_index()
    
    if index.ntotal == 0:
        print("[EMBEDDINGS] Index is empty, returning no results")
        return []
    
    try:
        # Generate embedding for query
        query_embedding = generate_embedding(query)
        
        # Normalize query embedding for cosine similarity (CRITICAL for IndexFlatIP)
        query_normalized = np.array([query_embedding])
        faiss.normalize_L2(query_normalized)
        
        # Search in FAISS for top-k results
        search_k = min(top_k, index.ntotal)
        scores, indices = index.search(query_normalized, search_k)
        
        # Convert FAISS results to memory IDs with cosine similarity scores
        results = []
        for i, score in zip(indices[0], scores[0]):
            if i == -1:  # Invalid index
                continue
            
            memory_id = memory_to_id_map.get(i)
            if memory_id is not None:
                # Inner product of normalized vectors = cosine similarity (0 to 1 range)
                cosine_similarity = float(score)
                results.append((memory_id, cosine_similarity))
        
        # Results are already sorted by score (highest first)
        print(f"[EMBEDDINGS] Semantic search found {len(results)} results for query: '{query}'")
        print(f"[EMBEDDINGS] Top score: {results[0][1]:.4f}" if results else "[EMBEDDINGS] No results")
        return results
        
    except Exception as e:
        print(f"[EMBEDDINGS] Error searching: {e}")
        import traceback
        traceback.print_exc()
        return []

def keyword_search(query: str, memories: List) -> Dict[int, float]:
    """
    Perform keyword matching on memories.
    
    Args:
        query: Search query string
        memories: List of Memory objects to search
    
    Returns:
        Dict mapping memory_id to keyword_match_score (0 or 1)
    """
    keyword_matches = {}
    query_lower = query.lower()
    keywords = query_lower.split()
    
    for memory in memories:
        title_lower = memory.title.lower()
        content_lower = memory.content.lower()
        
        # Check if any keyword matches in title or content
        matched = False
        for keyword in keywords:
            if keyword in title_lower or keyword in content_lower:
                matched = True
                break
        
        if matched:
            keyword_matches[memory.id] = 1.0
    
    print(f"[EMBEDDINGS] Keyword search found {len(keyword_matches)} matches for: '{query}'")
    return keyword_matches

def calculate_recency_score(timestamp) -> float:
    """
    Calculate recency score based on memory timestamp.
    Recent memories get higher scores.
    
    Score ranges from 0.5 to 1.0
    - 0.5 for memories older than 6 months
    - 1.0 for memories from today
    """
    if timestamp is None:
        return 0.5
    
    try:
        days_old = (datetime.utcnow() - timestamp.replace(tzinfo=None)).days
        
        # Linear decay: older than 180 days = 0.5, today = 1.0
        recency = max(0.5, 1.0 - (days_old / 180.0) * 0.5)
        return recency
    except:
        return 0.5

def hybrid_search(query: str, db_session, user_id: int, top_k: int = 10) -> List[Dict]:
    """
    Hybrid search combining semantic search and keyword search with intelligent re-ranking.
    
    Algorithm:
    1. Perform semantic search (FAISS vector similarity)
    2. Perform keyword search (exact text matching)
    3. Merge results, combining scores
    4. Apply weighted scoring:
       final_score = 0.6 * semantic + 0.3 * keyword + 0.1 * recency
    5. Filter by relevance threshold (>= 0.40)
    6. Sort by final_score descending
    
    Args:
        query: Search query string
        db_session: Database session
        user_id: User ID for filtering
        top_k: Number of results to return
    
    Returns:
        List of dicts with memory data and final_score
    """
    from models import Memory
    
    print(f"\n[HYBRID-SEARCH] Starting hybrid search for: '{query}' (user_id={user_id})")
    
    try:
        # Get user's memories from database
        user_memories = db_session.query(Memory).filter(
            Memory.user_id == user_id
        ).all()
        
        if not user_memories:
            print(f"[HYBRID-SEARCH] No memories found for user {user_id}")
            return []
        
        # STEP 1: Semantic search (FAISS)
        semantic_results = search_similar(query, top_k=len(user_memories))
        semantic_map = {memory_id: score for memory_id, score in semantic_results}
        
        # STEP 2: Keyword search (SQLite)
        keyword_map = keyword_search(query, user_memories)
        
        # STEP 3: Merge results and calculate final scores
        scored_memories = {}
        
        for memory in user_memories:
            memory_id = memory.id
            
            # Get scores from both searches
            semantic_score = semantic_map.get(memory_id, 0.0)
            keyword_score = keyword_map.get(memory_id, 0.0)
            recency_score = calculate_recency_score(memory.timestamp)
            
            # STEP 4: Calculate weighted final score
            final_score = (
                SEMANTIC_WEIGHT * semantic_score +
                KEYWORD_WEIGHT * keyword_score +
                RECENCY_WEIGHT * recency_score
            )
            
            # STEP 5: Apply relevance threshold
            if final_score >= RELEVANCE_THRESHOLD:
                scored_memories[memory_id] = {
                    "memory": memory,
                    "final_score": final_score,
                    "semantic_score": semantic_score,
                    "keyword_match": keyword_score > 0
                }
        
        # STEP 6: Sort by final_score descending and limit to top_k
        sorted_results = sorted(
            scored_memories.items(),
            key=lambda x: x[1]["final_score"],
            reverse=True
        )[:top_k]
        
        print(f"[HYBRID-SEARCH] Found {len(sorted_results)} relevant memories (threshold={RELEVANCE_THRESHOLD})")
        
        # Format results for API response
        results = []
        for memory_id, scores in sorted_results:
            memory = scores["memory"]
            content_preview = memory.content[:150] + "..." if len(memory.content) > 150 else memory.content
            
            results.append({
                "id": memory.id,
                "title": memory.title,
                "content_preview": content_preview,
                "category": memory.category,
                "importance": memory.importance,
                "mood": memory.mood,
                "timestamp": memory.timestamp,
                "similarity_score": round(scores["final_score"], 4),
                "search_score_breakdown": {
                    "semantic": round(scores["semantic_score"], 4),
                    "keyword_match": scores["keyword_match"],
                    "recency": round(scores["memory"].timestamp and 
                                   calculate_recency_score(scores["memory"].timestamp) or 0.5, 4)
                }
            })
        
        print(f"[HYBRID-SEARCH] Returning {len(results)} formatted results")
        return results
        
    except Exception as e:
        print(f"[HYBRID-SEARCH] ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return []


def save_index():
    """Save FAISS index and metadata to disk"""
    global index, memory_to_id_map
    
    try:
        if index is not None:
            faiss.write_index(index, INDEX_PATH)
            with open(METADATA_PATH, 'wb') as f:
                pickle.dump(memory_to_id_map, f)
            print("[EMBEDDINGS] Index saved successfully")
    except Exception as e:
        print(f"[EMBEDDINGS] Error saving index: {e}")

def delete_memory_embedding(memory_id: int) -> bool:
    """
    Note: FAISS IndexFlatL2 doesn't support deletion.
    For now, we'll mark as deleted in metadata.
    In production, consider using IDMap or rebuilding index.
    """
    global memory_to_id_map
    
    try:
        # Find and mark as deleted
        for position, mid in list(memory_to_id_map.items()):
            if mid == memory_id:
                del memory_to_id_map[position]
                save_index()
                print(f"[EMBEDDINGS] Marked embedding {memory_id} as deleted")
                return True
        
        print(f"[EMBEDDINGS] Embedding {memory_id} not found")
        return False
        
    except Exception as e:
        print(f"[EMBEDDINGS] Error deleting embedding: {e}")
        return False

def rebuild_index_from_db(db_session):
    """Rebuild entire FAISS index from database with cosine similarity (for recovery or cleanup)"""
    global index, memory_to_id_map
    
    from models import Memory
    
    try:
        print("[EMBEDDINGS] Rebuilding index from database (cosine similarity)...")
        
        # Create new index using IndexFlatIP for cosine similarity
        embedding_dim = 384
        index = faiss.IndexFlatIP(embedding_dim)
        memory_to_id_map = {}
        
        # Get all memories from database
        memories = db_session.query(Memory).all()
        
        for position, memory in enumerate(memories):
            # Generate embedding
            text = f"{memory.title} {memory.content}"
            embedding = generate_embedding(text)
            
            # Normalize embedding for cosine similarity
            embedding_normalized = np.array([embedding])
            faiss.normalize_L2(embedding_normalized)
            
            # Add to index
            index.add(embedding_normalized)
            memory_to_id_map[position] = memory.id
        
        # Save
        save_index()
        print(f"[EMBEDDINGS] Index rebuilt with {len(memories)} normalized vectors (cosine similarity)")
        return True
        
    except Exception as e:
        print(f"[EMBEDDINGS] Error rebuilding index: {e}")
        return False

def get_index_stats() -> dict:
    """Get statistics about the FAISS index"""
    return {
        "total_vectors": index.ntotal if index else 0,
        "index_path": INDEX_PATH,
        "metadata_path": METADATA_PATH,
        "model_name": MODEL_NAME,
        "embedding_dimension": 384
    }
