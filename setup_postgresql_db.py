#!/usr/bin/env python3
"""
PostgreSQL database setup script for STEM Chatbot
"""

import os
import sys
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.database import Base, engine, SessionLocal
from app.models import User, ChatHistory, QuizAttempt, QuizQuestion, SearchHistory, VideoMetadata, VideoClip
from app.services.auth_service import AuthService

def check_database_connection():
    """Check if database connection is working"""
    try:
        # Test connection
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            print("✅ Database connection successful")
            return True
    except Exception as e:
        print(f"❌ Database connection failed: {str(e)}")
        print("Please check your PostgreSQL connection settings")
        return False

def create_database_tables():
    """Create all database tables"""
    try:
        print("📋 Creating database tables...")
        Base.metadata.create_all(bind=engine)
        print("✅ All tables created successfully")
        return True
    except Exception as e:
        print(f"❌ Error creating tables: {str(e)}")
        return False

def create_sample_data():
    """Create sample data for testing"""
    try:
        db = SessionLocal()
        
        # Check if test user already exists
        existing_user = db.query(User).filter(User.username == "testuser").first()
        if existing_user:
            print("ℹ️  Test user already exists, skipping sample data creation")
            return True
        
        print("📝 Creating sample test user...")
        
        # Create test user
        auth_service = AuthService()
        
        test_user = User(
            username="testuser",
            email="test@example.com",
            hashed_password=auth_service.get_password_hash("testpass123"),
            intelligence_level="intermediate"
        )
        
        db.add(test_user)
        db.commit()
        db.refresh(test_user)
        
        print("✅ Sample test user created")
        print("   Username: testuser")
        print("   Password: testpass123")
        print("   Email: test@example.com")
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating sample data: {str(e)}")
        return False

def main():
    """Main setup function"""
    print("🚀 Setting up PostgreSQL database for STEM Chatbot...")
    
    # Check database connection
    if not check_database_connection():
        print("❌ Cannot connect to database")
        return False
    
    # Create tables
    if not create_database_tables():
        print("❌ Failed to create database tables")
        return False
    
    # Create sample data
    if not create_sample_data():
        print("❌ Failed to create sample data")
        return False
    
    print("🎉 Database setup completed successfully!")
    print("\nYou can now:")
    print("1. Login with username: 'testuser' and password: 'testpass123'")
    print("2. Test the chat functionality")
    print("3. Use the quiz features")
    
    return True

if __name__ == "__main__":
    main()
