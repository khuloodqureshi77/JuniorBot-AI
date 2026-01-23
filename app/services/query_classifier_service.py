from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq
from typing import Dict, Any, Literal
from app.core.config import settings
import json
import random

class QueryClassifierService:
    def __init__(self):
        # Initialize LLM for classification
        if settings.groq_api_key:
            self.llm = ChatGroq(
                api_key=settings.groq_api_key,
                model_name=getattr(settings, "groq_model", "llama3-70b-8192"),
                temperature=0.1  # Low temperature for consistent classification
            )
        elif settings.openai_api_key:
            self.llm = ChatOpenAI(
                api_key=settings.openai_api_key,
                model=getattr(settings, "openai_model", "gpt-4o-mini"),
                temperature=0.1  # Low temperature for consistent classification
            )
        else:
            self.llm = None
    
    def classify_query(self, query: str) -> Dict[str, Any]:
        """
        Classify a user query as STEM-related or casual using zero-shot LLM classification.
        
        Args:
            query: The user's input query
            
        Returns:
            Dict containing:
            - is_stem: Boolean indicating if query is STEM-related
            - confidence: Confidence score (0-1)
            - reasoning: Brief explanation of classification
            - topic: Detected STEM topic if applicable
        """
        if not self.llm:
            # Fallback to keyword-based classification if no LLM available
            return self._fallback_classification(query)
        
        try:
            classification_prompt = f"""
            You are a query classifier for a STEM education chatbot. Your task is to determine if a user's query is STEM-related or casual conversation.
            
            User Query: "{query}"
            
            Instructions:
            1. Analyze if the query is related to Science, Technology, Engineering, or Mathematics (STEM)
            2. STEM queries include questions about physics, chemistry, biology, math, engineering, technology, etc.
            3. Casual queries include greetings, small talk, personal questions, non-educational topics
            4. If STEM-related, identify the specific topic area
            5. Provide confidence level and reasoning
            
            Respond in this exact JSON format:
            {{
                "is_stem": true/false,
                "confidence": 0.0-1.0,
                "reasoning": "Brief explanation of your classification",
                "topic": "specific_stem_topic_or_null"
            }}
            
            STEM topics can be: science, technology, engineering, mathematics, astronomy, geology, computer_science, etc.
            If not STEM-related, set topic to null.
            
            Only return valid JSON, no other text.
            """
            
            response = self.llm.invoke(classification_prompt)
            
            # Parse the JSON response
            try:
                result = json.loads(response.content.strip())
                
                # Validate the response structure
                if not isinstance(result, dict):
                    raise ValueError("Response is not a dictionary")
                
                required_fields = ["is_stem", "confidence", "reasoning", "topic"]
                if not all(field in result for field in required_fields):
                    raise ValueError("Missing required fields in response")
                
                # Ensure confidence is a number between 0 and 1
                if not isinstance(result["confidence"], (int, float)) or not 0 <= result["confidence"] <= 1:
                    result["confidence"] = 0.5
                
                # Ensure is_stem is boolean
                result["is_stem"] = bool(result["is_stem"])
                
                # Ensure topic is string or null
                if result["topic"] is not None and not isinstance(result["topic"], str):
                    result["topic"] = None
                
                return result
                
            except json.JSONDecodeError as e:
                print(f"JSON parsing error in classification response: {e}")
                return self._fallback_classification(query)
                
        except Exception as e:
            print(f"Error in LLM classification: {e}")
            return self._fallback_classification(query)
    
    def _fallback_classification(self, query: str) -> Dict[str, Any]:
        """
        Fallback classification using keyword matching when LLM is not available.
        This maintains the existing functionality as a backup.
        """
        query_lower = query.lower()
        
        # Check for casual/greeting messages first
        casual_words = [
            "hello", "hi", "hey", "what's up", "whats up", "sup", 
            "thanks", "thank you", "goodbye", "bye", "good morning", 
            "good afternoon", "good evening", "how are you", 
            "nice to meet you", "pleasure", "welcome", "okay", "ok", 
            "yes", "no", "maybe", "sure", "cool", "awesome", "great", 
            "good", "bad", "fine", "alright", "nice", "wow", "amazing", 
            "perfect", "excellent", "fantastic", "wonderful", "lovely", 
            "beautiful", "sweet", "kind", "helpful", "appreciate", 
            "grateful", "blessed", "happy", "sad", "angry", "tired", 
            "busy", "free", "available", "ready", "done", "finished", 
            "complete", "understand", "got it", "see you", "take care", 
            "have a good day", "good night", "sleep well", "who are you"
        ]
        
        if any(word in query_lower for word in casual_words):
            return {
                "is_stem": False,
                "confidence": 0.9,
                "reasoning": "Query contains casual/greeting keywords",
                "topic": None
            }
        
        # Define topic keywords for STEM classification
        topics = {
            "science": ["force", "motion", "energy", "gravity", "velocity", "acceleration", "mass", "weight", "momentum", "work", "power", "electricity", "magnetism", "wave", "sound", "light", "heat", "temperature", "pressure", "fluid", "gas", "liquid", "solid", "newton", "law", "inertia", "friction", "momentum", "kinetic", "potential", "atom", "molecule", "reaction", "element", "compound", "chemical", "acid", "base", "ph", "solution", "mixture", "substance", "matter", "particle", "electron", "proton", "neutron", "nucleus", "bond", "covalent", "ionic", "metallic", "organic", "inorganic", "catalyst", "enzyme", "polymer", "monomer", "cell", "organism", "ecosystem", "evolution", "photosynthesis", "respiration", "dna", "gene", "protein", "enzyme", "tissue", "organ", "system", "species", "population", "community", "habitat", "adaptation", "mutation", "natural selection", "food chain", "web", "biodiversity", "classification", "kingdom", "phylum", "class", "order", "family", "genus", "heart", "brain", "density"],
            "technology": ["computer", "programming", "code", "software", "hardware", "algorithm", "data", "database", "network", "internet", "web", "app", "application", "digital", "electronic", "device", "smartphone", "laptop", "server", "cloud", "artificial intelligence", "ai", "machine learning", "cybersecurity", "encryption", "blockchain", "virtual reality", "vr", "augmented reality", "ar", "robotics", "automation", "cyber", "digital", "binary", "byte", "bit", "pixel", "resolution", "bandwidth", "latency", "protocol", "api", "interface", "user experience", "ux", "design", "development", "coding", "scripting", "debugging", "testing", "deployment", "version control", "git", "repository", "framework", "library", "package", "dependency", "compiler", "interpreter", "runtime", "memory", "storage", "cache", "buffer", "queue", "stack", "tree", "graph", "array", "list", "hash", "sort", "search", "filter", "map", "reduce", "function", "class", "object", "inheritance", "polymorphism", "encapsulation", "abstraction"],
            "engineering": ["design", "build", "construct", "structure", "bridge", "building", "road", "tunnel", "dam", "skyscraper", "foundation", "beam", "column", "truss", "arch", "cable", "suspension", "cantilever", "load", "stress", "strain", "tension", "compression", "shear", "bending", "moment", "torque", "friction", "lubrication", "gear", "pulley", "lever", "wheel", "axle", "spring", "damping", "vibration", "resonance", "frequency", "amplitude", "wavelength", "circuit", "voltage", "current", "resistance", "capacitance", "inductance", "transformer", "motor", "generator", "battery", "solar", "wind", "hydro", "nuclear", "thermal", "mechanical", "electrical", "chemical", "civil", "aerospace", "biomedical", "environmental", "industrial", "materials", "metals", "ceramics", "polymers", "composites", "alloys", "steel", "concrete", "wood", "plastic", "glass", "fiber", "nanotechnology", "microfabrication", "manufacturing", "assembly", "quality control", "inspection", "testing", "certification", "standards", "codes", "regulations", "safety", "reliability", "efficiency", "optimization", "simulation", "modeling", "analysis", "calculation", "measurement", "instrumentation", "sensor", "actuator", "controller", "automation", "robotics", "mechatronics"],
            "mathematics": ["equation", "algebra", "geometry", "calculus", "statistics", "probability", "fraction", "decimal", "percentage", "ratio", "proportion", "variable", "function", "graph", "plot", "slope", "derivative", "integral", "limit", "series", "sequence", "matrix", "vector", "trigonometry", "angle", "triangle", "circle", "square", "cube", "area", "volume", "perimeter", "circumference", "radius", "diameter", "hypotenuse", "adjacent", "opposite", "sine", "cosine", "tangent", "cosecant", "secant", "cotangent", "degree", "radian", "gradient", "velocity", "acceleration", "momentum", "force", "work", "energy", "power", "efficiency", "coefficient", "constant", "polynomial", "quadratic", "cubic", "linear", "exponential", "logarithm", "natural log", "euler", "pi", "infinity", "limit", "convergence", "divergence", "summation", "product", "factorial", "permutation", "combination", "binomial", "normal distribution", "mean", "median", "mode", "variance", "standard deviation", "correlation", "regression", "hypothesis", "test", "confidence interval", "p-value", "significance", "random", "sample", "population", "parameter", "statistic", "estimate", "prediction", "interpolation", "extrapolation", "optimization", "maximize", "minimize", "critical point", "inflection point", "asymptote", "symmetry", "transformation", "rotation", "translation", "reflection", "dilation", "similarity", "congruence", "theorem", "proof", "axiom", "postulate", "lemma", "corollary"]
        }
        
        # Check for exact topic matches
        for topic, keywords in topics.items():
            if any(keyword in query_lower for keyword in keywords):
                return {
                    "is_stem": True,
                    "confidence": 0.95,
                    "reasoning": f"Query contains {topic} keywords",
                    "topic": topic
                }
        
        # Check for broader topic indicators
        if any(word in query_lower for word in ["compare", "difference", "similar", "relation", "how", "what", "why", "when", "where"]):
            # Try to infer topic from context
            if any(word in query_lower for word in ["atom", "molecule", "element", "compound", "chemical", "reaction"]):
                return {
                    "is_stem": True,
                    "confidence": 0.8,
                    "reasoning": "Query appears to be about science concepts",
                    "topic": "science"
                }
            elif any(word in query_lower for word in ["force", "motion", "energy", "gravity", "velocity", "newton"]):
                return {
                    "is_stem": True,
                    "confidence": 0.8,
                    "reasoning": "Query appears to be about science concepts",
                    "topic": "science"
                }
            elif any(word in query_lower for word in ["cell", "organism", "dna", "gene", "species", "heart", "brain"]):
                return {
                    "is_stem": True,
                    "confidence": 0.8,
                    "reasoning": "Query appears to be about science concepts",
                    "topic": "science"
                }
            elif any(word in query_lower for word in ["computer", "programming", "code", "software", "algorithm", "data"]):
                return {
                    "is_stem": True,
                    "confidence": 0.8,
                    "reasoning": "Query appears to be about technology concepts",
                    "topic": "technology"
                }
            elif any(word in query_lower for word in ["design", "build", "construct", "structure", "bridge", "building"]):
                return {
                    "is_stem": True,
                    "confidence": 0.8,
                    "reasoning": "Query appears to be about engineering concepts",
                    "topic": "engineering"
                }
            elif any(word in query_lower for word in ["equation", "algebra", "geometry", "calculus", "number"]):
                return {
                    "is_stem": True,
                    "confidence": 0.8,
                    "reasoning": "Query appears to be about mathematics concepts",
                    "topic": "mathematics"
                }
        
        # Default to general STEM if uncertain
        return {
            "is_stem": True,
            "confidence": 0.6,
            "reasoning": "Query appears to be educational but topic is unclear",
            "topic": "general"
        }
    
    def get_casual_response(self, query: str) -> str:
        """
        Generate appropriate casual responses for non-STEM queries.
        This replaces the hardcoded responses with more dynamic ones.
        """
        query_lower = query.lower()
        
        # Greeting responses
        if any(word in query_lower for word in ["hello", "hi", "hey", "what's up", "whats up", "sup", "good morning", "good afternoon", "good evening"]):
            responses = [
                "Hi there! How can I help you with your studies today?",
                "Hello! I'm here to help you learn. What would you like to explore?",
                "Hey! Ready to dive into some interesting topics?",
                "Good to see you! What shall we learn about today?"
            ]
            return random.choice(responses)
        
        # Gratitude responses
        elif any(word in query_lower for word in ["thanks", "thank you", "appreciate", "grateful"]):
            responses = [
                "You're welcome! I'm happy to help.",
                "Anytime! Learning together is what I'm here for.",
                "My pleasure! Feel free to ask more questions.",
                "Glad I could help! What else would you like to know?"
            ]
            return random.choice(responses)
        
        # Farewell responses
        elif any(word in query_lower for word in ["goodbye", "bye", "see you", "take care", "good night", "sleep well"]):
            responses = [
                "Goodbye! Feel free to come back anytime for more learning.",
                "See you later! Keep that curiosity alive!",
                "Take care! Don't forget to keep exploring the world around you.",
                "Good night! Sweet dreams of scientific discoveries!"
            ]
            return random.choice(responses)
        
        # Well-being responses
        elif "how are you" in query_lower:
            responses = [
                "I'm doing great, thank you for asking! How can I assist you with your studies?",
                "I'm excellent and ready to help you learn! What's on your mind?",
                "I'm doing well! Let's focus on something interesting to learn together.",
                "I'm fantastic! How about we explore something new today?"
            ]
            return random.choice(responses)
        
        # Identity questions
        elif "who are you" in query_lower:
            responses = [
                "I'm your STEM learning assistant! I'm here to help you explore science, technology, engineering, and mathematics in an engaging way.",
                "I'm a friendly AI tutor focused on STEM education. I love helping students understand complex concepts through clear explanations and examples.",
                "I'm your science buddy! I'm here to make learning about physics, chemistry, biology, and math fun and accessible.",
                "I'm an AI assistant designed to help you learn STEM subjects. I can explain concepts, answer questions, and guide you through your studies."
            ]
            return random.choice(responses)
        
        # Positive acknowledgment responses
        elif any(word in query_lower for word in ["yes", "okay", "ok", "sure", "cool", "awesome", "great", "good", "nice", "wow", "amazing", "perfect", "excellent", "fantastic", "wonderful", "lovely", "beautiful", "sweet", "kind", "helpful"]):
            responses = [
                "Great! I'm glad you think so. How can I help with your studies?",
                "Awesome! Let's keep that enthusiasm going. What would you like to learn?",
                "Perfect! Now let's channel that energy into learning something new.",
                "Excellent! What topic should we explore together?"
            ]
            return random.choice(responses)
        
        # Negative acknowledgment responses
        elif any(word in query_lower for word in ["no", "bad", "sad", "angry", "tired", "busy"]):
            responses = [
                "I understand. Maybe I can help you with something interesting to take your mind off things?",
                "I'm sorry to hear that. Learning something new can be a great distraction. What interests you?",
                "That's tough. Sometimes diving into a fascinating topic can help. What would you like to explore?",
                "I get it. How about we find something exciting to learn about together?"
            ]
            return random.choice(responses)
        
        # Default casual response
        else:
            responses = [
                "Hello! I'm here to help with your studies. What would you like to learn about?",
                "Hi there! I'm your STEM learning assistant. What topic interests you?",
                "Hello! Ready to explore some fascinating concepts together?",
                "Hi! I'm here to make learning fun and engaging. What shall we discover?"
            ]
            return random.choice(responses)
