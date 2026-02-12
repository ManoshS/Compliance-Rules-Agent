import os
from typing import List, Tuple, Optional
import pickle
from config import settings


class DocumentProcessor:
    def __init__(self):
        self._embedding_model = None  # Lazy load
        self.index = None
        self.documents = []
        self.metadata = []
        
        # Create directories if they don't exist
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        os.makedirs(settings.VECTOR_DB_DIR, exist_ok=True)
        
        # Load existing index
        self.load_index()
    
    @property
    def embedding_model(self):
        """Lazy load the embedding model only when needed"""
        if self._embedding_model is None:
            print("Loading embedding model... This may take a moment...")
            from sentence_transformers import SentenceTransformer
            self._embedding_model = SentenceTransformer(settings.EMBEDDING_MODEL)
            print("✓ Embedding model loaded")
        return self._embedding_model
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF file"""
        try:
            from PyPDF2 import PdfReader
            reader = PdfReader(pdf_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {str(e)}")
    
    def chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """Split text into chunks with overlap"""
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), chunk_size - overlap):
            chunk = " ".join(words[i:i + chunk_size])
            if chunk:
                chunks.append(chunk)
        
        return chunks
    
    def process_document(self, pdf_path: str, filename: str, uploaded_by: str) -> int:
        """Process a PDF document and add to vector database"""
        # Extract text
        text = self.extract_text_from_pdf(pdf_path)
        
        # Chunk text
        chunks = self.chunk_text(text)
        
        if not chunks:
            raise Exception("No text could be extracted from the PDF")
        
        # Generate embeddings
        import numpy as np
        embeddings = self.embedding_model.encode(chunks, show_progress_bar=False)
        
        # Add to index
        if self.index is None:
            import faiss
            dimension = embeddings.shape[1]
            self.index = faiss.IndexFlatL2(dimension)
        else:
            import faiss
        
        self.index.add(np.array(embeddings).astype('float32'))
        
        # Store metadata
        for i, chunk in enumerate(chunks):
            self.documents.append(chunk)
            self.metadata.append({
                "filename": filename,
                "chunk_id": i,
                "uploaded_by": uploaded_by
            })
        
        # Save index
        self.save_index()
        
        return len(chunks)
    
    def search(self, query: str, top_k: int = 5) -> List[Tuple[str, dict, float]]:
        """Search for relevant documents using semantic similarity"""
        if self.index is None or self.index.ntotal == 0:
            return []
        
        # Generate query embedding
        import numpy as np
        query_embedding = self.embedding_model.encode([query])
        
        # Search
        distances, indices = self.index.search(
            np.array(query_embedding).astype('float32'), 
            min(top_k, self.index.ntotal)
        )
        
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx < len(self.documents):
                results.append((
                    self.documents[idx],
                    self.metadata[idx],
                    float(dist)
                ))
        
        return results
    
    def save_index(self):
        """Save FAISS index and metadata"""
        if self.index is not None:
            import faiss
            faiss.write_index(self.index, os.path.join(settings.VECTOR_DB_DIR, "faiss.index"))
        
        with open(os.path.join(settings.VECTOR_DB_DIR, "metadata.pkl"), "wb") as f:
            pickle.dump({
                "documents": self.documents,
                "metadata": self.metadata
            }, f)
    
    def load_index(self):
        """Load FAISS index and metadata"""
        index_path = os.path.join(settings.VECTOR_DB_DIR, "faiss.index")
        metadata_path = os.path.join(settings.VECTOR_DB_DIR, "metadata.pkl")
        
        if os.path.exists(index_path) and os.path.exists(metadata_path):
            import faiss
            self.index = faiss.read_index(index_path)
            
            with open(metadata_path, "rb") as f:
                data = pickle.load(f)
                self.documents = data["documents"]
                self.metadata = data["metadata"]
    
    def get_all_documents(self) -> List[dict]:
        """Get list of all unique documents"""
        unique_docs = {}
        for meta in self.metadata:
            filename = meta["filename"]
            if filename not in unique_docs:
                unique_docs[filename] = meta
        return list(unique_docs.values())
    
    def delete_document(self, filename: str) -> bool:
        """Delete a document from the vector database"""
        # Find indices to remove
        indices_to_keep = [i for i, meta in enumerate(self.metadata) if meta["filename"] != filename]
        
        if len(indices_to_keep) == len(self.metadata):
            return False  # Document not found
        
        # Rebuild index with remaining documents
        if indices_to_keep:
            self.documents = [self.documents[i] for i in indices_to_keep]
            self.metadata = [self.metadata[i] for i in indices_to_keep]
            
            # Regenerate embeddings and index
            if self.documents:
                import numpy as np
                import faiss
                embeddings = self.embedding_model.encode(self.documents, show_progress_bar=False)
                dimension = embeddings.shape[1]
                self.index = faiss.IndexFlatL2(dimension)
                self.index.add(np.array(embeddings).astype('float32'))
            else:
                self.index = None
        else:
            # No documents left
            self.documents = []
            self.metadata = []
            self.index = None
        
        self.save_index()
        return True


# Global instance
doc_processor = DocumentProcessor()
