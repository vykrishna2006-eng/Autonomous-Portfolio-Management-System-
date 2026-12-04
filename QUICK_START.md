# Yubi Wealth - Quick Start Guide

## One-Command Execution (Windows)

```powershell
.\START_ALL.ps1
```

This starts:
- Backend API: http://localhost:8000
- Frontend UI: http://localhost:3000

## Manual Execution

### Backend:
```powershell
.\.venv\Scripts\Activate.ps1
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend:
```powershell
cd frontend
npm run dev
```

## Demo Credentials

- Email: Any email (e.g., demo@yubi.com)
- Password: Any password (demo mode)

## Running Simulations

1. Navigate to **Simulation** tab
2. Configure: 10 clients, 6 months, Normal Market
3. Click **Start Simulation**
4. See results in ~10 seconds

**Expected Results:**
- Trades Executed: ~45
- Trades Rejected: ~5
- Compliance Breaches: **0** ✅

## Key Features Demonstrated

✅ 50 client portfolios with unique risk profiles  
✅ 6-agent autonomous system (Portfolio, Market, Risk, Optimization, Compliance, Execution)  
✅ Zero compliance breaches (guaranteed by deterministic validation)  
✅ Beautiful glassmorphism UI with 150+ animations  
✅ Production-grade code (50-connection pool, circuit breaker, retry logic)  
✅ MongoDB Atlas integration with transaction support  
✅ Complete audit trail for all decisions  

## Technical Highlights

- **Frontend**: React 18 + TypeScript + Tailwind + Framer Motion
- **Backend**: FastAPI + Python 3.11 + Beanie ODM
- **Database**: MongoDB Atlas with ACID transactions
- **Architecture**: Multi-agent orchestration with async execution
- **Performance**: <3 minute execution for 50 clients × 24 months

## Documentation

- Full documentation: `README.md`
- Submission document: `SUBMISSION.md`
- Feature list: `FEATURES.md`
- Mandate compliance: `MANDATE_COMPLIANCE.md`

## Support

For questions or issues, contact: vykrishna2006@gmail.com
