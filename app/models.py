from sqlalchemy import Column, Integer, String, Text, DateTime, Float, Boolean, ForeignKey, JSON, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
from app.core.config import settings

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    intelligence_level = Column(String, default=settings.INTERMEDIATE)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    chat_history = relationship("ChatHistory", back_populates="user")
    quiz_attempts = relationship("QuizAttempt", back_populates="user")
    search_history = relationship("SearchHistory", back_populates="user")
    course_performance = relationship("CoursePerformance", back_populates="user")

class ChatHistory(Base):
    __tablename__ = "chat_history"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    query = Column(Text)
    response = Column(Text)
    intelligence_level = Column(String)
    topic = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="chat_history")

class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    topic = Column(String)
    score = Column(Float)
    total_questions = Column(Integer)
    correct_answers = Column(Integer)
    intelligence_level = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="quiz_attempts")
    questions = relationship("QuizQuestion", back_populates="quiz_attempt")

class QuizQuestion(Base):
    __tablename__ = "quiz_questions"
    
    id = Column(Integer, primary_key=True, index=True)
    quiz_attempt_id = Column(Integer, ForeignKey("quiz_attempts.id"))
    question = Column(Text)
    correct_answer = Column(String)
    user_answer = Column(String)
    is_correct = Column(Boolean)
    
    # Relationships
    quiz_attempt = relationship("QuizAttempt", back_populates="questions")

class SearchHistory(Base):
    __tablename__ = "search_history"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    query = Column(Text)
    topic = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="search_history")

class VideoMetadata(Base):
    __tablename__ = "video_metadata"
    
    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(String, unique=True, index=True)
    title = Column(String)
    topic = Column(String)
    duration = Column(Integer)  # in seconds
    transcript = Column(Text)
    clips = Column(JSON)  # List of clip metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class VideoClip(Base):
    __tablename__ = "video_clips"
    
    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(String, ForeignKey("video_metadata.video_id"))
    start_time = Column(Integer)  # in seconds
    end_time = Column(Integer)  # in seconds
    topic = Column(String)
    description = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now()) 

class CoursePerformance(Base):
    __tablename__ = "course_performance"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    course = Column(String)  # science, technology, engineering, mathematics
    average_score = Column(Float, default=0.0)
    total_attempts = Column(Integer, default=0)
    intelligence_level = Column(String, default=settings.BEGINNER)
    last_updated = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="course_performance")
    
    # Ensure one record per user per course
    __table_args__ = (UniqueConstraint('user_id', 'course', name='unique_user_course'),) 