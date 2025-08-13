# 🚀 Quick Start Guide

Get your AI Module Recommender service running in minutes!

## Prerequisites

- **Python 3.9+** - [Download here](https://python.org)
- **pip** (usually comes with Python)
- **Docker** (optional, for containerized deployment)

## Option 1: Local Python Setup (Recommended for development)

### 1. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 2. Start the Service
```bash
python main.py
```

### 3. Test the API
```bash
python demo.py
```

The service will be available at: **http://localhost:8001**

## Option 2: Docker Setup (Recommended for production)

### 1. Build and Run
```bash
docker build -t ai-recommender .
docker run -p 8001:8001 ai-recommender
```

### 2. Or use Docker Compose
```bash
docker-compose up --build
```

## Option 3: Windows Setup

### 1. Run Setup Script
Double-click `setup.bat` or run in PowerShell:
```powershell
.\setup.ps1
```

### 2. Start Service
```bash
python main.py
```

## 🧪 Testing

### Run Tests
```bash
pip install pytest
pytest test_recommender.py -v
```

### Manual Testing
1. Start the service: `python main.py`
2. Open browser: http://localhost:8001/docs
3. Try the `/reco` endpoint with:
   ```json
   {
     "user_id": "u1",
     "top": 3
   }
   ```

## 📊 Sample Data

The service comes with:
- **10 AI modules** covering ML, DL, NLP, CV, etc.
- **5 user profiles** with different skill levels
- **Realistic skill mappings** for testing

## 🔗 API Endpoints

- `POST /reco` - Get recommendations
- `GET /health` - Service health
- `GET /modules` - List all modules
- `GET /users` - List all users
- `GET /docs` - Interactive API documentation

## 🎯 Example Usage

### Get Recommendations
```bash
curl -X POST "http://localhost:8001/reco" \
  -H "Content-Type: application/json" \
  -d '{"user_id": "u1", "top": 5}'
```

### Frontend Integration
```javascript
const response = await fetch('http://localhost:8001/reco', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ user_id: 'u1', top: 5 })
});
const recommendations = await response.json();
```

## 🚨 Troubleshooting

### Common Issues

1. **Port 8001 already in use**
   - Kill the process: `netstat -ano | findstr :8001`
   - Or change port in `main.py`

2. **Python not found**
   - Install Python from [python.org](https://python.org)
   - Check "Add to PATH" during installation

3. **Dependencies fail to install**
   - Update pip: `python -m pip install --upgrade pip`
   - Try: `pip install --user -r requirements.txt`

4. **Service won't start**
   - Check data files exist in `data/` folder
   - Verify Python version: `python --version`

### Getting Help

- Check the logs in the terminal
- Verify data files are valid JSON
- Test individual endpoints at `/docs`
- Run `python demo.py` to test everything

## 🎉 Success!

Once running, you'll see:
- Service startup messages
- TF-IDF matrix creation
- Data loading confirmation
- "Uvicorn running on http://0.0.0.0:8001"

Your AI Module Recommender is ready to provide personalized learning recommendations! 🚀
