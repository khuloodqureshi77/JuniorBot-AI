from sqlalchemy.orm import Session
from app.models import CoursePerformance, QuizAttempt
from app.core.config import settings
from typing import Dict, Optional
import math

class CoursePerformanceService:
    
    # Define course mappings
    COURSE_MAPPINGS = {
        'science': ['Physics', 'Chemistry', 'Biology', 'Astronomy', 'Geology'],
        'technology': ['Computer Science', 'Programming', 'Web Development', 'Artificial Intelligence', 'Cybersecurity'],
        'engineering': ['Civil Engineering', 'Mechanical Engineering', 'Electrical Engineering', 'Chemical Engineering', 'Aerospace Engineering'],
        'mathematics': ['Algebra', 'Geometry', 'Calculus', 'Statistics', 'Trigonometry']
    }
    
    @staticmethod
    def get_course_from_topic(topic: str) -> str:
        """Determine which course a topic belongs to"""
        topic_lower = topic.lower()
        
        for course, topics in CoursePerformanceService.COURSE_MAPPINGS.items():
            for course_topic in topics:
                if course_topic.lower() in topic_lower or topic_lower in course_topic.lower():
                    return course
        
        # Default mapping for custom topics
        if any(word in topic_lower for word in ['physics', 'chemistry', 'biology', 'astronomy', 'geology']):
            return 'science'
        elif any(word in topic_lower for word in ['computer', 'programming', 'web', 'ai', 'cyber']):
            return 'technology'
        elif any(word in topic_lower for word in ['engineering', 'mechanical', 'electrical', 'chemical', 'aero']):
            return 'engineering'
        elif any(word in topic_lower for word in ['algebra', 'geometry', 'calculus', 'statistics', 'trigonometry', 'math']):
            return 'mathematics'
        
        return 'science'  # Default fallback
    
    @staticmethod
    def calculate_intelligence_level(average_score: float) -> str:
        """Calculate intelligence level based on average score"""
        if average_score >= 0.9:
            return settings.ADVANCED
        elif average_score >= 0.7:
            return settings.INTERMEDIATE
        else:
            return settings.BEGINNER
    
    @staticmethod
    def update_course_performance(db: Session, user_id: int, topic: str, score: float) -> CoursePerformance:
        """Update course performance for a user after a quiz attempt"""
        course = CoursePerformanceService.get_course_from_topic(topic)
        
        # Get or create course performance record
        course_perf = db.query(CoursePerformance).filter(
            CoursePerformance.user_id == user_id,
            CoursePerformance.course == course
        ).first()
        
        if not course_perf:
            course_perf = CoursePerformance(
                user_id=user_id,
                course=course,
                average_score=score,
                total_attempts=1,
                intelligence_level=CoursePerformanceService.calculate_intelligence_level(score)
            )
            db.add(course_perf)
        else:
            # Update existing record
            total_score = course_perf.average_score * course_perf.total_attempts + score
            course_perf.total_attempts += 1
            course_perf.average_score = total_score / course_perf.total_attempts
            course_perf.intelligence_level = CoursePerformanceService.calculate_intelligence_level(course_perf.average_score)
        
        db.flush()
        return course_perf
    
    @staticmethod
    def get_course_intelligence_level(db: Session, user_id: int, topic: str) -> str:
        """Get the intelligence level for a specific course/topic"""
        course = CoursePerformanceService.get_course_from_topic(topic)
        
        course_perf = db.query(CoursePerformance).filter(
            CoursePerformance.user_id == user_id,
            CoursePerformance.course == course
        ).first()
        
        if course_perf:
            return course_perf.intelligence_level
        
        # Return default level if no performance data exists
        return settings.INTERMEDIATE
    
    @staticmethod
    def get_all_course_performance(db: Session, user_id: int) -> Dict[str, Dict]:
        """Get performance data for all courses for a user"""
        performances = db.query(CoursePerformance).filter(
            CoursePerformance.user_id == user_id
        ).all()
        
        result = {}
        for perf in performances:
            result[perf.course] = {
                'average_score': perf.average_score,
                'total_attempts': perf.total_attempts,
                'intelligence_level': perf.intelligence_level,
                'last_updated': perf.last_updated
            }
        
        # Add default values for courses with no performance data
        for course in CoursePerformanceService.COURSE_MAPPINGS.keys():
            if course not in result:
                result[course] = {
                    'average_score': 0.0,
                    'total_attempts': 0,
                    'intelligence_level': settings.INTERMEDIATE,
                    'last_updated': None
                }
        
        return result
    
    @staticmethod
    def get_recommended_topics(db: Session, user_id: int, course: str) -> list:
        """Get recommended topics based on user's performance in a course"""
        course_perf = db.query(CoursePerformance).filter(
            CoursePerformance.user_id == user_id,
            CoursePerformance.course == course
        ).first()
        
        if not course_perf or course_perf.total_attempts < 3:
            # Not enough data, return basic topics
            return CoursePerformanceService.COURSE_MAPPINGS.get(course, [])[:3]
        
        # Return topics based on performance level
        if course_perf.intelligence_level == settings.ADVANCED:
            return CoursePerformanceService.COURSE_MAPPINGS.get(course, [])[-2:]  # More advanced topics
        elif course_perf.intelligence_level == settings.INTERMEDIATE:
            return CoursePerformanceService.COURSE_MAPPINGS.get(course, [])[1:4]  # Middle topics
        else:
            return CoursePerformanceService.COURSE_MAPPINGS.get(course, [])[:3]  # Basic topics
