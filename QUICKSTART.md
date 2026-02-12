# Quick Start Guide

## 🚀 Getting Started

### Step 1: Setup Environment Variables

Edit the `.env` file and add your Google Gemini API key:

```bash
nano .env
```

Required fields:
```env
GEMINI_API_KEY=your_actual_gemini_api_key
SECRET_KEY=use_openssl_rand_hex_32_to_generate_this
```

To generate a secure secret key:
```bash
openssl rand -hex 32
```

### Step 2: Install Dependencies

Run the setup script:
```bash
./setup.sh
```

Or manually:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Step 3: Start the Application

Easy way:
```bash
./start.sh
```

Or manually:
```bash
source venv/bin/activate
python main.py
```

### Step 4: Access the Application

Open your browser and go to:
```
http://localhost:8000
```

Default credentials:
- Username: `admin`
- Password: `admin123`

---

## 📋 Quick Commands

### Start Server
```bash
./start.sh
```

### Stop Server
Press `Ctrl + C` in the terminal

### Reset Database
```bash
rm users.json
rm -rf vector_db/
rm -rf uploads/
```

### View Logs
```bash
# Logs will appear in the terminal where you started the server
```

---

## 🔧 Common Tasks

### Upload a Document (Admin)
1. Login as admin
2. Go to "Manage Documents" tab
3. Click or drag PDF file
4. Wait for processing to complete

### Ask a Question (All Users)
1. Login with your credentials
2. Stay on "Ask Questions" tab
3. Type your question
4. Press Enter or click Send

### Create a New User (Admin)
1. Login as admin
2. Go to "Manage Users" tab
3. Fill in user details
4. Select role (admin/user)
5. Click "Create User"

---

## 🐛 Troubleshooting

### Error: "GEMINI_API_KEY not found"
- Make sure `.env` file exists
- Verify you've added your actual API key
- Restart the server after editing `.env`

### Error: "Port already in use"
Kill existing process:
```bash
lsof -ti:8000 | xargs kill -9
```

Or change port in `main.py`:
```python
uvicorn.run(app, host="0.0.0.0", port=8001)  # Use 8001 instead
```

### Error: "No module named 'X'"
Reinstall dependencies:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Error: "Could not extract text from PDF"
- Ensure PDF has text layer (not scanned image)
- Try a different PDF file
- Check PDF file is not corrupted

---

## 📁 Project Structure

```
PolicyAgent/
├── main.py                 # FastAPI app entry point
├── config.py              # Settings & configuration
├── models.py              # Data models
├── auth.py                # Authentication logic
├── document_processor.py  # PDF & vector search
├── gemini_agent.py        # AI agent logic
├── requirements.txt       # Python packages
├── .env                   # Environment variables
├── setup.sh              # Setup script
├── start.sh              # Start script
├── static/
│   └── index.html        # Web UI
├── uploads/              # PDF storage (auto-created)
├── vector_db/            # Embeddings (auto-created)
└── users.json            # User data (auto-created)
```

---

## 🔑 API Endpoints

### Authentication
- `POST /token` - Login
- `POST /register` - Create user (admin only)
- `GET /users/me` - Get current user

### Documents
- `POST /documents/upload` - Upload PDF (admin only)
- `GET /documents/list` - List documents
- `DELETE /documents/{filename}` - Delete document (admin only)

### Questions
- `POST /ask` - Ask question

### Health
- `GET /health` - Health check

---

## 🛡️ Security Notes

- Change default admin password immediately
- Keep `.env` file secure (never commit to git)
- Use strong SECRET_KEY
- Regularly backup `users.json` and `uploads/`
- Review user access periodically

---

## 📊 System Requirements

- Python 3.8+
- 2GB RAM minimum
- 1GB disk space for documents
- Internet connection for Gemini API

---

## 🎯 Tips for Best Results

### For Document Upload
- Use text-based PDFs (not scanned images)
- Organize documents by topic
- Use descriptive filenames
- Keep documents under 50MB

### For Asking Questions
- Be specific and clear
- Ask one question at a time
- Reference specific topics or policies
- Review confidence scores

### For Performance
- Upload documents in smaller batches
- Periodically clean up old documents
- Monitor disk space usage
- Restart server if experiencing slowdowns

---

## 📞 Need Help?

1. Check this guide first
2. Review the main README.md
3. Check terminal logs for errors
4. Verify all prerequisites are met
5. Contact your system administrator

---

**Last Updated**: February 12, 2026
