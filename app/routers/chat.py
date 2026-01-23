from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, ChatHistory, SearchHistory
from app.schemas import ChatRequest, ChatResponse
from app.services.auth_service import AuthService
from app.services.vector_service import VectorService
from app.services.agent_service import MultiAgentService
from app.services.youtube_service import YouTubeService
from app.services.model3d_service import Model3DService
from app.services.query_classifier_service import QueryClassifierService
from app.core.config import settings
import re
from datetime import datetime
from typing import Dict, Any
from pydantic import BaseModel

router = APIRouter()
auth_service = AuthService()
vector_service = VectorService()
agent_service = MultiAgentService()
youtube_service = YouTubeService()
model3d_service = Model3DService()
query_classifier = QueryClassifierService()
security = HTTPBearer()

class DeleteConversationRequest(BaseModel):
    query_text: str

def classify_query_and_extract_topic(query: str) -> Dict[str, Any]:
    """
    Use LLM-based zero-shot classification to determine if query is STEM-related
    and extract topic information.
    
    Returns:
        Dict containing classification results and topic information
    """
    return query_classifier.classify_query(query)



@router.post("/query", response_model=ChatResponse)
def chat_query(
    request: ChatRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Process a STEM query and return a response"""
    # Get current user
    user = auth_service.get_current_user(db, credentials.credentials)
    
    # Classify query using LLM-based zero-shot classification
    classification_result = classify_query_and_extract_topic(request.query)
    is_stem = classification_result["is_stem"]
    topic = classification_result["topic"] or "general"
    
    # Get conversation context from user's recent chat history
    conversation_context = get_conversation_context(db, user.id, request.query, topic)
    
    # Get context from vector database (video transcripts) - only for STEM topics
    vector_db_healthy = vector_service.check_database_health()
    vector_context = ""
    
    if is_stem:
        vector_context = vector_service.get_context_for_query(request.query, topic)
    
    # Combine conversation context and vector context
    if vector_context and vector_context.strip():
        combined_context = f"{conversation_context}\n\n{vector_context}".strip()
    else:
        combined_context = conversation_context
    
    # Debug: Log the classification and context being sent to the AI
    print(f"=== CLASSIFICATION & CONTEXT DEBUG ===")
    print(f"User Query: {request.query}")
    print(f"Classification Result: {classification_result}")
    print(f"Is STEM: {is_stem}")
    print(f"Topic: {topic}")
    print(f"Vector DB Healthy: {vector_db_healthy}")
    print(f"Conversation Context Length: {len(conversation_context)}")
    print(f"Vector Context Length: {len(vector_context)}")
    print(f"Combined Context Length: {len(combined_context)}")
    print(f"=== END DEBUG ===")
    
    # Generate response using multi-agent system
    intelligence_level = request.intelligence_level or user.intelligence_level
    
    # Handle responses based on classification
    if not is_stem:
        # For casual messages, use the query classifier service for dynamic responses
        response = query_classifier.get_casual_response(request.query)
        
        agent_response = {
            "response": response,
            "intelligence_level": intelligence_level
        }
    else:
        # For STEM topics, use the full agent system with STEM context
        agent_response = agent_service.generate_response(
            query=request.query,
            context=combined_context,
            intelligence_level=intelligence_level
        )
    
    # Get relevant video clips and 3D model - only for STEM topics
    relevant_clips = []
    relevant_model = None
    
    if is_stem:
        relevant_clips = youtube_service.get_relevant_clips(request.query, topic)
        relevant_model = model3d_service.search_models(request.query, topic)
    
    # Save chat history (individual message)
    chat_history = ChatHistory(
        user_id=user.id,
        query=request.query,
        response=agent_response["response"],
        intelligence_level=agent_response["intelligence_level"],
        topic=topic
    )
    db.add(chat_history)
    
    # Save search history
    search_history = SearchHistory(
        user_id=user.id,
        query=request.query,
        topic=topic
    )
    db.add(search_history)
    
    db.commit()
    
    return ChatResponse(
        response=agent_response["response"],
        intelligence_level=agent_response["intelligence_level"],
        topic=topic,
        relevant_clips=relevant_clips,
        relevant_model=relevant_model
    )

def get_conversation_context(db: Session, user_id: int, current_query: str, topic: str) -> str:
    """Get conversation context from user's recent chat history"""
    try:
        # Get recent chat history for the same topic (last 5 messages to avoid overwhelming)
        recent_chats = db.query(ChatHistory).filter(
            ChatHistory.user_id == user_id,
            ChatHistory.topic == topic
        ).order_by(ChatHistory.created_at.desc()).limit(5).all()
        
        if not recent_chats:
            return ""
        
        # Build conversation context
        context_parts = []
        context_parts.append(f"Previous conversation context (topic: {topic}):")
        
        # Add recent messages in chronological order, but limit context length
        context_length = 0
        max_context_length = 1500  # Reduced to avoid overwhelming the AI
        
        for chat in reversed(recent_chats):
            if context_length >= max_context_length:
                break
                
            if chat.query:  # User message
                message_text = f"User: {chat.query}"
                if context_length + len(message_text) <= max_context_length:
                    context_parts.append(message_text)
                    context_length += len(message_text)
                    
            if chat.response:  # Bot response
                # Truncate long responses to keep context manageable
                response_text = chat.response[:200] + "..." if len(chat.response) > 200 else chat.response
                message_text = f"Assistant: {response_text}"
                if context_length + len(message_text) <= max_context_length:
                    context_parts.append(message_text)
                    context_length += len(message_text)
        
        context_parts.append(f"\nCurrent user query: {current_query}")
        
        return "\n".join(context_parts)
        
    except Exception as e:
        print(f"Error getting conversation context: {e}")
        return ""



@router.get("/history")
def get_chat_history(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
    limit: int = 10
):
    """Get user's chat history"""
    user = auth_service.get_current_user(db, credentials.credentials)
    
    history = db.query(ChatHistory).filter(
        ChatHistory.user_id == user.id
    ).order_by(ChatHistory.created_at.desc()).limit(limit).all()
    
    return history

@router.get("/search-history")
def get_search_history(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
    limit: int = 20
):
    """Get user's search history"""
    user = auth_service.get_current_user(db, credentials.credentials)
    
    history = db.query(SearchHistory).filter(
        SearchHistory.user_id == user.id
    ).order_by(SearchHistory.created_at.desc()).limit(limit).all()
    
    return history

@router.delete("/history/{chat_id}")
def delete_chat_history(
    chat_id: int,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Delete a specific chat history entry"""
    user = auth_service.get_current_user(db, credentials.credentials)
    
    # Find the chat history entry
    chat_entry = db.query(ChatHistory).filter(
        ChatHistory.id == chat_id,
        ChatHistory.user_id == user.id
    ).first()
    
    if not chat_entry:
        raise HTTPException(status_code=404, detail="Chat history entry not found")
    
    # Delete the entry
    db.delete(chat_entry)
    db.commit()
    
    return {"message": "Chat history entry deleted successfully"}

@router.post("/history/conversation/delete")
def delete_chat_conversation(
    request: DeleteConversationRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Delete all chat history entries that contain a specific query text"""
    try:
        user = auth_service.get_current_user(db, credentials.credentials)
        
        # Find all chat history entries that contain the query text
        chat_entries = db.query(ChatHistory).filter(
            ChatHistory.user_id == user.id,
            ChatHistory.query.like(f"%{request.query_text}%")
        ).all()
        
        if not chat_entries:
            raise HTTPException(status_code=404, detail="No matching chat history found")
        
        # Delete all matching entries
        for entry in chat_entries:
            db.delete(entry)
        
        db.commit()
        
        return {"message": f"Deleted {len(chat_entries)} chat history entries"}
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error deleting conversation: {str(e)}") 