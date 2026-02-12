import google.generativeai as genai
from typing import List, Tuple
from config import settings


class ComplianceAgent:
    def __init__(self):
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.model = genai.GenerativeModel('gemini-3-flash-preview')
    
    def generate_answer(
        self, 
        question: str, 
        context_chunks: List[Tuple[str, dict, float]]
    ) -> Tuple[str, List[str], float]:
        """
        Generate an answer using Gemini based on the question and retrieved context
        
        Returns:
            Tuple of (answer, sources, confidence)
        """
        if not context_chunks:
            return (
                "I don't have enough information in the company's compliance documents to answer this question. "
                "Please contact your administrator if you believe relevant documents should be available.",
                [],
                0.0
            )
        
        # Prepare context from retrieved chunks
        context = "\n\n".join([
            f"[Document: {meta['filename']}, Section {meta['chunk_id']}]\n{text}"
            for text, meta, _ in context_chunks
        ])
        
        # Get unique source filenames
        sources = list(set([meta['filename'] for _, meta, _ in context_chunks]))
        
        # Calculate confidence based on semantic similarity scores
        avg_distance = sum([dist for _, _, dist in context_chunks]) / len(context_chunks)
        # Convert distance to confidence (lower distance = higher confidence)
        confidence = max(0.0, min(1.0, 1.0 - (avg_distance / 10.0)))
        
        # Create prompt for Gemini
        prompt = f"""You are a helpful compliance assistant for a company. Your role is to answer questions about company policies, rules, and compliance requirements based on the provided documents.

Context from company documents:
{context}

User Question: {question}

Instructions:
1. Answer the question based ONLY on the information provided in the context above
2. Be specific and cite relevant policies or rules when applicable
3. If the context doesn't contain enough information to fully answer the question, acknowledge this
4. Be clear, professional, and concise
5. If there are specific requirements or steps, list them clearly
6. Include relevant document references in your answer

Answer:"""
        
        try:
            response = self.model.generate_content(prompt)
            answer = response.text
            
            return answer, sources, confidence
        
        except Exception as e:
            return (
                f"I encountered an error while processing your question: {str(e)}. "
                "Please try again or contact your administrator.",
                sources,
                0.0
            )
    
    def answer_question(self, question: str, context_chunks: List[Tuple[str, dict, float]]) -> dict:
        """
        Main method to answer a compliance question
        
        Returns:
            Dictionary with answer, sources, and confidence
        """
        answer, sources, confidence = self.generate_answer(question, context_chunks)
        
        return {
            "answer": answer,
            "sources": sources,
            "confidence": round(confidence, 2)
        }


# Global instance
compliance_agent = ComplianceAgent()
