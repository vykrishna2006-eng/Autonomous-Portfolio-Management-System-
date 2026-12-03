# Yubi Wealth - Quick Start Guide

## 🚀 Get Started in 3 Minutes

### ⚡ **EASIEST WAY (Windows - Recommended):**

Just double-click this file:
```
START_ALL.ps1
```

Or run in PowerShell:
```powershell
.\START_ALL.ps1
```

This will:
- ✅ Check and install dependencies
- ✅ Start backend on http://localhost:8000
- ✅ Start frontend on http://localhost:3000
- ✅ Open browser automatically

**To Stop:**
```powershell
.\STOP_ALL.ps1
```

---

### Option 1: Docker (For Linux/Mac or if you have Docker Desktop)

**⚠️ Note**: Since you're using **MongoDB Atlas** (cloud), Docker will work but requires .env setup first.

```bash
# 1. Set up environment (REQUIRED!)
cp .env.example .env
# Edit .env with your MongoDB Atlas URI

# 2. Start everything
docker-compose up --build
```

**Access**: http://localhost:3000

**⚠️ Windows Users**: Docker may have issues. Use the PowerShell scripts above instead!

---

### Option 2: Local Development (Current Setup)

Your system is **already running**! 🎉

#### Services Running:
- ✅ **Backend**: http://localhost:8000
- ✅ **Frontend**: http://localhost:3000
- ✅ **MongoDB**: Connected to Atlas

#### To stop services:
```powershell
# Stop frontend (in its terminal)
Ctrl + C

# Stop backend (in its terminal)
Ctrl + C
```

#### To restart services:

**Backend:**
```powershell
cd "C:\Users\steph\OneDrive\Desktop\portfolio management"
.\venv\Scripts\Activate.ps1
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend:**
```powershell
cd "C:\Users\steph\OneDrive\Desktop\portfolio management\frontend"
npm run dev
```

---

## 🎨 Using the Application

### 1. First Login

1. Open **http://localhost:3000**
2. You'll see a beautiful animated login page
3. Enter **any email and password** (demo mode)
4. Click "Sign In"

### 2. Explore the Dashboard

- View **Total AUM** across 50 clients
- Check **Daily Returns** and performance
- Monitor **Active Trades** 
- See **Compliance Status** (always clean!)
- Interact with **24-month performance chart**
- View **Asset Allocation pie chart**
- Check **Multi-Agent System Status**

### 3. Manage Clients

Navigate to **Clients** page:
- Search by name or ID
- Filter by risk profile
- View 50 client accounts
- See individual portfolio values

### 4. Run a Simulation

Go to **Simulation** page:
1. Configure parameters:
   - Number of clients (default: 50)
   - Simulation months (default: 24)
   - Market scenario (📊 Normal, 📈 Bullish, 📉 Bearish, ⚡ Volatility, 🌪️ Crisis)
2. Click **Start Simulation**
3. Watch the beautiful animation
4. View detailed results

### 5. Update Your Profile

Click your avatar → **Profile**:
- Edit your name
- Change your role
- View your email
- Beautiful glassmorphism design

---

## 🛠️ Common Tasks

### Run the 24-Month Simulation (Backend)

```powershell
cd "C:\Users\steph\OneDrive\Desktop\portfolio management"
.\venv\Scripts\Activate.ps1
python run_simulation.py
```

This will:
- Create 50 client accounts
- Generate 24 months of market data
- Execute portfolio rebalancing
- Show compliance results
- Complete in <3 minutes

### Check Backend API

Open **http://localhost:8000/docs** for interactive API documentation.

### View Logs

**Backend logs:**
Check the terminal where uvicorn is running

**Frontend logs:**
Check the terminal where npm is running

---

## 📊 Sample Data

The system automatically creates:
- **50 Client Accounts** with unique profiles
- **Risk Profiles**: Conservative, Moderate, Aggressive
- **Assets**: Stocks, Bonds, Cash
- **24 Months** of price history
- **Investment Policies** for each client
- **Initial Portfolios** with holdings

---

## 🎯 Key Features to Try

### Beautiful Animations
- Watch particles float on login page
- Hover over dashboard cards
- See charts animate in
- Try the mobile menu

### Search & Filter
- Search clients by name
- Filter by risk profile
- Instant results

### Interactive Charts
- Hover over performance chart
- View benchmark comparison
- Check asset allocation

### Profile Management
- Edit your profile
- Save changes
- See success animation

---

## 🐛 Troubleshooting

### Frontend won't start
```powershell
cd frontend
npm install
npm run dev
```

### Backend errors
```powershell
# Check if venv is activated
.\venv\Scripts\Activate.ps1

# Reinstall dependencies
pip install -r requirements.txt
```

### MongoDB connection issues
1. Check `.env` file has correct `MONGODB_URI`
2. Ensure MongoDB Atlas allows connections
3. Check network connectivity

### Port already in use
```powershell
# Find process using port 8000
netstat -ano | findstr :8000

# Kill process (replace PID)
taskkill /PID <PID> /F
```

---

## 🌟 Pro Tips

1. **Use Chrome/Edge** for best experience
2. **Full screen** to see all animations
3. **Try different market scenarios** in simulation
4. **Hover over elements** to see animations
5. **Check mobile view** - fully responsive!

---

## 📱 URLs Quick Reference

| Service | URL | Purpose |
|---------|-----|---------|
| Frontend | http://localhost:3000 | Main application |
| Backend API | http://localhost:8000 | REST API |
| API Docs | http://localhost:8000/docs | Interactive documentation |
| ReDoc | http://localhost:8000/redoc | Alternative API docs |

---

## 🎓 Learning Resources

- **README.md** - Full documentation
- **SUBMISSION.md** - Technical details
- **FEATURES.md** - Complete feature list
- **API Docs** - http://localhost:8000/docs

---

## 🆘 Need Help?

1. Check the terminal logs for errors
2. Ensure both frontend and backend are running
3. Verify MongoDB connection in .env
4. Try restarting services
5. Check browser console for errors (F12)

---

## 🎉 You're All Set!

Your Yubi Wealth platform is ready to use. Enjoy exploring the beautiful interface and powerful portfolio management features!

**Login at**: http://localhost:3000

**Happy Portfolio Managing!** 📈✨
