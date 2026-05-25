# 📡 Phase 3 API Reference - Semantic Search

## Search Endpoint

### GET /search

Performs semantic similarity search on user's memories.

#### Request

```http
GET /search?q=learning&top_k=10 HTTP/1.1
Host: localhost:8000
Authorization: Bearer <jwt_token>
Content-Type: application/json
```

#### Parameters

| Parameter | Type | Required | Default | Range | Description |
|-----------|------|----------|---------|-------|-------------|
| `q` | string | ✅ Yes | - | 1+ chars | Search query (any text) |
| `top_k` | integer | ❌ No | 10 | 1-50 | Number of results to return |

#### Query Examples

```
GET /search?q=learning
→ Search for "learning" with default 10 results

GET /search?q=python+programming&top_k=5
→ Search for "python programming" with top 5 results

GET /search?q=how%20do%20I%20manage%20time&top_k=20
→ Search for longer query with 20 results
```

#### Response Format

```json
{
  "query": "string",
  "count": 0,
  "results": [
    {
      "id": 0,
      "title": "string",
      "content": "string",
      "category": "string",
      "importance": 0,
      "mood": "string",
      "timestamp": "2024-03-13T10:30:00",
      "similarity_score": 0.95
    }
  ]
}
```

#### Response Fields

| Field | Type | Description |
|-------|------|-------------|
| `query` | string | The search query that was executed |
| `count` | integer | Number of results returned (0 means no matches) |
| `results` | array | Array of matching memories with scores |
| `results[].id` | integer | Unique memory ID |
| `results[].title` | string | Memory title |
| `results[].content` | string | Memory content (full text) |
| `results[].category` | string | Memory category |
| `results[].importance` | integer | Importance rating (1-5) |
| `results[].mood` | string | Associated mood |
| `results[].timestamp` | datetime | When memory was created (ISO 8601) |
| `results[].similarity_score` | float | Semantic similarity (0.0-1.0) |

#### Status Codes

| Code | Reason | Response |
|------|--------|----------|
| 200 | Success | Valid results (may be empty) |
| 400 | Bad Request | Invalid parameters (q too short) |
| 401 | Unauthorized | Invalid/missing JWT token |
| 500 | Server Error | FAISS or embedding error |

#### Example Responses

**Success (3 results found)**
```json
{
  "query": "python learning",
  "count": 3,
  "results": [
    {
      "id": 5,
      "title": "Python Basics",
      "content": "Learned about loops, functions, and data structures...",
      "category": "Learning",
      "importance": 4,
      "mood": "Excited",
      "timestamp": "2024-03-13T10:30:00",
      "similarity_score": 0.95
    },
    {
      "id": 8,
      "title": "My First Python Script",
      "content": "Created an automated script that reads CSV files...",
      "category": "Projects",
      "importance": 4,
      "mood": "Proud",
      "timestamp": "2024-03-12T14:15:00",
      "similarity_score": 0.88
    },
    {
      "id": 3,
      "title": "Study Session",
      "content": "Productive study session learning new concepts...",
      "category": "Learning",
      "importance": 3,
      "mood": "Focused",
      "timestamp": "2024-03-11T09:45:00",
      "similarity_score": 0.72
    }
  ]
}
```

**Success (no results)**
```json
{
  "query": "unrelated topic",
  "count": 0,
  "results": []
}
```

**Error (invalid query)**
```json
{
  "detail": "Query must be at least 1 character long"
}
```

**Error (unauthorized)**
```json
{
  "detail": "Not authenticated"
}
```

---

## Other Updated Endpoints (Phase 3 Integration)

### POST /add-memory

**What Changed**: Now generates and stores embeddings automatically.

**Example Request**
```json
{
  "title": "Learning Python",
  "content": "Today I learned about Python loops and functions...",
  "category": "Learning",
  "importance": 4,
  "mood": "Excited",
  "reminder_date": null
}
```

**New Behavior**:
1. Creates memory in database
2. Generates 384-dim embedding from title + content
3. Adds embedding to FAISS index
4. Saves index to disk
5. Returns created memory

**Example Response** (Same as before, but memory is now searchable)
```json
{
  "id": 5,
  "title": "Learning Python",
  "content": "Today I learned about Python loops and functions...",
  "category": "Learning",
  "importance": 4,
  "mood": "Excited",
  "reminder_date": null,
  "timestamp": "2024-03-13T10:30:00",
  "user_id": 1
}
```

---

### DELETE /delete-memory/{id}

**What Changed**: Now removes embeddings from FAISS index.

**Example Request**
```http
DELETE /delete-memory/5 HTTP/1.1
Host: localhost:8000
Authorization: Bearer <jwt_token>
Content-Type: application/json
```

**New Behavior**:
1. Deletes memory from database
2. Removes embedding from FAISS metadata
3. Saves updated metadata
4. Returns success response

---

## Advanced Examples

### Example 1: Basic Search

```bash
curl -X GET "http://localhost:8000/search?q=productivity&top_k=10" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**Response**: All memories related to productivity, ranked by relevance.

### Example 2: Complex Query

```bash
curl -X GET "http://localhost:8000/search?q=how%20to%20improve%20my%20coding%20skills&top_k=5" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**Response**: Top 5 memories semantically related to coding skill improvement.

### Example 3: Very Short Query

```bash
curl -X GET "http://localhost:8000/search?q=Python&top_k=20" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**Response**: Memories about Python (coding language) ranked by similarity.

### Example 4: Using Different top_k

```bash
# Get 50 results (max)
curl -X GET "http://localhost:8000/search?q=learning&top_k=50" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"

# Get only 3 results
curl -X GET "http://localhost:8000/search?q=learning&top_k=3" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

---

## Building Frontend Requests

### JavaScript/Fetch

```javascript
// Search for memories
const query = "python learning";
const topK = 10;
const token = localStorage.getItem("token");

const response = await fetch(
  `http://localhost:8000/search?q=${encodeURIComponent(query)}&top_k=${topK}`,
  {
    headers: {
      "Authorization": `Bearer ${token}`,
      "Content-Type": "application/json"
    }
  }
);

const data = await response.json();
console.log(`Found ${data.count} results`);
data.results.forEach(memory => {
  console.log(`${memory.title} - ${(memory.similarity_score * 100).toFixed(1)}%`);
});
```

### JavaScript/Axios

```javascript
import axios from "axios";

const searchMemories = async (query, topK = 10) => {
  try {
    const token = localStorage.getItem("token");
    const response = await axios.get("/search", {
      params: { q: query, top_k: topK },
      headers: {
        Authorization: `Bearer ${token}`
      }
    });
    return response.data;
  } catch (error) {
    console.error("Search failed:", error.response?.data);
  }
};

// Usage
const results = await searchMemories("python");
```

### React Component

```jsx
import { useEffect, useState } from "react";

const SearchResults = ({ query }) => {
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const search = async () => {
      const token = localStorage.getItem("token");
      const res = await fetch(
        `/search?q=${encodeURIComponent(query)}&top_k=10`,
        { headers: { Authorization: `Bearer ${token}` } }
      );
      const data = await res.json();
      setResults(data.results);
      setLoading(false);
    };

    search();
  }, [query]);

  if (loading) return <div>Searching...</div>;
  if (results.length === 0) return <div>No results found</div>;

  return (
    <div>
      Found {results.length} results:
      {results.map(memory => (
        <div key={memory.id}>
          <h3>{memory.title}</h3>
          <p>Similarity: {(memory.similarity_score * 100).toFixed(1)}%</p>
          <p>{memory.content.slice(0, 100)}...</p>
        </div>
      ))}
    </div>
  );
};
```

---

## Similarity Score Interpretation

### Raw Distance to Similarity Formula

```
similarity_score = 1 / (1 + euclidean_distance)

Distance 0   → Score 1.00 (100%) - Identical
Distance 0.5 → Score 0.67 (67%)  - Very similar
Distance 1.0 → Score 0.50 (50%)  - Similar
Distance 2.0 → Score 0.33 (33%)  - Loosely related
Distance 5.0 → Score 0.17 (17%)  - Distantly related
```

### Score Ranges

```
90-100%   🟢 GREEN   - Highly relevant
70-90%    🟡 YELLOW  - Very relevant
50-70%    🟠 ORANGE  - Somewhat relevant
0-50%     ⚫ GRAY    - Loosely related
```

---

## Performance Metrics

### Query Performance
| Dataset Size | Latency | Notes |
|---|---|---|
| 0-10 memories | <50ms | Very fast startup |
| 11-100 memories | 50-100ms | Linear growth |
| 101-1000 memories | 100-200ms | Still efficient |
| 1000+ memories | 200-500ms | Depends on HW |

### Embedding Generation
| Text Length | Time | Dimensions |
|---|---|---|
| "hi" (2 chars) | 10ms | 384 |
| "hello world" (11 chars) | 10ms | 384 |
| Medium paragraph (300 chars) | 10ms | 384 |
| Long text (3000 chars) | 15ms | 384 |

### Storage Per Memory
```
Memory Record:         ~500 bytes (title + content)
FAISS Vector:          ~1.5 KB (384 float32)
Metadata Entry:        ~100 bytes (id mapping)
Total per Memory:      ~2 KB
```

---

## Error Handling

### Common Errors

**400 Bad Request**
```json
{"detail": "Query must be at least 1 character long"}
```
**Cause**: Empty search query, `q=""` or missing `q`  
**Fix**: Provide non-empty query string

**401 Unauthorized**
```json
{"detail": "Not authenticated"}
```
**Cause**: Missing or invalid JWT token  
**Fix**: Include valid `Authorization: Bearer <token>` header

**404 Not Found**
```json
{"detail": "Not authenticated"}
```
**Cause**: Endpoint doesn't exist  
**Fix**: Verify endpoint is `/search` (with slash)

**500 Internal Server Error**
```json
{"detail": "Internal server error"}
```
**Cause**: FAISS index corrupted or embedding model failed  
**Fix**: 
1. Check backend logs
2. Delete `vector.index` and `vector_metadata.pkl`
3. Restart backend server

---

## Rate Limiting

Currently no rate limiting. For production, consider:
- Max 10 requests per second per user
- Max 100 requests per minute per user
- Max 30 result limit (currently 50)

---

## Comparison with Other Endpoints

### Keyword Search (Not Implemented)
```
GET /search?q=Python keyword=true
↓ Would only find exact text matches
↓ Limited to exact words in database
```

### Semantic Search (NEW)
```
GET /search?q=Python
↓ Finds "Python", "coding", "programming", "scripts"
↓ Understands meaning and context
↓ Returns ranked by relevance
```

---

## Authentication Details

### JWT Token
- Required in `Authorization: Bearer <token>` header
- Obtained from `/login` endpoint
- Contains `user_id` claim
- Validates user isolation (searches only return user's memories)

### Token Example
```
Header: Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

---

## OpenAPI/Swagger Docs

Auto-generated API docs available at:
```
http://localhost:8000/docs      ← Interactive Swagger UI
http://localhost:8000/redoc     ← ReDoc documentation
```

---

## Changelog

### Phase 3 (Current)
- ✅ Added `GET /search` endpoint
- ✅ Modified `POST /add-memory` to add embeddings
- ✅ Modified `DELETE /delete-memory` to remove embeddings
- ✅ Added `similarity_score` field to search results
- ✅ User isolation on search queries

### Phase 2 (Previous)
- Memory CRUD endpoints (no semantic search)
- Basic `/memories` listing

### Phase 1 (Earlier)
- Authentication endpoints (login/register)

---

**API Version**: 1.1.0  
**Last Updated**: March 13, 2024  
**Next Update**: When Phase 4 features added

---

## Support

For API issues:
1. Check `/docs` (Swagger) at http://localhost:8000/docs
2. Review backend logs for [SEARCH] messages
3. Test with curl examples above
4. Verify JWT token is valid and present
5. Ensure memory exists in database first
