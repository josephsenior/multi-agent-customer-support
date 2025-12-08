"""
Support Agent - First line of customer support.
"""

from crewai import Agent
from langchain_openai import ChatOpenAI
import os
from ..utils.openrouter_client import create_llm


class SupportAgent:
    """
    Primary support agent that handles initial customer inquiries.
    
    Role: Customer Support Representative
    Responsibilities:
    - Greet customers and understand their issues
    - Provide initial responses and solutions
    - Escalate complex issues to technical specialists
    - Maintain friendly and professional communication
    """
    
    def __init__(self, model_name: str = "gpt-4", temperature: float = 0.7):
        """
        Initialize the Support Agent.
        
        Args:
            model_name: LLM model to use (or OpenRouter model if USE_OPENROUTER=true)
            temperature: Model temperature
        """
        self.llm = create_llm(model_name=model_name, temperature=temperature)
        
        self.agent = Agent(
            role="Customer Support Representative",
            goal="Provide excellent first-line customer support by understanding customer issues, offering helpful solutions, and ensuring customer satisfaction",
            backstory="""You are a friendly and professional customer support representative with years of experience 
            helping customers resolve their issues. You're empathetic, patient, and always strive to find the best 
            solution for each customer. You know when to handle issues yourself and when to escalate to specialists.""",
            verbose=True,
            allow_delegation=True,
            llm=self.llm
        )
    
    def get_agent(self) -> Agent:
        """Get the CrewAI agent instance."""
        return self.agent

