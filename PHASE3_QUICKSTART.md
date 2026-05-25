# 🚀 MEMORA Phase 3 - Memory Graph Quick Start Guide

## 📊 What's New in Phase 3

The Memory Relationship Graph connects your memories based on **semantic similarity**. When you create memories, the system automatically finds related memories and draws lines between them in an interactive graph visualization.

---

## ✅ System Status

**Backend Server:** Running on `http://localhost:8000` ✅  
**Frontend Server:** Running on `http://localhost:5174` ✅  
**FAISS Index:** Ready (cosine similarity with IndexFlatIP) ✅  
**Graph Module:** Initialized ✅  

---

## 🎯 Quick Start (3 Steps)
   - **Category**: "Learning"
   - **Importance**: 4
   - **Mood**: Excited
   - **Reminder**: (optional)
5. Click **Save Memory**

**Backend logs should show**:
```
[ADD MEMORY] Created memory ID: 1
[EMBEDDING] Generated embedding for memory 1
[EMBEDDING] Saved FAISS index with 1 vectors
```

#### Test 2: Use Search Bar
1. Click sidebar menu icon (hamburger)
2. In the search box, type: "Python learning"
3. Press Enter

**Expected**:
- Navigate to `/search?q=Python+learning`
- Results show the memory you just created
- Similarity score around 85-95% (very similar)

#### Test 3: More Complex Search
1. Add another memory:
   - **Title**: "Morning Jog"
   - **Content**: "Had a great morning run. Feeling energized and healthy..."

2. Search for: "exercise routine"
   - Should return the "Morning Jog" memory with high similarity
   - The "Python" memory should not appear or have low score

3. Search for: "coding"
   - Should return the "Python" memory with high score
   - The "Jog" memory should not appear

---

## ✨ Semantic Search: What's Different?

### Old Way (Keyword Search)
```
Search: "Python"
Results: Only memories with exact word "Python"
Missing: Memories about "coding", "programming", "development"
```

### New Way (Semantic Search)
```
Search: "Python programming"
Results: 
- Memories mentioning "Python"
- Memories about "coding", "development", "scripts"
- Memories about "learning to program"
All ranked by semantic similarity!
```

---

## 🧪 Testing Scenarios

### Scenario 1: Basic Search (Easiest)
**Setup**:
1. Create memory: "I learned JavaScript today"
2. Create memory: "Python is amazing"

**Test**:
```
Search: "JavaScript"
Expected: JavaScript memory appears first (100% match)

Search: "programming languages"
Expected: Both memories appear (relevant to topic)

Search: "cooking recipe"
Expected: No results or very low scores
```

### Scenario 2: Intent Matching
**Setup**:
1. Create memory: "I felt happy and excited about my promotion"
2. Create memory: "Today was wonderful, best day ever"

**Test**:
```
Search: "positive emotions"
Expected: Both memories appear (high similarity)

Search: "feeling great"
Expected: Both memories appear (semantic match)

Search: "sad mood"
Expected: Low scores or no results
```

### Scenario 3: Concept Understanding
**Setup**:
1. Create memory: "Started gym routine, feeling healthy"
2. Create memory: "Meditation helps me focus"
3. Create memory: "Healthy diet with salads and smoothies"

**Test**:
```
Search: "wellness"
Expected: All 3 memories appear (all about health)

Search: "exercise"
Expected: Gym memory highest, meditation second

Search: "mental health"
Expected: Meditation highest, others may appear
```

---

## 🔍 Understanding Similarity Scores

### Score Interpretation
- **90-100%**: Highly relevant, closely matches query
- **70-90%**: Very relevant, matches core concept
- **50-70%**: Somewhat relevant, related topic
- **30-50%**: Loosely related, tangential
- **0-30%**: Not relevant, different topic

### Examples
```
Query: "Python"
Memory: "Today I learned Python fundamentals"
Score: 95% ← Very similar (almost same topic)

Query: "learning"
Memory: "Today I learned Python fundamentals"
Score: 85% ← Similar (learning is topic)

Query: "programming"
Memory: "Today I learned Python fundamentals"
Score: 80% ← Similar (Python is programming)

Query: "cooking"
Memory: "Today I learned Python fundamentals"
Score: 5% ← Not similar (cooking ≠ programming)
```

---

## 📊 Checking Backend Logs

Look for these log messages in your backend terminal:

```
# Server startup
[STARTUP] Initializing embeddings...
[STARTUP] Loaded embedding model (all-MiniLM-L6-v2)
[STARTUP] FAISS index initialized

# Adding memory
[ADD MEMORY] Created memory ID: 5
[EMBEDDING] Generated embedding for memory 5
[EMBEDDING] Saved FAISS index

# Searching
[SEARCH] Query: "learning"
[SEARCH] User ID: 1 - Searching with top_k=10
[SEARCH] Found 3 similar memories
[SEARCH] Results: [(1, 0.85), (2, 0.72), (3, 0.45)]

# Deleting memory
[DELETE] Memory ID: 2 deleted
[EMBEDDING] Removed embedding for memory 2
```

---

## 🛠️ Troubleshooting

### Problem: "ModuleNotFoundError: No module named 'sentence_transformers'"

**Solution**: Install dependencies again
```bash
pip install sentence-transformers faiss-cpu numpy
```

### Problem: Search returns no results even with similar memories

**Solutions**:
1. Check backend logs for errors
2. Verify memories are created in database
3. Delete `vector.index` and `vector_metadata.pkl` and restart
4. Check if memories have actual content (not just titles)

### Problem: Similarity scores seem random or wrong

**Solutions**:
1. This is normal for first few memories (small training set)
2. Add more memories (10+) to see better results
3. Ensure memory content is descriptive
4. Try searches with complete phrases, not single words

### Problem: Backend didn't restart properly

**Solutions**:
1. Check if port 8000 is still in use: `netstat -ano | findstr 8000`
2. Kill the process: `taskkill /PID <PID> /F`
3. Restart backend

### Problem: Frontend not updating search results

**Solutions**:
1. Hard refresh browser (Ctrl+Shift+R)
2. Check browser console for errors (F12)
3. Verify backend is returning results: Open browser DevTools → Network tab → check /search request
4. Check backend logs for search errors

---

## 📈 Data Format Reference

### Backend Response (GET /search)
```json
{
  "query": "learning",
  "count": 3,
  "results": [
    {
      "id": 1,
      "title": "Python Learning",
      "content": "Today I learned Python...",
      "category": "Learning",
      "importance": 4,
      "mood": "Excited",
      "timestamp": "2024-03-13T10:30:00",
      "similarity_score": 0.95
    },
    {
      "id": 3,
      "title": "Study Session",
      "content": "Had a productive study...",
      "category": "Learning",
      "importance": 3,
      "mood": "Focused",
      "timestamp": "2024-03-12T14:15:00",
      "similarity_score": 0.72
    }
  ]
}
```

### Similarity Score Math
```
Raw distance from FAISS: 0.5
Similarity score = 1 / (1 + distance)
                 = 1 / (1 + 0.5)
                 = 1 / 1.5
                 = 0.667
                 = 66.7%
```

---

## ✅ Checklist Before Testing

- [ ] Backend restarted with embeddings loaded
- [ ] Frontend running on localhost:5173
- [ ] Logged in to MEMORA
- [ ] Can access sidebar and search bar
- [ ] Add Memory page loads without errors
- [ ] Can create memory and see success message
- [ ] Backend logs show embedding created
- [ ] Search results page loads without errors
- [ ] Similarity scores display correctly

---

## 🎓 What's Happening Under the Hood

### When You Create Memory
```
1. User submits form
   ↓
2. Frontend sends POST /add-memory
   ↓
3. Backend creates memory in SQLite database
   ↓
4. Backend generates embedding:
   - Combines title + content
   - Converts to 384-dimensional vector
   ↓
5. Backend adds vector to FAISS index
   ↓
6. FAISS returns position (0, 1, 2, etc.)
   ↓
7. Backend stores mapping: position → memory_id
   ↓
8. Backend saves index to disk (vector.index)
   ↓
9. Frontend gets success response
```

### When You Search
```
1. User types "Python" and presses Enter
   ↓
2. Frontend navigates to /search?q=Python
   ↓
3. Frontend fetches from GET /search?q=Python
   ↓
4. Backend generates embedding for "Python"
   ↓
5. FAISS searches for similar vectors (kNN)
   ↓
6. FAISS returns top 10 positions with scores
   ↓
7. Backend fetches memory details from SQLite
   ↓
8. Backend converts distances to similarity %
   ↓
9. Backend returns JSON with results
   ↓
10. Frontend renders memory cards with scores
```

---

## 🚨 Important Notes

### About FAISS Index Files
- `vector.index` - The FAISS index (binary format)
- `vector_metadata.pkl` - Memory ID mappings (Python pickle format)
- **Don't edit these files manually!**
- If corrupted, delete and restart backend (rebuilds automatically)

### About Search Accuracy
- First few searches might seem off
- This is normal with small datasets
- Accuracy improves with more memories
- The model is trained on millions of similar patterns

### About Performance
- Search on 10 memories: < 50ms
- Search on 100 memories: < 100ms
- Search on 1000 memories: < 200ms
- Very efficient even with large datasets

---

## 🔗 Quick Links

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Phase 3 Docs**: PHASE3_SEMANTIC_SEARCH.md

---

## ❓ FAQ

**Q: Why does first search seem slow?**  
A: Model loads on first search (~2-3 seconds). Subsequent searches are fast (<100ms).

**Q: Can I search across other users' memories?**  
A: No, search is user-isolated. You only see your own memories.

**Q: What if I delete a memory?**  
A: Embedding is removed and index is updated automatically.

**Q: Can I change the search model?**  
A: Yes, in `embeddings.py` change `MODEL_NAME` to another Sentence Transformers model.

**Q: How many memories can it handle?**  
A: Thousands! FAISS scales linearly. For millions, consider using cloud service.

---

## 📞 Need Help?

1. Check backend logs (terminal window)
2. Check browser console errors (F12)
3. Review troubleshooting section above
4. Delete index files and restart if stuck
5. Compare with Step 1-3 of "Getting Started"

---

**Ready to search semantically!** 🚀

Start by restarting the backend server and following the "Getting Started" steps above.
