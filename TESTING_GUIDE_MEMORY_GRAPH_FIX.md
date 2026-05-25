# 🧪 How to Test the Memory Graph Fix

**Current Status:**
- ✅ Backend: Running on `http://localhost:8000`
- ✅ Frontend: Running on `http://localhost:5174`
- ✅ Code: MemoryGraphPage fixed with correct token key and API URL
- ⏳ Next: Test the complete flow

---

## 🎯 Quick Test (5 Minutes)

### Step 1: Open the Application
```
1. Open your browser
2. Go to: http://localhost:5174
3. You should see the login page
```

### Step 2: Login
```
1. Enter your registered email
2. Enter your password
3. Click "Login"
4. ✅ Should redirect to Dashboard
```

✅ **Check:** If you see the Dashboard with memories, the login and token storage is working correctly.

### Step 3: Click Memory Graph
```
1. In the sidebar, click "Memory Graph"
2. The page should load (might show "Loading memory graph...")
3. ✅ Should NOT redirect to login
```

✅ **Success Criteria:** 
- You see the "Memory Graph" page
- The title says "Memory Graph" with subtitle "Visualize semantic relationships between your memories"
- Loading spinner appears briefly, then graph loads

---

## 🔍 Debugging with Browser DevTools

### To Verify Token Storage

**Open DevTools:**
1. Press `F12` in browser
2. Go to "Application" tab (or "Storage" in Firefox)
3. Click "Local Storage"
4. Find your domain (localhost:5174)
5. Look for key: `token`

**You should see:**
```
Key: token
Value: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...  (JWT token)
```

✅ If the token key exists and has a value → Token storage is correct

---

### To Verify API Request

**Open DevTools Network Tab:**
1. Press `F12` and go to "Network" tab
2. Click Memory Graph in sidebar
3. Look for request to `/graph-data`
4. Click on it to see details

**You should see:**

**Request Headers:**
```
GET /graph-data HTTP/1.1
Host: localhost:8000
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

✅ The `Authorization` header should be present with `Bearer <token>`

**Response:**
```
Status: 200 OK  (not 401 Unauthorized)

{
  "nodes": [],
  "edges": [],
  "stats": {
    "total_nodes": 0,
    "total_edges": 0,
    "avg_degree": 0,
    "density": 0
  }
}
```

✅ Status should be 200, not 401

---

### To Verify Console Logs

**Open DevTools Console Tab:**
1. Press `F12` and go to "Console" tab
2. Click Memory Graph in sidebar
3. Look for messages starting with `[GRAPH]`

**You should see:**
```
[GRAPH] Fetching graph data with token: eyJhbGciOiJIUzI1NiIsInR5cC...
[GRAPH] Graph data received: {nodes: Array(0), edges: Array(0), stats: {...}}
```

✅ These messages confirm the fix is working

---

## 📊 Extended Test (10 Minutes)

### Test with Memory Creation

**Goal:** Create memories and verify graph builds automatically

**Steps:**

1. **Login and go to Dashboard**
   ```
   http://localhost:5174/dashboard
   ```

2. **Create Memory 1:**
   - Click "Add Memory" in sidebar
   - Title: "I'm anxious about my exam tomorrow"
   - Content: "The exam is next week and I haven't completed all the chapters yet. I feel worried about not being prepared..."
   - Category: Personal
   - Importance: ⭐⭐⭐⭐
   - Mood: Worried
   - Click "Create Memory"
   - ✅ Should see success message

3. **Create Memory 2 (related):**
   - Click "Add Memory" again
   - Title: "Study session for exam preparation"
   - Content: "Spent 3 hours studying chapters 1-5 for my exam. Made flashcards and practiced problems. Feeling more confident with the material..."
   - Category: Personal
   - Importance: ⭐⭐⭐⭐
   - Mood: Focused
   - Click "Create Memory"
   - ✅ Should see success message

4. **Create Memory 3 (unrelated):**
   - Click "Add Memory" again
   - Title: "Made homemade pizza"
   - Content: "Had friends over for dinner and made delicious homemade pizza from scratch. Everyone loved it..."
   - Category: Hobby
   - Importance: ⭐⭐
   - Mood: Happy
   - Click "Create Memory"
   - ✅ Should see success message

5. **Go to Memory Graph:**
   - Click "Memory Graph" in sidebar
   - ✅ Should NOT redirect to login
   - ✅ Should see graph with nodes
   - Expected: 3 nodes (one for each memory)
   - Expected: 1 edge (connecting Memory 1 and 2, since they're related)
   - Expected: Memory 3 isolated (not related to exam topic)

6. **Check Graph Statistics:**
   - Total Memories (Nodes): 3
   - Relationships (Edges): 1
   - Connected to Memory 1 and 2 by semantic relationship

---

## 🐛 Troubleshooting

### If Redirected to Login After Clicking Memory Graph

**Cause:** Token not stored correctly

**Fix:**
1. Open DevTools (F12)
2. Go to Application → Local Storage
3. Check if `token` key exists
4. If not, login again
5. Verify token appears in localStorage
6. Try Memory Graph again

### If You See "Failed to load memory graph" Error

**Check backend logs:**
```bash
# In backend terminal, look for errors starting with [GRAPH]
[GRAPH] Error messages...
```

**Common causes:**
1. Backend not running → Start with `python main.py`
2. Token invalid → Login again
3. Wrong API URL → Check if backend is on 8000

### If You See "Loading memory graph..." Forever

**Check Network Tab:**
1. Press F12 → Network
2. Look for `/graph-data` request
3. If status is 401 → Token issue
4. If no request appears → API URL might be wrong
5. If status is 200 but no data → Backend issue

### If Memory Graph Works but Shows No Nodes

This is **normal** if you have no memories yet. Create at least one memory and return to the graph.

---

## ✅ Full Test Checklist

After applying the fix, verify:

- [ ] **Login:** Can login successfully
- [ ] **Token Storage:** `token` key exists in localStorage (F12 → Application)
- [ ] **Navigation:** Clicking "Memory Graph" doesn't redirect to login
- [ ] **Page Load:** Memory Graph page loads with proper title
- [ ] **API Request:** Network tab shows `/graph-data` with status 200
- [ ] **Authorization Header:** Network request includes `Authorization: Bearer <token>`
- [ ] **Graph Display:** Graph canvas appears (even if empty)
- [ ] **Statistics:** Stats box shows numbers (0 for empty graph)
- [ ] **Console Logs:** Console shows `[GRAPH]` debug messages
- [ ] **With Data:** Create memories and verify graph updates
- [ ] **Node Display:** New memories appear as nodes
- [ ] **Edges:** Related memories are connected with lines
- [ ] **Interactions:** Can click nodes, drag, zoom

---

## 📞 If Something Goes Wrong

**Step-by-step diagnosis:**

1. **Check token in localStorage:**
   ```javascript
   // In browser console:
   localStorage.getItem('token')
   // Should return a JWT token string, not null
   ```

2. **Check backend running:**
   ```bash
   # Should see in backend terminal:
   INFO: Uvicorn running on http://0.0.0.0:8000
   ```

3. **Check frontend logs:**
   ```javascript
   // In browser console, look for:
   [GRAPH] messages
   // Should show successful graph data fetch
   ```

4. **Check API response:**
   ```javascript
   // In browser console:
   fetch('http://localhost:8000/graph-data', {
     headers: {
       'Authorization': `Bearer ${localStorage.getItem('token')}`
     }
   }).then(r => r.json()).then(d => console.log(d))
   // Should return graph data object
   ```

---

## 🎉 If All Tests Pass

**Congratulations!** The authentication fix is working correctly.

**Next steps:**
1. Create additional test memories
2. Verify graph visualization
3. Test all interactive features
4. Check graph statistics accuracy

**You're ready to:**
- Use Memory Graph feature
- Create and visualize memory relationships
- Explore semantic connections between memories

---

**Fix Applied:** March 13, 2026  
**Status:** ✅ Ready for Testing  
**Expected Outcome:** Memory Graph navigates correctly and loads data
