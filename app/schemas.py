from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime

# User Schemas
class UserBase(BaseModel):
    username: str
    email: EmailStr

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    intelligence_level: Optional[str] = None

class User(UserBase):
    id: int
    intelligence_level: str
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# Authentication Schemas
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

# Chat Schemas
class ChatRequest(BaseModel):
    query: str
    intelligence_level: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    intelligence_level: str
    topic: str
    relevant_clips: List[Dict[str, Any]] = []
    relevant_model: Optional[Dict[str, Any]] = None

class ChatMessage(BaseModel):
    text: str
    isUser: bool
    timestamp: Optional[datetime] = None

# Quiz Schemas
class QuizQuestionSchema(BaseModel):
    question: str
    options: List[str]
    correct_answer: str

class QuizRequest(BaseModel):
    topic: str

class QuizResponse(BaseModel):
    quiz_id: int
    questions: List[QuizQuestionSchema]
    topic: str

class QuizSubmission(BaseModel):
    quiz_id: int
    answers: Dict[int, str]  # question_id: answer

class QuizResult(BaseModel):
    score: float
    total_questions: int
    correct_answers: int
    intelligence_level: str
    new_intelligence_level: Optional[str] = None

# Video Schemas
class VideoMetadataCreate(BaseModel):
    video_id: str
    title: str
    topic: str
    duration: int
    transcript: str
    clips: List[Dict[str, Any]] = []

class VideoMetadataResponse(BaseModel):
    id: int
    video_id: str
    title: str
    topic: str
    duration: int
    clips: List[Dict[str, Any]]
    created_at: datetime

    class Config:
        from_attributes = True

class VideoClipCreate(BaseModel):
    video_id: str
    start_time: int
    end_time: int
    topic: str
    description: str

class VideoClipResponse(BaseModel):
    id: int
    video_id: str
    start_time: int
    end_time: int
    topic: str
    description: str
    created_at: datetime

    class Config:
        from_attributes = True

# Search History Schemas
class SearchHistoryResponse(BaseModel):
    id: int
    query: str
    topic: str
    created_at: datetime

    class Config:
        from_attributes = True

# User Profile Schemas
class UserProfile(BaseModel):
    id: int
    username: str
    email: str
    intelligence_level: str
    total_quizzes: int
    average_score: float
    favorite_topics: List[str]
    created_at: datetime

    class Config:
        from_attributes = True 