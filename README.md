# STEM Chatbot for 6th-8th Grade Students

A comprehensive STEM chatbot system with RAG capabilities, multi-agent intelligence levels, and quiz functionality.

## Features

### 🤖 Multi-Agent System
- **Beginner Agent**: Simple explanations with multiple real-life examples
- **Intermediate Agent**: Moderate complexity with some examples
- **Advanced Agent**: In-depth explanations with technical details
- **Adaptive Intelligence**: Intelligence level updates based on quiz performance

### 📚 RAG (Retrieval-Augmented Generation)
- YouTube transcript extraction and processing
- Vector database storage using ChromaDB
- Context-aware responses based on video content

### 🎯 Quiz System
- MCQ generation based on user search history
- Adaptive difficulty based on intelligence level
- Performance tracking and intelligence level updates

### 🎥 Video Integration
- YouTube video processing and transcript extraction
- Manual clip metadata management
- Relevant video clip suggestions

### 👤 User Management
- User registration and authentication
- Profile management with intelligence tracking
- Search history and quiz performance analytics

## Tech Stack

- **Backend**: FastAPI, SQLAlchemy, PostgreSQL/SQLite
- **AI/ML**: OpenAI GPT-3.5-turbo, LangChain, LangGraph
- **Vector Database**: ChromaDB
- **Authentication**: JWT with bcrypt
- **YouTube Processing**: youtube-transcript-api, pytube

## Setup Instructions

### 1. Environment Setup

```bash
# Clone the repository
git clone <repository-url>
cd stem-chatbot

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Environment Configuration

Copy the environment template and configure your settings:

```bash
# Copy environment template
cp env_example.txt .env

# Edit .env file with your configuration
```

Required environment variables:
```env
# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Database Configuration (SQLite for development)
DATABASE_URL=sqlite:///./stem_chatbot.db

# Security
SECRET_KEY=your_secret_key_here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Vector Database
CHROMA_PERSIST_DIRECTORY=./chroma_db
```

### 3. Database Setup

The application will automatically create the database tables on first run. For production, you may want to use PostgreSQL:

```env
DATABASE_URL=postgresql://username:password@localhost:5432/stem_chatbot
```

### 4. Run the Application

```bash
# Start the development server
python main.py

# Or using uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

## API Documentation

### Authentication Endpoints

#### Register User
```http
POST /auth/register
Content-Type: application/json

{
  "username": "student123",
  "email": "student@example.com",
  "password": "securepassword"
}
```

#### Login
```http
POST /auth/login
Content-Type: application/x-www-form-urlencoded

username=student123&password=securepassword
```

### Chat Endpoints

#### Submit STEM Query
```http
POST /chat/query
Authorization: Bearer <token>
Content-Type: application/json

{
  "query": "What is Newton's first law of motion?",
  "intelligence_level": "intermediate"
}
```

#### Get Chat History
```http
GET /chat/history?limit=10
Authorization: Bearer <token>
```

### Quiz Endpoints

#### Generate Quiz
```http
POST /quiz/generate
Authorization: Bearer <token>
Content-Type: application/json

{
  "topic": "physics"
}
```

#### Submit Quiz
```http
POST /quiz/submit
Authorization: Bearer <token>
Content-Type: application/json

{
  "quiz_id": 1234,
  "answers": {
    "1": "A",
    "2": "C",
    "3": "B"
  }
}
```

### Video Management

#### Process YouTube Video
```http
POST /videos/process?url=https://youtube.com/watch?v=VIDEO_ID&topic=physics
Authorization: Bearer <token>
```

#### Upload Clip Metadata
```http
POST /videos/upload-metadata
Authorization: Bearer <token>
Content-Type: multipart/form-data

file: <metadata.json>
```

### User Profile

#### Get User Profile
```http
GET /users/profile
Authorization: Bearer <token>
```

#### Update Profile
```http
PUT /users/profile
Authorization: Bearer <token>
Content-Type: application/json

{
  "intelligence_level": "advanced"
}
```

## Video Metadata Format

The system uses JSON files for manual clip metadata management:

```json
{
  "video_id": "dQw4w9WgXcQ",
  "title": "Physics Introduction",
  "topic": "physics",
  "duration": 1800,
  "url": "https://youtube.com/watch?v=dQw4w9WgXcQ",
  "transcript": "Full transcript text...",
  "clips": [
    {
      "start_time": 30,
      "end_time": 90,
      "topic": "newton_laws",
      "description": "Explanation of Newton's First Law"
    },
    {
      "start_time": 120,
      "end_time": 180,
      "topic": "force_motion",
      "description": "Force and motion examples"
    }
  ]
}
```

## Intelligence Level System

### Beginner Level
- Simple, clear explanations
- Multiple real-life examples
- Step-by-step breakdowns
- Engaging and fun language

### Intermediate Level
- Moderate complexity
- Some technical concepts
- 2-3 examples
- Balance of simplicity and depth

### Advanced Level
- Technical and precise language
- Mathematical formulas when relevant
- Detailed analysis
- Advanced connections

### Level Progression
- **Beginner → Intermediate**: 80%+ quiz score
- **Intermediate → Advanced**: 90%+ quiz score
- **Advanced → Intermediate**: <70% quiz score
- **Intermediate → Beginner**: <60% quiz score

## Development

### Project Structure
```
stem-chatbot/
├── app/
│   ├── core/
│   │   └── config.py
│   ├── routers/
│   │   ├── auth.py
│   │   ├── chat.py
│   │   ├── quiz.py
│   │   ├── videos.py
│   │   └── users.py
│   ├── services/
│   │   ├── agent_service.py
│   │   ├── auth_service.py
│   │   ├── quiz_service.py
│   │   ├── vector_service.py
│   │   └── youtube_service.py
│   ├── database.py
│   ├── models.py
│   └── schemas.py
├── main.py
├── requirements.txt
└── README.md
```

### Adding New Features

1. **New Service**: Add to `app/services/`
2. **New Router**: Add to `app/routers/`
3. **New Model**: Add to `app/models.py`
4. **New Schema**: Add to `app/schemas.py`

## Testing

```bash
# Run the application
python main.py

# Test endpoints using curl or Postman
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"username":"test","email":"test@example.com","password":"password"}'
```

## Production Deployment

1. Use PostgreSQL instead of SQLite
2. Set up proper environment variables
3. Use a production ASGI server like Gunicorn
4. Set up proper CORS configuration
5. Implement rate limiting
6. Add logging and monitoring

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License. 