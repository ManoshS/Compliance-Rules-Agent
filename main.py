from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from datetime import timedelta, datetime
import os
import shutil
from typing import List

from config import settings
from models import (
    User, UserCreate, Token, QuestionRequest, 
    QuestionResponse, DocumentInfo
)
from auth import (
    authenticate_user, create_access_token, get_current_user,
    get_current_admin_user, create_user
)
from document_processor import doc_processor
from gemini_agent import compliance_agent


app = FastAPI(
    title="Compliance & Rules Agent",
    description="AI-powered compliance assistant with role-based access",
    version="1.0.0"
)

# Create static directory for frontend
os.makedirs("static", exist_ok=True)


@app.get("/", response_class=HTMLResponse)
async def read_root():
    """Serve the main frontend page"""
    return FileResponse("static/index.html")


@app.post("/token", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """Login endpoint to get access token"""
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username, "role": user.role},
        expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}


@app.post("/register", response_model=User)
async def register(
    user_data: UserCreate,
    current_user: User = Depends(get_current_admin_user)
):
    """Register a new user (admin only)"""
    user = create_user(
        username=user_data.username,
        email=user_data.email,
        password=user_data.password,
        role=user_data.role
    )
    return user


@app.get("/users/me", response_model=User)
async def read_users_me(current_user: User = Depends(get_current_user)):
    """Get current user info"""
    return current_user


@app.post("/documents/upload")
async def upload_document(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_admin_user)
):
    """Upload a PDF document (admin only)"""
    # Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are allowed"
        )
    
    # Save file
    file_path = os.path.join(settings.UPLOAD_DIR, file.filename)
    
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Process document
        num_chunks = doc_processor.process_document(
            file_path,
            file.filename,
            current_user.username
        )
        
        return {
            "message": "Document uploaded and processed successfully",
            "filename": file.filename,
            "chunks_created": num_chunks
        }
    
    except Exception as e:
        # Clean up file if processing failed
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing document: {str(e)}"
        )


@app.get("/documents/list", response_model=List[DocumentInfo])
async def list_documents(current_user: User = Depends(get_current_user)):
    """List all uploaded documents"""
    docs = doc_processor.get_all_documents()
    
    result = []
    for doc in docs:
        file_path = os.path.join(settings.UPLOAD_DIR, doc['filename'])
        file_size = os.path.getsize(file_path) if os.path.exists(file_path) else 0
        
        result.append(DocumentInfo(
            filename=doc['filename'],
            upload_date=datetime.now(),  # You could store this in metadata
            uploaded_by=doc['uploaded_by'],
            file_size=file_size
        ))
    
    return result


@app.delete("/documents/{filename}")
async def delete_document(
    filename: str,
    current_user: User = Depends(get_current_admin_user)
):
    """Delete a document (admin only)"""
    # Delete from vector database
    success = doc_processor.delete_document(filename)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    # Delete physical file
    file_path = os.path.join(settings.UPLOAD_DIR, filename)
    if os.path.exists(file_path):
        os.remove(file_path)
    
    return {"message": "Document deleted successfully"}


@app.post("/ask", response_model=QuestionResponse)
async def ask_question(
    question_data: QuestionRequest,
    current_user: User = Depends(get_current_user)
):
    """Ask a question about compliance and rules"""
    # Search for relevant context
    context_chunks = doc_processor.search(question_data.question, top_k=5)
    
    # Generate answer using Gemini
    result = compliance_agent.answer_question(question_data.question, context_chunks)
    
    return QuestionResponse(
        answer=result["answer"],
        sources=result["sources"],
        confidence=result["confidence"]
    )


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "documents_indexed": len(doc_processor.documents),
        "unique_documents": len(doc_processor.get_all_documents())
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
