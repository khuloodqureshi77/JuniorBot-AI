from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq
from typing import List, Dict, Any, Optional
from app.core.config import settings
import json
import random

class QuizService:
    def __init__(self):
        print(f"=== QUIZ SERVICE INITIALIZATION ===")
        print(f"Groq API key available: {'Yes' if settings.groq_api_key else 'No'}")
        print(f"OpenAI API key available: {'Yes' if settings.openai_api_key else 'No'}")
        print(f"Groq API key: {settings.groq_api_key[:10] if settings.groq_api_key else 'None'}...")
        print(f"OpenAI API key: {settings.openai_api_key[:10] if settings.openai_api_key else 'None'}...")
        
        try:
            if settings.groq_api_key:
                print(f"Initializing Groq LLM with API key: {settings.groq_api_key[:10]}...")
                self.llm = ChatGroq(
                    api_key=settings.groq_api_key,
                    model_name=getattr(settings, "groq_model", "llama3-70b-8192"),
                    temperature=0.8
                )
                print("Groq LLM initialized successfully")
            elif settings.openai_api_key:
                print(f"Initializing OpenAI LLM with API key: {settings.openai_api_key[:10]}...")
                self.llm = ChatOpenAI(
                    api_key=settings.openai_api_key,
                    model="gpt-3.5-turbo",
                    temperature=0.8
                )
                print("OpenAI LLM initialized successfully")
            else:
                print("WARNING: No API keys found! Using fallback quiz generation only.")
                self.llm = None
        except Exception as e:
            print(f"ERROR initializing LLM: {e}")
            self.llm = None
    
    def generate_quiz(self, topic: str, user_history: List[str] = None, intelligence_level: str = "intermediate") -> Dict[str, Any]:
        """Generate a quiz based on topic and user history using AI"""
        
        print(f"=== QUIZ SERVICE DEBUG ===")
        print(f"Generating quiz for topic: {topic}")
        print(f"Intelligence level: {intelligence_level}")
        print(f"User history: {user_history}")
        
        # Create context from user history
        context = ""
        if user_history:
            context = f"Based on the user's previous searches: {', '.join(user_history[-5:])} "
        
        # Improved prompt for better AI generation
        prompt = f"""
        You are an expert educator creating a multiple-choice quiz. Generate exactly {settings.QUIZ_QUESTIONS_COUNT} questions about: {topic}
        
        {context}
        
        CRITICAL REQUIREMENTS:
        1. Create EXACTLY {settings.QUIZ_QUESTIONS_COUNT} questions (no more, no less)
        2. Each question must have exactly 4 options labeled A, B, C, D
        3. Only ONE option should be correct
        4. Make questions appropriate for {intelligence_level} level students
        5. Focus specifically on the topic: {topic}
        6. Make questions engaging and relevant
        
        FORMAT EACH QUESTION EXACTLY LIKE THIS:
        {{
            "question": "What is the main process by which plants convert sunlight into energy?",
            "options": ["A. Respiration", "B. Photosynthesis", "C. Digestion", "D. Excretion"],
            "correct_answer": "B",
            "explanation": "Photosynthesis is the process where plants use sunlight to convert carbon dioxide and water into glucose and oxygen."
        }}
        
        IMPORTANT: Return ONLY the JSON array. No additional text, no explanations, just the JSON.
        """
        
        print(f"Using prompt: {prompt}")
        
        try:
            # Try to generate with AI first
            if not self.llm:
                print("No LLM available, using fallback quiz generation")
                return self._create_topic_specific_questions(topic, intelligence_level)
                
            print("Attempting AI generation...")
            response = self.llm.invoke(prompt)
            response_text = response.content.strip()
            print(f"AI response received: {response_text[:200]}...")
            
            # Clean the response to extract just the JSON
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0]
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0]
            
            print(f"Cleaned response: {response_text[:200]}...")
            
            # Try to parse the response as JSON
            questions = json.loads(response_text)
            print(f"Parsed JSON successfully. Questions count: {len(questions)}")
            
            # Validate the questions
            if not isinstance(questions, list) or len(questions) != settings.QUIZ_QUESTIONS_COUNT:
                raise ValueError(f"Invalid question format or count. Expected {settings.QUIZ_QUESTIONS_COUNT}, got {len(questions) if isinstance(questions, list) else 'not a list'}")
            
            # Validate each question
            formatted_questions = []
            for i, q in enumerate(questions):
                if not all(key in q for key in ["question", "options", "correct_answer"]):
                    raise ValueError(f"Question {i+1} missing required fields: {list(q.keys())}")
                
                if not isinstance(q["options"], list) or len(q["options"]) != 4:
                    raise ValueError(f"Question {i+1} must have exactly 4 options. Got: {len(q['options']) if isinstance(q['options'], list) else 'not a list'}")
                
                if q["correct_answer"] not in ["A", "B", "C", "D"]:
                    raise ValueError(f"Question {i+1} must have correct answer A, B, C, or D. Got: {q['correct_answer']}")
                
                formatted_question = {
                    "id": i + 1,
                    "question": q["question"],
                    "options": q["options"],
                    "correct_answer": q["correct_answer"],
                    "explanation": q.get("explanation", f"Correct answer: {q['correct_answer']}")
                }
                formatted_questions.append(formatted_question)
            
            quiz_id = random.randint(1000, 9999)
            result = {
                "quiz_id": quiz_id,
                "topic": topic,
                "intelligence_level": intelligence_level,
                "questions": formatted_questions,
                "total_questions": len(formatted_questions)
            }
            
            print(f"Successfully generated quiz with ID: {quiz_id}")
            return result
            
        except (json.JSONDecodeError, ValueError, KeyError) as e:
            # If AI generation fails, try a more specific prompt
            print(f"AI generation failed with error: {e}. Attempting fallback.")
            return self._generate_ai_fallback_quiz(topic, intelligence_level)
    
    def _generate_ai_fallback_quiz(self, topic: str, intelligence_level: str) -> Dict[str, Any]:
        """Generate AI-powered fallback quiz with a more specific prompt"""
        
        print(f"Using AI fallback for topic: {topic}")
        
        # More specific prompt for the topic
        specific_prompt = f"""
        Create exactly {settings.QUIZ_QUESTIONS_COUNT} multiple choice questions about {topic}.
        
        Rules:
        - Each question must have 4 options (A, B, C, D)
        - Only one correct answer per question
        - Make questions specific to {topic}
        - Difficulty: {intelligence_level} level
        
        Return a JSON array like this:
        [
            {{
                "question": "Question text here?",
                "options": ["A. Option A", "B. Option B", "C. Option C", "D. Option D"],
                "correct_answer": "A",
                "explanation": "Brief explanation"
            }}
        ]
        
        Focus specifically on {topic}. Return only the JSON array.
        """
        
        try:
            print("Attempting AI fallback generation...")
            response = self.llm.invoke(specific_prompt)
            response_text = response.content.strip()
            print(f"AI fallback response: {response_text[:200]}...")
            
            # Extract JSON from response
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0]
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0]
            
            questions = json.loads(response_text)
            print(f"Parsed fallback JSON. Questions count: {len(questions)}")
            
            # Validate and format
            formatted_questions = []
            for i, q in enumerate(questions[:settings.QUIZ_QUESTIONS_COUNT]):
                if all(key in q for key in ["question", "options", "correct_answer"]):
                    formatted_question = {
                        "id": i + 1,
                        "question": q["question"],
                        "options": q["options"],
                        "correct_answer": q["correct_answer"],
                        "explanation": q.get("explanation", f"Correct answer: {q['correct_answer']}")
                    }
                    formatted_questions.append(formatted_question)
            
            # If we still don't have enough questions, create topic-specific ones
            while len(formatted_questions) < settings.QUIZ_QUESTIONS_COUNT:
                question_num = len(formatted_questions) + 1
                new_question = {
                    "id": question_num,
                    "question": f"Question {question_num} about {topic}: What is a key concept related to {topic}?",
                    "options": [
                        f"A. {topic} concept A",
                        f"B. {topic} concept B", 
                        f"C. {topic} concept C",
                        f"D. {topic} concept D"
                    ],
                    "correct_answer": "A",
                    "explanation": f"This question tests understanding of {topic} concepts."
                }
                formatted_questions.append(new_question)
            
            quiz_id = random.randint(1000, 9999)
            result = {
                "quiz_id": quiz_id,
                "topic": topic,
                "intelligence_level": intelligence_level,
                "questions": formatted_questions,
                "total_questions": len(formatted_questions)
            }
            
            print(f"Successfully generated fallback quiz with ID: {quiz_id}")
            return result
            
        except Exception as e:
            # Final fallback: create basic topic-specific questions
            print(f"Fallback generation failed with error: {e}. Attempting basic topic-specific questions.")
            return self._create_topic_specific_questions(topic, intelligence_level)
    
    def _create_topic_specific_questions(self, topic: str, intelligence_level: str) -> Dict[str, Any]:
        """Create basic topic-specific questions when AI completely fails"""
        
        print(f"Using basic topic-specific questions for topic: {topic}")
        
        questions = []
        for i in range(settings.QUIZ_QUESTIONS_COUNT):
            question_num = i + 1
            question = {
                "id": question_num,
                "question": f"Question {question_num}: What is a fundamental aspect of {topic}?",
                "options": [
                    f"A. {topic} principle A",
                    f"B. {topic} principle B",
                    f"C. {topic} principle C", 
                    f"D. {topic} principle D"
                ],
                "correct_answer": "A",
                "explanation": f"This question tests basic knowledge of {topic}."
            }
            questions.append(question)
        
        quiz_id = random.randint(1000, 9999)
        result = {
            "quiz_id": quiz_id,
            "topic": topic,
            "intelligence_level": intelligence_level,
            "questions": questions,
            "total_questions": len(questions)
        }
        
        print(f"Successfully generated basic topic-specific quiz with ID: {quiz_id}")
        return result
    
    def grade_quiz(self, quiz_data: Dict[str, Any], user_answers: Dict[int, str]) -> Dict[str, Any]:
        """Grade a quiz and return results"""
        questions = quiz_data["questions"]
        correct_answers = 0
        total_questions = len(questions)
        
        # Grade each question
        graded_questions = []
        for question in questions:
            question_id = question["id"]
            user_answer = user_answers.get(question_id, "")
            is_correct = user_answer == question["correct_answer"]
            
            if is_correct:
                correct_answers += 1
            
            graded_questions.append({
                "question_id": question_id,
                "question": question["question"],
                "user_answer": user_answer,
                "correct_answer": question["correct_answer"],
                "is_correct": is_correct,
                "explanation": question["explanation"]
            })
        
        # Calculate score
        score = correct_answers / total_questions if total_questions > 0 else 0
        
        # Determine new intelligence level based on performance
        new_intelligence_level = self._determine_new_intelligence_level(
            score, 
            quiz_data["intelligence_level"]
        )
        
        return {
            "score": score,
            "total_questions": total_questions,
            "correct_answers": correct_answers,
            "intelligence_level": quiz_data["intelligence_level"],
            "new_intelligence_level": new_intelligence_level,
            "graded_questions": graded_questions,
            "passed": score >= settings.QUIZ_PASS_THRESHOLD
        }
    
    def _determine_new_intelligence_level(self, score: float, current_level: str) -> str:
        """Determine new intelligence level based on quiz performance"""
        
        if current_level == "beginner":
            if score >= 0.8:  # 80% or higher
                return "intermediate"
            else:
                return "beginner"
        
        elif current_level == "intermediate":
            if score >= 0.9:  # 90% or higher
                return "advanced"
            elif score < 0.6:  # Below 60%
                return "beginner"
            else:
                return "intermediate"
        
        elif current_level == "advanced":
            if score < 0.7:  # Below 70%
                return "intermediate"
            else:
                return "advanced"
        
        return current_level 