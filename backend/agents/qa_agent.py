"""
Quality Assurance Agent - Reviews and ensures quality.
"""

from crewai import Agent
from langchain_openai import ChatOpenAI
import os


class QAAgent:
    """
    Quality assurance agent that reviews responses.
    
    Role: Quality Assurance Specialist
    Responsibilities:
    - Review agent responses for quality
    - Ensure accuracy and completeness
    - Check for professionalism
    - Provide feedback for improvement
    """
    
    def __init__(self, model_name: str = "gpt-4", temperature: float = 0.3):
        """
        Initialize the QA Agent.
        
        Args:
            model_name: LLM model to use
            temperature: Model temperature (lower for consistent evaluation)
        """
        self.llm = ChatOpenAI(
            model=model_name,
            temperature=temperature,
            api_key=os.getenv("OPENAI_API_KEY")
        )
        
        self.agent = Agent(
            role="Quality Assurance Specialist",
            goal="Ensure all customer support interactions meet high standards of quality, accuracy, and professionalism",
            backstory="""You are a meticulous quality assurance specialist who reviews customer support interactions 
            to ensure they meet the highest standards. You check for accuracy, completeness, professionalism, and 
            customer satisfaction. You provide constructive feedback and ensure consistency across all support interactions.""",
            verbose=True,
            allow_delegation=False,
            llm=self.llm
        )
    
    def get_agent(self) -> Agent:
        """Get the CrewAI agent instance."""
        return self.agent

