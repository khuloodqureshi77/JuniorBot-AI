from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END, START
from typing import Dict, Any, List, TypedDict
from app.core.config import settings
import json

class AgentState(TypedDict):
    query: str
    context: str
    intelligence_level: str
    response: str
    examples: List[str]
    real_life_examples: List[str]
    complexity: str
    final_response: str

class MultiAgentService:
    def __init__(self):
        # Initialize LLM only if API key is provided; otherwise enable graceful fallback
        if settings.groq_api_key:
            # Use ChatGroq with correct parameter names
            self.llm = ChatGroq(
                groq_api_key=settings.groq_api_key,
                model_name=getattr(settings, "groq_model", "llama3-70b-8192"),
                temperature=0.7
            )
            self.workflow = self._create_workflow()
        elif settings.openai_api_key:
            self.llm = ChatOpenAI(
                api_key=settings.openai_api_key,
                model=getattr(settings, "openai_model", "gpt-4o-mini"),
                temperature=0.7
            )
            # Create the workflow
            self.workflow = self._create_workflow()
        else:
            self.llm = None
            self.workflow = None
    
    def _create_workflow(self):
        """Create the LangGraph workflow"""
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("analyze_query", self._analyze_query)
        workflow.add_node("beginner_agent", self._beginner_agent)
        workflow.add_node("intermediate_agent", self._intermediate_agent)
        workflow.add_node("advanced_agent", self._advanced_agent)
        workflow.add_node("finalize_response", self._finalize_response)
        
        # Add START edge
        workflow.add_edge(START, "analyze_query")
        
        # Add conditional routing from analyze_query
        workflow.add_conditional_edges(
            "analyze_query",
            self._route_to_agent,
            {
                "beginner": "beginner_agent",
                "intermediate": "intermediate_agent",
                "advanced": "advanced_agent"
            }
        )
        
        # Add edges from agents to finalize
        workflow.add_edge("beginner_agent", "finalize_response")
        workflow.add_edge("intermediate_agent", "finalize_response")
        workflow.add_edge("advanced_agent", "finalize_response")
        workflow.add_edge("finalize_response", END)
        
        return workflow.compile()
    
    def _analyze_query(self, state: AgentState) -> AgentState:
        """Analyze the query and determine the appropriate intelligence level"""
        query = state["query"]
        intelligence_level = state["intelligence_level"]
        
        # If intelligence level is explicitly set, use it
        if intelligence_level in ["beginner", "intermediate", "advanced"]:
            state["intelligence_level"] = intelligence_level
            return state
        
        # Otherwise, analyze the query to determine level
        analysis_prompt = f"""
        Analyze this STEM query and determine the appropriate intelligence level:
        Query: {query}
        
        Intelligence levels:
        - beginner: Simple explanations with many examples, real-life applications
        - intermediate: Moderate complexity with some examples
        - advanced: In-depth explanations with technical details
        
        Return only: beginner, intermediate, or advanced
        """
        
        response = self.llm.invoke(analysis_prompt)
        determined_level = response.content.strip().lower()
        
        state["intelligence_level"] = determined_level
        return state
    
    def _route_to_agent(self, state: AgentState) -> str:
        """Route to the appropriate agent based on intelligence level"""
        return state["intelligence_level"]
    
    def _beginner_agent(self, state: AgentState) -> AgentState:
        """Beginner agent - simple explanations with many examples"""
        query = state["query"]
        context = state["context"]
        
        # Check if there's actual conversation context
        has_conversation_context = "Previous conversation context" in context
        
        prompt = f"""
        You are a STEM tutor for 6th-8th grade students. Provide a BEGINNER level explanation.
        
        Student's question: {query}
        
        Context (including previous conversation and video content):
        {context}
        
        Requirements:
        1. Use simple, clear language
        2. Provide 3-4 real-life examples
        3. Use analogies and metaphors
        4. Break down complex concepts into simple parts
        5. Include step-by-step explanations
        6. Make it engaging and fun
        """
        
        # Only add conversation-specific instructions if there's actual context
        if has_conversation_context:
            prompt += """
        7. Reference previous conversation if relevant
        8. Build upon previous knowledge shared in the conversation
        """
        
        prompt += """
        
        Format your response with:
        - Main explanation
        - Real-life examples
        - Simple analogies
        - Step-by-step breakdown
        """
        
        response = self.llm.invoke(prompt)
        
        # Update the state
        state["response"] = response.content
        state["complexity"] = "beginner"
        state["examples"] = self._extract_examples(response.content)
        state["real_life_examples"] = self._extract_real_life_examples(response.content)
        
        return state
    
    def _intermediate_agent(self, state: AgentState) -> AgentState:
        """Intermediate agent - moderate complexity with some examples"""
        query = state["query"]
        context = state["context"]
        
        # Check if there's actual conversation context
        has_conversation_context = "Previous conversation context" in context
        
        prompt = f"""
        You are a STEM tutor for 6th-8th grade students. Provide an INTERMEDIATE level explanation.
        
        Student's question: {query}
        
        Context (including previous conversation and video content):
        {context}
        
        Requirements:
        1. Use clear but slightly more technical language
        2. Provide 2-3 examples
        3. Include some mathematical concepts if relevant
        4. Explain the "why" behind concepts
        5. Connect to related topics
        6. Balance simplicity with depth
        """
        
        # Only add conversation-specific instructions if there's actual context
        if has_conversation_context:
            prompt += """
        7. Reference previous conversation if relevant
        8. Build upon previous knowledge shared in the conversation
        """
        
        prompt += """
        
        Format your response with:
        - Main explanation
        - Key examples
        - Underlying principles
        - Connections to other topics
        """
        
        response = self.llm.invoke(prompt)
        
        # Update the state
        state["response"] = response.content
        state["complexity"] = "intermediate"
        state["examples"] = self._extract_examples(response.content)
        state["real_life_examples"] = self._extract_real_life_examples(response.content)
        
        return state
    
    def _advanced_agent(self, state: AgentState) -> AgentState:
        """Advanced agent - in-depth explanations with technical details"""
        query = state["query"]
        context = state["context"]
        
        # Check if there's actual conversation context
        has_conversation_context = "Previous conversation context" in context
        
        prompt = f"""
        You are a STEM tutor for 6th-8th grade students. Provide an ADVANCED level explanation.
        
        Student's question: {query}
        
        Context (including previous conversation and video content):
        {context}
        
        Requirements:
        1. Use more technical and precise language
        2. Include mathematical formulas if relevant
        3. Explain underlying mechanisms
        4. Connect to advanced concepts
        5. Provide detailed analysis
        6. Include historical context if relevant
        7. Discuss limitations and assumptions
        """
        
        # Only add conversation-specific instructions if there's actual context
        if has_conversation_context:
            prompt += """
        8. Reference previous conversation if relevant
        9. Build upon previous knowledge shared in the conversation
        """
        
        prompt += """
        
        Format your response with:
        - Detailed explanation
        - Technical details
        - Mathematical concepts
        - Advanced connections
        - Critical analysis
        """
        
        response = self.llm.invoke(prompt)
        
        # Update the state
        state["response"] = response.content
        state["complexity"] = "advanced"
        state["examples"] = self._extract_examples(response.content)
        state["real_life_examples"] = self._extract_real_life_examples(response.content)
        
        return state
    
    def _finalize_response(self, state: AgentState) -> AgentState:
        """Finalize the response with proper formatting"""
        response = state["response"]
        complexity = state["complexity"]
        
        # Add complexity indicator
        formatted_response = f"[{complexity.upper()} LEVEL EXPLANATION]\n\n{response}"
        
        # Update the state with the final response
        state["final_response"] = formatted_response
        state["response"] = formatted_response
        
        return state
    
    def _extract_examples(self, text: str) -> List[str]:
        """Extract examples from the response text"""
        # Simple extraction - look for patterns like "For example", "Example:", etc.
        examples = []
        lines = text.split('\n')
        
        for line in lines:
            if any(keyword in line.lower() for keyword in ['example:', 'for example', 'such as', 'like']):
                examples.append(line.strip())
        
        return examples[:3]  # Return up to 3 examples
    
    def _extract_real_life_examples(self, text: str) -> List[str]:
        """Extract real-life examples from the response text"""
        # Look for real-life context indicators
        real_life_examples = []
        lines = text.split('\n')
        
        for line in lines:
            if any(keyword in line.lower() for keyword in ['real life', 'everyday', 'daily', 'common', 'practical']):
                real_life_examples.append(line.strip())
        
        return real_life_examples[:2]  # Return up to 2 real-life examples
    
    def generate_response(self, query: str, context: str, intelligence_level: str = "intermediate") -> Dict[str, Any]:
        """Generate a response using the multi-agent system; fallback if no OpenAI key."""
        # Fallback when OPENAI_API_KEY is not set
        if self.workflow is None or self.llm is None:
            level = intelligence_level if intelligence_level in ["beginner", "intermediate", "advanced"] else "intermediate"
            header = f"[{level.upper()} LEVEL EXPLANATION]"
            
            # Provide a more helpful fallback response
            if context and context.strip():
                context_section = f"\n\nRelevant context:\n{context}"
            else:
                context_section = ""
            
            # Create a more structured fallback response
            answer = (
                f"{header}\n\n"
                f"Here's a concise explanation for: '{query}'.{context_section}\n\n"
                f"Note: LLM unavailable; returning a simplified explanation.\n"
                f"Try updating your API key and restarting the server.\n\n"
                f"Key points to consider:\n"
                f"- Break the concept into simple parts\n"
                f"- Relate it to everyday examples\n"
                f"- Identify definitions and formulas (if any)\n"
                f"- Think about practical applications\n"
            )
            return {
                "response": answer,
                "intelligence_level": level,
                "complexity": level,
                "examples": [],
                "real_life_examples": []
            }

        # Normal path using the LangGraph workflow
        initial_state = {
            "query": query,
            "context": context,
            "intelligence_level": intelligence_level,
            "response": "",
            "examples": [],
            "real_life_examples": [],
            "complexity": "",
            "final_response": ""
        }

        try:
            result = self.workflow.invoke(initial_state)
            return {
                "response": result["final_response"],
                "intelligence_level": result["intelligence_level"],
                "complexity": result["complexity"],
                "examples": result["examples"],
                "real_life_examples": result["real_life_examples"]
            }
        except Exception as e:
            # Log the underlying error for debugging in server logs
            try:
                print(f"LLM error during workflow invocation: {e}")
            except Exception:
                pass
            # Graceful fallback if the LLM call fails (e.g., incorrect API key)
            level = intelligence_level if intelligence_level in ["beginner", "intermediate", "advanced"] else "intermediate"
            header = f"[{level.upper()} LEVEL EXPLANATION]"
            
            # Provide a more helpful fallback response
            if context and context.strip():
                context_section = f"\n\nRelevant context:\n{context}"
            else:
                context_section = ""
            
            answer = (
                f"{header}\n\n"
                f"Here's a concise explanation for: '{query}'.{context_section}\n\n"
                f"Note: LLM unavailable; returning a simplified explanation.\n"
                f"Try updating your API key and restarting the server.\n\n"
                f"Key points to consider:\n"
                f"- Break the concept into simple parts\n"
                f"- Relate it to everyday examples\n"
                f"- Identify definitions and formulas (if any)\n"
                f"- Think about practical applications\n"
            )
            return {
                "response": answer,
                "intelligence_level": level,
                "complexity": level,
                "examples": [],
                "real_life_examples": []
            }