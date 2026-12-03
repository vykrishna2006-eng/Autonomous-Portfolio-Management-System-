# 🚀 One-Command Start Guide

## Windows (Your Current Setup) ✅

### **Easiest Way - Double Click!**

Just **double-click** this file in File Explorer:
```
START_ALL.ps1
```

That's it! Everything starts automatically! 🎉

---

### **Or Use PowerShell:**

```powershell
.\START_ALL.ps1
```

**What it does:**
- ✅ Checks Python virtual environment
- ✅ Installs all dependencies
- ✅ Starts backend on http://localhost:8000
- ✅ Starts frontend on http://localhost:3000
- ✅ Opens browser automatically
- ✅ Shows you everything in new windows

**To Stop Everything:**
```powershell
.\STOP_ALL.ps1
```

---

## Docker (Alternative - For Any Platform)

### **Prerequisites:**
- Docker Desktop installed
- `.env` file configured with MongoDB Atlas URI

### **One Command:**
```bash
docker-compose up --build
```

### **What it does:**
- ✅ Builds backend container
- ✅ Builds frontend container
- ✅ Connects to MongoDB Atlas
- ✅ Starts all services
- ✅ Available at http://localhost:3000

### **To Stop:**
```bash
docker-compose down
```

---

## Linux/Mac

### **Using Shell Script:**
```bash
chmod +x start.sh
./start.sh
```

### **Or Docker:**
```bash
docker-compose up --build
```

---

## 🎯 Which Method Should You Use?

| Platform | Best Method | Why |
|----------|-------------|-----|
| **Windows** | `START_ALL.ps1` | Native, fast, easy debugging |
| **Linux** | `start.sh` or Docker | Your choice |
| **Mac** | `start.sh` or Docker | Your choice |
| **Any Platform** | Docker | Consistent, isolated environment |

---

## ✅ Your Current Setup (Windows)

**You already have everything running!** 🎉

- ✅ Backend: Running on port 8000
- ✅ Frontend: Running on port 3000
- ✅ MongoDB: Connected to Atlas

**To restart in the future:**
```powershell
.\START_ALL.ps1
```

---

## 🔧 Troubleshooting

### "Cannot run script" error (PowerShell)
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Docker not working
- Make sure Docker Desktop is running
- Check `.env` file exists and has MongoDB URI
- Try: `docker-compose down && docker-compose up --build`

### Port already in use
```powershell
.\STOP_ALL.ps1
```
Then restart.

---

## 📊 Expected Result

After running the one-command start, you should see:

```
🚀 Starting Yubi Wealth Platform...
📦 Checking Python dependencies...
✅ Python dependencies ready.
📦 Checking frontend dependencies...
✅ Frontend dependencies ready.
🔧 Starting Backend (FastAPI)...
🎨 Starting Frontend (React)...
✅ Yubi Wealth Platform is starting!

📊 Services:
   Backend:  http://localhost:8000
   Frontend: http://localhost:3000
   API Docs: http://localhost:8000/docs

🌐 Opening browser...
✨ All services started successfully!
```

Browser opens automatically to: **http://localhost:3000**

---

## 🎉 Summary

### **Simplest Way (Windows):**
1. Double-click `START_ALL.ps1`
2. Wait 10 seconds
3. Login and use the app! ✅

### **Docker Way (Any Platform):**
1. Set up `.env` file
2. Run `docker-compose up --build`
3. Open http://localhost:3000 ✅

**Both methods work perfectly!** Choose what's easiest for you! 🚀
