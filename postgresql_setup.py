#!/usr/bin/env python3
"""
PostgreSQL Setup Helper Script
"""

import os
import subprocess
import sys

def check_postgresql_installation():
    """Check if PostgreSQL is installed and running"""
    try:
        # Check if psql command exists
        result = subprocess.run(['psql', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ PostgreSQL is installed")
            print(f"   Version: {result.stdout.strip()}")
            return True
        else:
            print("❌ PostgreSQL is not installed or not in PATH")
            return False
    except FileNotFoundError:
        print("❌ PostgreSQL is not installed or not in PATH")
        print("Please install PostgreSQL from https://www.postgresql.org/download/")
        return False

def check_postgresql_service():
    """Check if PostgreSQL service is running"""
    try:
        # Try to connect to PostgreSQL
        result = subprocess.run(['psql', '-U', 'postgres', '-c', 'SELECT 1'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ PostgreSQL service is running")
            return True
        else:
            print("❌ PostgreSQL service is not running or connection failed")
            print("Error:", result.stderr.strip())
            return False
    except Exception as e:
        print(f"❌ Error checking PostgreSQL service: {str(e)}")
        return False

def create_database():
    """Create the stem_chatbot database"""
    try:
        print("📋 Creating stem_chatbot database...")
        
        # Check if database already exists
        result = subprocess.run(['psql', '-U', 'postgres', '-lqt'], 
                              capture_output=True, text=True)
        
        if 'stem_chatbot' in result.stdout:
            print("ℹ️  Database 'stem_chatbot' already exists")
            return True
        
        # Create database
        result = subprocess.run(['createdb', '-U', 'postgres', 'stem_chatbot'], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Database 'stem_chatbot' created successfully")
            return True
        else:
            print(f"❌ Failed to create database: {result.stderr.strip()}")
            return False
            
    except Exception as e:
        print(f"❌ Error creating database: {str(e)}")
        return False

def test_database_connection():
    """Test connection to the database"""
    try:
        print("🔍 Testing database connection...")
        
        result = subprocess.run([
            'psql', '-U', 'postgres', '-d', 'stem_chatbot', 
            '-c', 'SELECT current_database(), current_user;'
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Database connection successful")
            print("   Database:", result.stdout.strip().split('\n')[2])
            return True
        else:
            print(f"❌ Database connection failed: {result.stderr.strip()}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing connection: {str(e)}")
        return False

def create_env_file():
    """Create .env file with PostgreSQL configuration"""
    if os.path.exists('.env'):
        print("ℹ️  .env file already exists")
        return True
    
    try:
        print("📝 Creating .env file...")
        
        env_content = """# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Database Configuration - PostgreSQL
DATABASE_URL=postgresql://postgres:password@localhost:5432/stem_chatbot

# Security
SECRET_KEY=your_secret_key_here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Vector Database
CHROMA_PERSIST_DIRECTORY=./chroma_db

# YouTube API (Optional)
YOUTUBE_API_KEY=your_youtube_api_key_here
"""
        
        with open('.env', 'w') as f:
            f.write(env_content)
        
        print("✅ .env file created")
        print("⚠️  Please update the following in .env:")
        print("   - Replace 'password' with your PostgreSQL password")
        print("   - Add your OpenAI API key")
        print("   - Add your secret key")
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating .env file: {str(e)}")
        return False

def show_next_steps():
    """Show next steps after setup"""
    print("\n🎯 Next Steps:")
    print("1. Update .env file with your actual passwords and API keys")
    print("2. Install Python dependencies: pip install -r requirements.txt")
    print("3. Run database setup: python setup_database.py")
    print("4. Start the server: python start_server.py")
    print("5. Test the API: python test_setup.py")

def main():
    """Main setup function"""
    print("🐘 PostgreSQL Setup Helper")
    print("=" * 40)
    
    # Check PostgreSQL installation
    if not check_postgresql_installation():
        return False
    
    # Check PostgreSQL service
    if not check_postgresql_service():
        print("\n💡 To start PostgreSQL service:")
        print("   - Windows: Start PostgreSQL service from Services")
        print("   - Linux/Mac: sudo systemctl start postgresql")
        return False
    
    # Create database
    if not create_database():
        return False
    
    # Test connection
    if not test_database_connection():
        return False
    
    # Create .env file
    create_env_file()
    
    # Show next steps
    show_next_steps()
    
    print("\n🎉 PostgreSQL setup completed!")
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 