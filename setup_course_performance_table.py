#!/usr/bin/env python3
"""
Script to set up the course_performance table in the database.
Run this after updating the models to add the new table.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import create_engine, text
from app.core.config import settings
from app.models import Base, CoursePerformance
from app.database import engine

def setup_course_performance_table():
    """Create the course_performance table if it doesn't exist"""
    try:
        print("Setting up course_performance table...")
        
        # Create the table
        Base.metadata.create_all(bind=engine, tables=[CoursePerformance.__table__])
        
        print("✅ Course performance table created successfully!")
        
        # Verify the table exists
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_name = 'course_performance'
            """))
            
            if result.fetchone():
                print("✅ Table verification successful!")
                
                # Show table structure
                result = conn.execute(text("""
                    SELECT column_name, data_type, is_nullable
                    FROM information_schema.columns
                    WHERE table_name = 'course_performance'
                    ORDER BY ordinal_position
                """))
                
                print("\n📋 Table structure:")
                for row in result.fetchall():
                    print(f"  - {row[0]}: {row[1]} ({'NULL' if row[2] == 'YES' else 'NOT NULL'})")
                    
            else:
                print("❌ Table verification failed!")
                
    except Exception as e:
        print(f"❌ Error setting up course_performance table: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("🚀 Setting up course performance tracking system...")
    
    if setup_course_performance_table():
        print("\n🎉 Course performance system setup complete!")
        print("\nThis system will now:")
        print("  - Track performance separately for each course (Science, Technology, Engineering, Mathematics)")
        print("  - Calculate course-specific intelligence levels based on quiz performance")
        print("  - Generate course-appropriate quiz questions based on performance level")
        print("  - Provide personalized topic recommendations for each course")
        print("  - Show performance analytics in the quiz interface")
    else:
        print("\n❌ Setup failed. Please check the error messages above.")
        sys.exit(1)
