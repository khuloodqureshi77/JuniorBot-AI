from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, QuizAttempt, QuizQuestion, SearchHistory
from app.schemas import QuizRequest, QuizResponse, QuizSubmission, QuizResult
from app.services.auth_service import AuthService
from app.services.quiz_service import QuizService
from app.services.course_performance_service import CoursePerformanceService
from app.core.config import settings
from collections import Counter
import random

router = APIRouter()
auth_service = AuthService()
quiz_service = QuizService()
security = HTTPBearer()

# Shared quiz store (in production, use Redis or database)
quiz_store = {}

def get_user_search_history(db: Session, user_id: int, limit: int = 10) -> list:
    """Get user's recent search history"""
    history = db.query(SearchHistory).filter(
        SearchHistory.user_id == user_id
    ).order_by(SearchHistory.created_at.desc()).limit(limit).all()
    
    return [entry.query for entry in history]

def get_favorite_topics(db: Session, user_id: int) -> list:
    """Get user's favorite topics based on search history"""
    history = db.query(SearchHistory).filter(
        SearchHistory.user_id == user_id
    ).all()
    
    topics = [entry.topic for entry in history if entry.topic]
    topic_counts = Counter(topics)
    
    # Return top 3 most searched topics
    return [topic for topic, count in topic_counts.most_common(3)]

@router.post("/generate", response_model=QuizResponse)
def generate_quiz(
    request: QuizRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Generate a quiz based on topic and user history"""
    user = auth_service.get_current_user(db, credentials.credentials)
    
    # Get user's search history for context
    search_history = get_user_search_history(db, user.id)
    
    # Generate quiz
    print(f"Calling quiz service to generate quiz...")
    
    # Get course-specific intelligence level for this topic
    course_intelligence_level = CoursePerformanceService.get_course_intelligence_level(db, user.id, request.topic)
    print(f"Using course-specific intelligence level: {course_intelligence_level} for topic: {request.topic}")
    
    quiz_data = quiz_service.generate_quiz(
        topic=request.topic,
        user_history=search_history,
        intelligence_level=course_intelligence_level
    )
    
    print(f"=== QUIZ GENERATION DEBUG ===")
    print(f"Topic: {request.topic}")
    print(f"Generated quiz_data: {quiz_data}")
    print(f"Quiz ID: {quiz_data.get('quiz_id')}")
    print(f"Quiz ID type: {type(quiz_data.get('quiz_id'))}")
    print(f"Questions count: {len(quiz_data.get('questions', []))}")
    
    # Ensure quiz_id is an integer
    if not quiz_data.get('quiz_id'):
        print("ERROR: No quiz_id generated! Creating fallback quiz_id")
        quiz_data['quiz_id'] = random.randint(1000, 9999)
    
    # Ensure quiz_id is an integer
    quiz_data['quiz_id'] = int(quiz_data['quiz_id'])
    print(f"Final quiz_id: {quiz_data['quiz_id']} (type: {type(quiz_data['quiz_id'])})")
    
    # Store the quiz data for later retrieval during submission
    quiz_store[quiz_data["quiz_id"]] = quiz_data
    print(f"Stored quiz {quiz_data['quiz_id']} in quiz_store. Total stored: {len(quiz_store)}")
    
    return QuizResponse(
        quiz_id=quiz_data["quiz_id"],
        questions=quiz_data["questions"],
        topic=quiz_data["topic"]
    )

@router.post("/submit", response_model=QuizResult)
def submit_quiz(
    submission: QuizSubmission,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Submit quiz answers and get results"""
    print(f"=== QUIZ SUBMISSION DEBUG ===")
    print(f"Quiz ID: {submission.quiz_id}")
    print(f"Quiz ID type: {type(submission.quiz_id)}")
    print(f"Answers: {submission.answers}")
    print(f"Answers type: {type(submission.answers)}")
    print(f"Answers keys: {list(submission.answers.keys()) if submission.answers else 'None'}")
    print(f"Quiz store contents: {list(quiz_store.keys())}")
    print(f"Quiz store types: {[type(k) for k in quiz_store.keys()]}")
    
    user = auth_service.get_current_user(db, credentials.credentials)
    print(f"User: {user.id}, Intelligence level: {user.intelligence_level}")
    
    # Ensure quiz_id is an integer for lookup
    lookup_quiz_id = int(submission.quiz_id)
    print(f"Looking up quiz with ID: {lookup_quiz_id} (type: {type(lookup_quiz_id)})")
    
    # Retrieve the actual quiz data that was generated
    quiz_data = quiz_store.get(lookup_quiz_id)
    print(f"Quiz data found: {quiz_data is not None}")
    
    if not quiz_data:
        # If quiz not found, return error
        print(f"Quiz {submission.quiz_id} not found in store")
        raise HTTPException(status_code=404, detail="Quiz not found. Please generate a new quiz.")
    
    print(f"Quiz data: {quiz_data}")
    
    # Grade the actual quiz
    try:
        result = quiz_service.grade_quiz(quiz_data, submission.answers)
        print(f"Grading result: {result}")
    except Exception as e:
        print(f"Error grading quiz: {e}")
        raise HTTPException(status_code=500, detail=f"Error grading quiz: {str(e)}")
    
    # Save quiz attempt to database
    try:
        quiz_attempt = QuizAttempt(
            user_id=user.id,
            topic=quiz_data.get("topic", "unknown"),
            score=result["score"],
            total_questions=result["total_questions"],
            correct_answers=result["correct_answers"],
            intelligence_level=result["intelligence_level"]
        )
        db.add(quiz_attempt)
        db.flush()  # Get the ID
        
        # Save individual questions
        for graded_q in result["graded_questions"]:
            quiz_question = QuizQuestion(
                quiz_attempt_id=quiz_attempt.id,
                question=graded_q["question"],
                correct_answer=graded_q["correct_answer"],
                user_answer=graded_q["user_answer"],
                is_correct=graded_q["is_correct"]
            )
            db.add(quiz_question)
        
        # Update course-specific performance
        course_perf = CoursePerformanceService.update_course_performance(
            db, user.id, quiz_data.get("topic", "unknown"), result["score"]
        )
        print(f"Updated course performance for {course_perf.course}: {course_perf.intelligence_level} (avg: {course_perf.average_score:.2f})")
        
        # Update user's general intelligence level if it changed (optional - you can remove this if you want only course-specific)
        if result["new_intelligence_level"] != user.intelligence_level:
            user.intelligence_level = result["new_intelligence_level"]
        
        db.commit()
        print("Database operations completed successfully")
    except Exception as e:
        print(f"Database error: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
    
    # Clean up the stored quiz data
    if lookup_quiz_id in quiz_store:
        del quiz_store[lookup_quiz_id]
        print(f"Cleaned up quiz {lookup_quiz_id} from store")
    else:
        print(f"Warning: Quiz {lookup_quiz_id} not found in store for cleanup")
    
    print(f"Quiz submission completed successfully")
    return QuizResult(
        score=result["score"],
        total_questions=result["total_questions"],
        correct_answers=result["correct_answers"],
        intelligence_level=result["intelligence_level"],
        new_intelligence_level=result["new_intelligence_level"]
    )

@router.get("/test")
def test_endpoint():
    """Test endpoint to verify backend is working"""
    return {"message": "Backend is working!", "quiz_store_size": len(quiz_store)}

@router.get("/test-generate")
def test_quiz_generation():
    """Test endpoint to verify quiz generation works without authentication"""
    try:
        print("=== TESTING QUIZ GENERATION ===")
        quiz_data = quiz_service.generate_quiz(
            topic="Physics",
            user_history=[],
            intelligence_level="beginner"
        )
        print(f"Test quiz generated: {quiz_data}")
        return {
            "message": "Quiz generation test successful!",
            "quiz_data": quiz_data,
            "quiz_store_size": len(quiz_store)
        }
    except Exception as e:
        print(f"Test quiz generation failed: {e}")
        return {"error": str(e), "quiz_store_size": len(quiz_store)}

@router.get("/history")
def get_quiz_history(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
    limit: int = 10
):
    """Get user's quiz history"""
    user = auth_service.get_current_user(db, credentials.credentials)
    
    history = db.query(QuizAttempt).filter(
        QuizAttempt.user_id == user.id
    ).order_by(QuizAttempt.created_at.desc()).limit(limit).all()
    
    return history

@router.get("/course-performance")
def get_course_performance(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get user's performance across all courses"""
    user = auth_service.get_current_user(db, credentials.credentials)
    
    performance = CoursePerformanceService.get_all_course_performance(db, user.id)
    
    return {
        "user_id": user.id,
        "course_performance": performance,
        "overall_intelligence_level": user.intelligence_level
    }

@router.get("/recommended-topics/{course}")
def get_recommended_topics(
    course: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get recommended topics for a specific course based on user's performance"""
    user = auth_service.get_current_user(db, credentials.credentials)
    
    if course not in CoursePerformanceService.COURSE_MAPPINGS:
        raise HTTPException(status_code=400, detail=f"Invalid course: {course}")
    
    recommended_topics = CoursePerformanceService.get_recommended_topics(db, user.id, course)
    course_perf = CoursePerformanceService.get_all_course_performance(db, user.id).get(course, {})
    
    return {
        "course": course,
        "recommended_topics": recommended_topics,
        "performance": course_perf,
        "all_topics": CoursePerformanceService.COURSE_MAPPINGS[course]
    }

@router.get("/topics")
def get_quiz_topics(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get available quiz topics based on user's search history and course performance"""
    user = auth_service.get_current_user(db, credentials.credentials)
    
    favorite_topics = get_favorite_topics(db, user.id)
    
    # Add some default topics if user has no history
    if not favorite_topics:
        favorite_topics = ["science", "technology", "engineering", "mathematics"]
    
    # Get course performance to show current levels
    course_performance = CoursePerformanceService.get_all_course_performance(db, user.id)
    
    return {
        "favorite_topics": favorite_topics,
        "all_topics": ["science", "technology", "engineering", "mathematics", "astronomy", "geology"],
        "course_performance": course_performance
    } 