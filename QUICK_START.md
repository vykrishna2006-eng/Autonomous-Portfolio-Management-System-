# Quick Start Guide - Yubi Wealth

## 🚀 Fastest Way to Run

### Option 1: One-Command (Windows)
```powershell
.\START_ALL.ps1
```

### Option 2: Docker (Any Platform)
```bash
docker-compose up --build
```

**That's it!** System will be running at:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000

---

## ⏱️ What to Expect

1. **MongoDB Connection** (~5 seconds)
2. **Backend Initialization** (~3 seconds)
3. **Frontend Build** (~10 seconds)
4. **System Ready** (~18 seconds total)

---

## 🎮 Using the System

### Step 1: Open Browser
Navigate to: http://localhost:3000

### Step 2: Login
- Email: `demo@yubi.com` (or any email)
- Password: `password` (or any password)
- Click **Login**

### Step 3: Explore
- **Dashboard**: View 50 clients, $108M AUM
- **Clients**: Search/filter all clients
- **Simulation**: Run 24-month simulations

### Step 4: Run Simulation
1. Click **Simulation** tab
2. Keep defaults (10 clients, 6 months)
3. Click **Start Simulation**
4. Wait ~10 seconds
5. See results: **0 Compliance Breaches** ✅

---

## 🛑 To Stop

### Windows:
```powershell
.\STOP_ALL.ps1
```

### Docker:
```bash
docker-compose down
```

---

## ❓ Troubleshooting

**Backend not starting?**
- Check MongoDB URI in `.env`
- Ensure Python 3.11 installed

**Frontend not loading?**
- Ensure Node.js 18+ installed
- Run `cd frontend && npm install`

**Port already in use?**
- Backend (8000): Change in `src/main.py`
- Frontend (3000): Change in `frontend/vite.config.ts`

---

## 📖 Need More Details?

See **README.md** for:
- Full architecture
- Manual setup
- Testing commands
- Configuration options
