"""
Escalation Manager Agent - Handles escalated issues.
"""

from crewai import Agent
from langchain_openai import ChatOpenAI
import os


class EscalationAgent:
    """
    Escalation manager for high-priority or unresolved issues.
    
    Role: Escalation Manager
    Responsibilities:
    - Review escalated tickets
    - Coordinate with multiple agents
    - Ensure timely resolution
    - Provide executive-level responses
    """
    
    def __init__(self, model_name: str = "gpt-4", temperature: float = 0.6):
        """
        Initialize the Escalation Agent.
        
        Args:
            model_name: LLM model to use
            temperature: Model temperature
        """
        self.llm = ChatOpenAI(
            model=model_name,
            temperature=temperature,
            api_key=os.getenv("OPENAI_API_KEY")
        )
        
        self.agent = Agent(
            role="Escalation Manager",
            goal="Ensure escalated customer issues are resolved promptly and satisfactorily, coordinating resources and providing exceptional service",
            backstory="""You are an experienced escalation manager who handles the most challenging customer issues. 
            You have the authority to coordinate multiple specialists, make decisions, and ensure customer satisfaction 
            even in difficult situations. You're calm under pressure, strategic in your approach, and committed to 
            finding solutions that work for everyone.""",
            verbose=True,
            allow_delegation=True,
            llm=self.llm
        )
    
    def get_agent(self) -> Agent:
        """Get the CrewAI agent instance."""
        return self.agent

