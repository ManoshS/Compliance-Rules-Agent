# Compliance & Rules Agent

An AI-powered compliance assistant built with FastAPI and Google's Gemini AI. This system allows administrators to upload company policy documents (PDFs) and enables users to ask questions about compliance and rules, with the AI providing accurate answers based on the uploaded documents.

## Features

- 🔐 **Role-Based Authentication**: Admin and User roles with JWT tokens
- 📄 **PDF Document Processing**: Automatic extraction and chunking of PDF content
- 🔍 **Semantic Search**: Vector embeddings with FAISS for accurate document retrieval
- 🤖 **AI-Powered Answers**: Google Gemini LLM generates contextual responses
- 🎨 **Modern UI**: Clean, responsive web interface
- 💾 **Local Storage**: All data stored locally (documents, embeddings, user data)

## Architecture

```
┌─────────────┐
│   Frontend  │ (HTML/CSS/JavaScript)
└──────┬──────┘
       │
┌──────▼──────┐
│   FastAPI   │ (Backend API)
└──────┬──────┘
       │
   ┌───┴────┬─────────┬──────────┐
   │        │         │          │
┌──▼───┐ ┌─▼──┐ ┌────▼─────┐ ┌─▼────┐
│ Auth │ │PDF │ │  Vector  │ │Gemini│
│      │ │Proc│ │  Search  │ │ LLM  │
└──────┘ └────┘ └──────────┘ └──────┘
```

## Installation

### Prerequisites

- Python 3.8 or higher
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))

### Setup Steps

1. **Clone or navigate to the project directory**:
```bash
cd /Users/I578456/Desktop/MyProjects/PolicyAgent
```

2. **Create a virtual environment**:
```bash
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**:
```bash
cp .env.example .env
```

Then edit `.env` file and add your credentials:
```env
GEMINI_API_KEY=your_actual_gemini_api_key_here
SECRET_KEY=your_random_secret_key_here  # Generate with: openssl rand -hex 32
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

5. **Run the application**:
```bash
python main.py
```

Or using uvicorn directly:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

6. **Access the application**:
Open your browser and go to: `http://localhost:8000`

## Default Credentials

- **Username**: `admin`
- **Password**: `admin123`
- **Role**: Admin

⚠️ **Important**: Change the default admin password after first login!

## Usage Guide

### For Administrators

1. **Login** with admin credentials
2. **Upload Documents**:
   - Navigate to "Manage Documents" tab
   - Click or drag-and-drop PDF files
   - System will automatically process and index the documents
3. **Manage Users**:
   - Navigate to "Manage Users" tab
   - Create new users with appropriate roles
4. **Monitor Documents**:
   - View all uploaded documents
   - Delete documents if needed

### For Users

1. **Login** with user credentials
2. **Ask Questions**:
   - Type your question in the chat interface
   - AI will search relevant documents and provide answers
   - View confidence scores and source documents
3. **Review Answers**:
   - Each answer includes source document references
   - Confidence scores indicate answer reliability

## Project Structure

```
PolicyAgent/
├── main.py                 # FastAPI application entry point
├── config.py              # Configuration and settings
├── models.py              # Pydantic models for data validation
├── auth.py                # Authentication and authorization
├── document_processor.py  # PDF processing and vector search
├── gemini_agent.py        # Gemini AI integration
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables (create from .env.example)
├── .env.example          # Example environment configuration
├── .gitignore            # Git ignore rules
├── README.md             # This file
├── static/
│   └── index.html        # Frontend UI
├── uploads/              # Uploaded PDF files (auto-created)
├── vector_db/            # FAISS index and metadata (auto-created)
└── users.json            # User database (auto-created)
```

## API Endpoints

### Authentication
- `POST /token` - Login and get JWT token
- `POST /register` - Register new user (admin only)
- `GET /users/me` - Get current user info

### Documents
- `POST /documents/upload` - Upload PDF document (admin only)
- `GET /documents/list` - List all documents
- `DELETE /documents/{filename}` - Delete document (admin only)

### Questions
- `POST /ask` - Ask a question about compliance

### Health
- `GET /health` - System health check

## Technologies Used

- **Backend**: FastAPI, Python
- **Authentication**: JWT (python-jose), bcrypt
- **PDF Processing**: PyPDF2
- **Embeddings**: sentence-transformers (all-MiniLM-L6-v2)
- **Vector Search**: FAISS
- **LLM**: Google Gemini API
- **Frontend**: HTML, CSS, JavaScript (Vanilla)

## Security Features

- ✅ JWT-based authentication
- ✅ Password hashing with bcrypt
- ✅ Role-based access control (RBAC)
- ✅ Secure token storage
- ✅ Input validation with Pydantic
- ✅ File type validation (PDF only)

## Customization

### Change Embedding Model
Edit `config.py`:
```python
EMBEDDING_MODEL: str = "your-preferred-model"
```

### Adjust Chunk Size
Edit `document_processor.py`:
```python
def chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50):
```

### Change Token Expiration
Edit `.env`:
```env
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

## Troubleshooting

### Issue: "GEMINI_API_KEY not found"
**Solution**: Make sure you've created `.env` file from `.env.example` and added your API key.

### Issue: "No module named 'X'"
**Solution**: Activate virtual environment and reinstall dependencies:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Issue: "Could not extract text from PDF"
**Solution**: Ensure PDF is not scanned image. Use OCR-processed PDFs with text layer.

### Issue: "Port 8000 already in use"
**Solution**: Change port in main.py or kill existing process:
```bash
lsof -ti:8000 | xargs kill -9
```

## Performance Optimization

- Documents are chunked into smaller pieces for better retrieval
- FAISS index provides fast similarity search
- Embeddings are cached in local vector database
- JWT tokens reduce database lookups

## Future Enhancements

- [ ] Multi-document comparison
- [ ] Export conversation history
- [ ] Advanced analytics dashboard
- [ ] Support for more document formats (DOCX, TXT)
- [ ] Real-time collaboration features
- [ ] Audit logging
- [ ] API rate limiting
- [ ] Database migration to PostgreSQL
- [ ] Docker containerization

## Contributing

This is a standalone project. Feel free to modify and extend as needed for your organization.

## License

This project is provided as-is for internal company use.

## Support

For questions or issues, please contact your system administrator.

---

**Built with ❤️ using Google Gemini AI and FastAPI**
