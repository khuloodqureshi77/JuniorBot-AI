from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models import User, QuizAttempt, SearchHistory
from app.schemas import UserProfile, UserUpdate
from app.services.auth_service import AuthService
from app.core.config import settings
from collections import Counter

router = APIRouter()
auth_service = AuthService()
security = HTTPBearer()

@router.get("/profile", response_model=UserProfile)
def get_user_profile(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get user profile with statistics"""
    user = auth_service.get_current_user(db, credentials.credentials)
    
    # Get quiz statistics
    quiz_stats = db.query(
        func.count(QuizAttempt.id).label('total_quizzes'),
        func.avg(QuizAttempt.score).label('average_score')
    ).filter(QuizAttempt.user_id == user.id).first()
    
    # Get favorite topics
    search_history = db.query(SearchHistory).filter(
        SearchHistory.user_id == user.id
    ).all()
    
    topics = [entry.topic for entry in search_history if entry.topic]
    topic_counts = Counter(topics)
    favorite_topics = [topic for topic, count in topic_counts.most_common(3)]
    
    return UserProfile(
        id=user.id,
        username=user.username,
        email=user.email,
        intelligence_level=user.intelligence_level,
        total_quizzes=quiz_stats.total_quizzes or 0,
        average_score=float(quiz_stats.average_score) if quiz_stats.average_score else 0.0,
        favorite_topics=favorite_topics,
        created_at=user.created_at
    )

@router.put("/profile", response_model=UserProfile)
def update_user_profile(
    user_update: UserUpdate,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Update user profile"""
    user = auth_service.get_current_user(db, credentials.credentials)
    
    # Update fields if provided
    if user_update.username is not None:
        # Check if username is already taken
        existing_user = db.query(User).filter(
            User.username == user_update.username,
            User.id != user.id
        ).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken"
            )
        user.username = user_update.username
    
    if user_update.email is not None:
        # Check if email is already taken
        existing_user = db.query(User).filter(
            User.email == user_update.email,
            User.id != user.id
        ).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already taken"
            )
        user.email = user_update.email
    
    if user_update.intelligence_level is not None:
        if user_update.intelligence_level not in [settings.BEGINNER, settings.INTERMEDIATE, settings.ADVANCED]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid intelligence level"
            )
        user.intelligence_level = user_update.intelligence_level
    
    db.commit()
    db.refresh(user)
    
    # Return updated profile
    return get_user_profile(credentials, db)

@router.get("/stats")
def get_user_stats(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get detailed user statistics"""
    user = auth_service.get_current_user(db, credentials.credentials)
    
    # Quiz statistics
    quiz_attempts = db.query(QuizAttempt).filter(
        QuizAttempt.user_id == user.id
    ).all()
    
    quiz_stats = {
        "total_attempts": len(quiz_attempts),
        "average_score": sum(q.score for q in quiz_attempts) / len(quiz_attempts) if quiz_attempts else 0,
        "highest_score": max(q.score for q in quiz_attempts) if quiz_attempts else 0,
        "lowest_score": min(q.score for q in quiz_attempts) if quiz_attempts else 0,
        "topics_attempted": list(set(q.topic for q in quiz_attempts))
    }
    
    # Search statistics
    search_history = db.query(SearchHistory).filter(
        SearchHistory.user_id == user.id
    ).all()
    
    search_stats = {
        "total_searches": len(search_history),
        "unique_topics": list(set(s.topic for s in search_history if s.topic)),
        "recent_searches": [s.query for s in search_history[-5:]]
    }
    
    # Intelligence level progression
    intelligence_progression = []
    for attempt in quiz_attempts:
        intelligence_progression.append({
            "date": attempt.created_at,
            "level": attempt.intelligence_level,
            "score": attempt.score
        })
    
    return {
        "user_id": user.id,
        "username": user.username,
        "current_intelligence_level": user.intelligence_level,
        "quiz_stats": quiz_stats,
        "search_stats": search_stats,
        "intelligence_progression": intelligence_progression
    }

@router.get("/leaderboard")
def get_leaderboard(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
    limit: int = 10
):
    """Get leaderboard of users by quiz performance"""
    # Get users with their average quiz scores
    leaderboard = db.query(
        User.username,
        func.avg(QuizAttempt.score).label('average_score'),
        func.count(QuizAttempt.id).label('total_quizzes')
    ).join(QuizAttempt, User.id == QuizAttempt.user_id).group_by(
        User.id, User.username
    ).order_by(
        func.avg(QuizAttempt.score).desc()
    ).limit(limit).all()
    
    return [
        {
            "username": entry.username,
            "average_score": float(entry.average_score),
            "total_quizzes": entry.total_quizzes
        }
        for entry in leaderboard
    ]

@router.get("/intelligence-levels")
def get_intelligence_level_distribution(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get distribution of intelligence levels across all users"""
    distribution = db.query(
        User.intelligence_level,
        func.count(User.id).label('count')
    ).group_by(User.intelligence_level).all()
    
    return [
        {
            "level": entry.intelligence_level,
            "count": entry.count
        }
        for entry in distribution
    ] 