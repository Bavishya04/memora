# QUICK START GUIDE

## 🚀 Get MEMORA Running in 5 Minutes

### Prerequisites
- Python 3.8+
- Node.js 16+

---

## Backend Setup (5 min)

### Step 1: Open Terminal in Backend Folder
```powershell
cd "c:\Users\BAVISHYA\Desktop\Memora final\backend"
```

### Step 2: Create & Activate Virtual Environment
```powershell
python -m venv venv
venv\Scripts\activate
```

### Step 3: Install Dependencies
```powershell
pip install -r requirements.txt
```

### Step 4: Run Backend
```powershell
python main.py
```

✅ **Backend ready at**: http://localhost:8000
📖 **API Docs at**: http://localhost:8000/docs

---

## Frontend Setup (5 min)

### Step 1: Open New Terminal in Frontend Folder
```powershell
cd "c:\Users\BAVISHYA\Desktop\Memora final\frontend"
```

### Step 2: Install Dependencies
```powershell
npm install
```

### Step 3: Run Frontend
```powershell
npm run dev
```

✅ **Frontend ready at**: http://localhost:5173

---

## 🎯 Test the App

1. **Open**: http://localhost:5173
2. **Register**: Create a new account with any email & password (min 8 chars)
3. **Login**: Use the same credentials to login
4. **Dashboard**: See the protected dashboard after login
5. **Logout**: Click logout to go back to login page

---

## 🔧 First API Test (Optional)

Paste this in PowerShell to test the API:

```powershell
# Register User
$response = Invoke-WebRequest -Uri "http://localhost:8000/register" `
  -Method POST `
  -Headers @{"Content-Type" = "application/json"} `
  -Body '{"email":"test@example.com","password":"password123"}'

Write-Host $response.Content

# Login (Use the same email/password)
$response = Invoke-WebRequest -Uri "http://localhost:8000/login" `
  -Method POST `
  -Headers @{"Content-Type" = "application/json"} `
  -Body '{"email":"test@example.com","password":"password123"}'

Write-Host $response.Content
```

---

## 📋 Common Commands

### Backend
```powershell
# Activate venv
venv\Scripts\activate

# Deactivate venv
deactivate

# Run with different port
uvicorn main:app --reload --port 8001
```

### Frontend
```powershell
# Build for production
npm run build

# Preview production build
npm run preview
```

---

## ❓ Troubleshooting

| Issue | Solution |
|-------|----------|
| Port 8000 in use | `uvicorn main:app --reload --port 8001` |
| Port 5173 in use | Vite auto-uses next port (5174, 5175, etc) |
| CORS Error | Ensure backend is running on localhost:8000 |
| Module Not Found | Run `pip install -r requirements.txt` or `npm install` |

---

## 📚 Next Steps

- Read [README.md](./README.md) for detailed documentation
- Check API docs at http://localhost:8000/docs
- Explore the code structure
- Plan Phase 2 features

---

**Happy coding! 🎉**
