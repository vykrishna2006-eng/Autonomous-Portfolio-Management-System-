# Yubi Wealth - Quick Start Guide

## ⚡ One-Command Execution

### For Windows (PowerShell):
```powershell
.\start.ps1
```

### For Linux/Mac (Bash):
```bash
chmod +x start.sh
./start.sh
```

### Using Docker Compose Directly:
```bash
docker-compose up --build
```

## 📋 Prerequisites

1. **Docker & Docker Compose** - Required for containerized deployment
2. **MongoDB Atlas** (optional) - Configure in `.env` or use local MongoDB in Docker

## 🚀 First Run Steps

### 1. Configure Environment

```bash
cp .env.example .env
# Edit .env with your MongoDB connection string if using Atlas
```

### 2. Start the Platform

**Option A: Using startup scripts**
```bash
# Windows
.\start.ps1

# Linux/Mac
./start.sh
```

**Option B: Manual Docker Compose**
```bash
docker-compose up --build
```

The system will:
- ✅ Build Docker containers
- ✅ Start MongoDB (if using local)
- ✅ Initialize FastAPI backend on port 8000
- ✅ Start React frontend on port 3000

### 3. Run the 24-Month Simulation

**Option A: Using Python script (Recommended)**
```bash
# Install dependencies first
pip install -r requirements.txt

# Run simulation
python run_simulation.py
```

**Option B: Via API**

Access the API documentation at `http://localhost:8000/docs` and use the POST `/api/v1/simulation/run` endpoint.

**Option C: Via Frontend**

Navigate to `http://localhost:3000/simulation` and click "Start Simulation"

## 📊 Expected Execution Time

The complete simulation should complete in **under 3 minutes**:

- 50 client accounts
- 24 monthly iterations
- Multi-agent processing per client
- Database persistence

## 🔍 Verification

### Check System Health

```bash
curl http://localhost:8000/health
```

### View Dashboard

Open: `http://localhost:3000`

### API Documentation

Open: `http://localhost:8000/docs`

## 📁 Key Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /health` | System health check |
| `GET /api/v1/dashboard` | Executive dashboard metrics |
| `GET /api/v1/clients` | List all clients |
| `POST /api/v1/simulation/run` | Start new simulation |
| `GET /api/v1/simulation/{run_id}` | Get simulation results |

## 🧪 Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run specific test file
pytest tests/test_compliance.py -v
```

## 📝 Logs

Application logs are stored in:
- `logs/yubi_wealth.log` - Application logs
- Docker logs: `docker-compose logs -f`

## 🛑 Stopping the Platform

```bash
docker-compose down
```

To remove all data:
```bash
docker-compose down -v
```

## 🐛 Troubleshooting

### Port Already in Use

If ports 3000 or 8000 are in use:

```bash
# Check what's using the port
netstat -ano | findstr :8000  # Windows
lsof -i :8000                 # Linux/Mac

# Stop the process or change ports in docker-compose.yml
```

### MongoDB Connection Issues

1. Check `.env` has valid `MONGODB_URI`
2. Ensure MongoDB container is running: `docker ps`
3. Check logs: `docker-compose logs mongodb`

### Frontend Not Loading

1. Ensure backend is running: `curl http://localhost:8000/health`
2. Check frontend logs: `docker-compose logs frontend`
3. Clear browser cache and try again

## 📞 Support

For issues related to:
- **Assignment**: Refer to problem statement PDF
- **Platform**: Check logs and API documentation
- **Database**: Verify MongoDB connection string

## 🎯 Success Criteria

Your simulation is successful when:

✅ Zero compliance breaches reported  
✅ All 50 client portfolios processed  
✅ 24 monthly iterations completed  
✅ Execution time < 3 minutes  
✅ Trade audit trail is complete  
✅ Dashboard shows aggregate metrics  

## 📈 Next Steps

1. ✅ Run the simulation: `python run_simulation.py`
2. ✅ View results in dashboard: `http://localhost:3000`
3. ✅ Check compliance: Zero breaches required
4. ✅ Review agent decisions in database
5. ✅ Generate performance reports via API

---

**Built for Yubi Engineering Campus Challenge 2024**
