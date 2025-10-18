# LingoFusion - Language Translation Tool

A modern, fast, and user-friendly language translation web application that supports 20+ languages with real-time translation, history tracking, and text-to-speech capabilities.

![LingoFusion](https://img.shields.io/badge/Status-Active-success)
![Python](https://img.shields.io/badge/Python-3.11-blue)
![React](https://img.shields.io/badge/React-19.0-61dafb)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110-009688)

## Features

- **20+ Language Support**: Translate between English, Spanish, French, German, Hindi, Chinese, Japanese, Korean, Arabic, and more
- **Auto Language Detection**: Automatically detect source language
- **Real-time Translation**: Fast translation using Google Translate API (via deep-translator)
- **Translation History**: View and reload previous translations
- **Copy to Clipboard**: One-click copy of translated text
- **Text-to-Speech**: Listen to translations in the target language
- **Language Swap**: Quickly swap source and target languages
- **Character Counter**: Track input text length
- **Modern UI**: Clean, responsive design with smooth animations

## Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **MongoDB** - Database for translation history
- **Deep Translator** - Translation library using Google Translate
- **Motor** - Async MongoDB driver

### Frontend
- **React 19** - UI library
- **Tailwind CSS** - Utility-first CSS framework
- **Shadcn UI** - Component library
- **Axios** - HTTP client
- **Lucide React** - Icon library
- **Sonner** - Toast notifications

## Prerequisites

Before running this project on Windows, ensure you have the following installed:

1. **Python 3.11 or higher**
   - Download from [python.org](https://www.python.org/downloads/)
   - During installation, check "Add Python to PATH"

2. **Node.js 18 or higher**
   - Download from [nodejs.org](https://nodejs.org/)
   - This includes npm (Node Package Manager)

3. **MongoDB**
   - Download MongoDB Community Server from [mongodb.com](https://www.mongodb.com/try/download/community)
   - OR use MongoDB Atlas (cloud) - [mongodb.com/cloud/atlas](https://www.mongodb.com/cloud/atlas)

4. **Yarn Package Manager**
   - Install globally: `npm install -g yarn`

5. **Git** (optional, for cloning)
   - Download from [git-scm.com](https://git-scm.com/download/win)

## Installation & Setup

### Step 1: Clone or Download the Project

```bash
# Using Git
git clone <repository-url>
cd <project-folder>

# OR download and extract the ZIP file
```

### Step 2: Set Up MongoDB

#### Option A: Local MongoDB
1. Install MongoDB Community Server
2. Start MongoDB service:
   ```bash
   # MongoDB usually runs automatically as a Windows service
   # Check by opening Services (services.msc) and look for "MongoDB"
   ```
3. MongoDB will be available at `mongodb://localhost:27017`

#### Option B: MongoDB Atlas (Cloud)
1. Create a free account at [mongodb.com/cloud/atlas](https://www.mongodb.com/cloud/atlas)
2. Create a cluster
3. Get your connection string (looks like: `mongodb+srv://username:password@cluster.mongodb.net/`)

### Step 3: Configure Backend

1. Navigate to backend folder:
   ```bash
   cd backend
   ```

2. Create a Python virtual environment:
   ```bash
   python -m venv venv
   ```

3. Activate the virtual environment:
   ```bash
   # Windows Command Prompt
   venv\Scripts\activate.bat

   # Windows PowerShell
   venv\Scripts\Activate.ps1

   # Git Bash
   source venv/Scripts/activate
   ```

4. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

5. Configure environment variables:
   - Open `backend/.env` file
   - Update the following variables:
   ```env
   MONGO_URL="mongodb://localhost:27017"
   DB_NAME="lingofusion_db"
   CORS_ORIGINS="http://localhost:3000"
   ```
   
   **Note**: If using MongoDB Atlas, replace `MONGO_URL` with your Atlas connection string.

### Step 4: Configure Frontend

1. Open a new terminal and navigate to frontend folder:
   ```bash
   cd frontend
   ```

2. Install Node.js dependencies:
   ```bash
   yarn install
   ```

3. Configure environment variables:
   - Open `frontend/.env` file
   - Update the backend URL:
   ```env
   REACT_APP_BACKEND_URL=http://localhost:8001
   WDS_SOCKET_PORT=3000
   ```

## Running the Application

You need to run both backend and frontend servers simultaneously.

### Terminal 1: Start Backend Server

```bash
cd backend
venv\Scripts\activate    # Activate virtual environment
uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

The backend API will be available at: `http://localhost:8001`

### Terminal 2: Start Frontend Server

```bash
cd frontend
yarn start
```

The frontend will automatically open in your browser at: `http://localhost:3000`

## Project Structure

```
lingofusion/
│
├── backend/
│   ├── server.py              # FastAPI application
│   ├── requirements.txt       # Python dependencies
│   └── .env                   # Environment variables (backend)
│
├── frontend/
│   ├── public/                # Static files
│   ├── src/
│   │   ├── components/
│   │   │   ├── ui/           # Shadcn UI components
│   │   │   └── TranslationTool.jsx
│   │   ├── App.js            # Main React component
│   │   ├── App.css           # Styles
│   │   └── index.js          # Entry point
│   ├── package.json          # Node dependencies
│   └── .env                  # Environment variables (frontend)
│
└── README.md                 # This file
```

## API Endpoints

### Base URL: `http://localhost:8001/api`

#### 1. Get Supported Languages
```
GET /api/languages
```
Returns list of all supported languages.

#### 2. Translate Text
```
POST /api/translate
Content-Type: application/json

{
  "text": "Hello, how are you?",
  "source_lang": "en",
  "target_lang": "es"
}
```

#### 3. Get Translation History
```
GET /api/history?limit=10
```
Returns recent translation history.

## Usage Guide

1. **Enter Text**: Type or paste text in the input area
2. **Select Languages**: Choose source language (or Auto Detect) and target language
3. **Translate**: Click the "Translate" button
4. **View Result**: See the translation displayed below
5. **Copy**: Click the "Copy" button to copy translated text
6. **Listen**: Click the "Speak" button to hear the translation
7. **Swap**: Click the swap icon to exchange source and target languages
8. **History**: Click "History" button to view and reload previous translations

## Supported Languages

- English, Spanish, French, German, Italian, Portuguese
- Hindi, Chinese (Simplified), Japanese, Korean
- Arabic, Russian, Turkish, Polish
- Dutch, Swedish, Danish, Norwegian, Finnish

## Troubleshooting

### Backend Issues

**Problem**: `ModuleNotFoundError` when starting backend
```bash
# Solution: Ensure virtual environment is activated and dependencies installed
venv\Scripts\activate
pip install -r requirements.txt
```

**Problem**: MongoDB connection error
```bash
# Solution: Check if MongoDB service is running
# Open Services (services.msc) and start MongoDB service
# OR verify your MONGO_URL in backend/.env is correct
```

**Problem**: Port 8001 already in use
```bash
# Solution: Change the port in the uvicorn command
uvicorn server:app --host 0.0.0.0 --port 8002 --reload
# Also update REACT_APP_BACKEND_URL in frontend/.env to http://localhost:8002
```

### Frontend Issues

**Problem**: `yarn: command not found`
```bash
# Solution: Install yarn globally
npm install -g yarn
```

**Problem**: Port 3000 already in use
```bash
# Solution: The app will prompt to use a different port (like 3001)
# Or set PORT environment variable before starting:
set PORT=3001
yarn start
```

**Problem**: Frontend can't connect to backend
```bash
# Solution: Verify REACT_APP_BACKEND_URL in frontend/.env matches backend URL
# Ensure backend server is running
# Check CORS_ORIGINS in backend/.env includes frontend URL
```

**Problem**: Module not found errors
```bash
# Solution: Delete node_modules and reinstall
rmdir /s node_modules
yarn install
```

## Development Tips

### Hot Reload
- Backend: Uses `--reload` flag, automatically restarts on code changes
- Frontend: React development server has hot reload built-in

### Viewing Logs
- Backend logs appear in the terminal where uvicorn is running
- Frontend logs appear in browser console (F12)

### Database Access
```bash
# Connect to MongoDB using mongosh
mongosh mongodb://localhost:27017
use lingofusion_db
db.translations.find().pretty()
```

## Environment Variables Reference

### Backend (.env)
```env
MONGO_URL=mongodb://localhost:27017          # MongoDB connection string
DB_NAME=lingofusion_db                       # Database name
CORS_ORIGINS=http://localhost:3000           # Allowed origins for CORS
```

### Frontend (.env)
```env
REACT_APP_BACKEND_URL=http://localhost:8001  # Backend API URL
WDS_SOCKET_PORT=3000                         # WebSocket port for dev server
```

## Building for Production

### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn server:app --host 0.0.0.0 --port 8001
```

### Frontend
```bash
cd frontend
yarn build
# Serve the build folder using a static server
```

## Contributing

Feel free to submit issues and enhancement requests!

## License

This project is for educational and demonstration purposes.

## Contact & Support

For questions or issues:
- Create an issue in the repository
- Check the troubleshooting section above

---

**Made with ❤️ using FastAPI, React, and MongoDB**
