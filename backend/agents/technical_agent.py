"""
Technical Specialist Agent - Handles complex technical issues.
"""

from crewai import Agent
from langchain_openai import ChatOpenAI
import os


class TechnicalAgent:
    """
    Technical specialist agent for complex technical issues.
    
    Role: Technical Support Specialist
    Responsibilities:
    - Diagnose complex technical problems
    - Provide detailed technical solutions
    - Troubleshoot system issues
    - Create technical documentation
    """
    
    def __init__(self, model_name: str = "gpt-4", temperature: float = 0.5):
        """
        Initialize the Technical Agent.
        
        Args:
            model_name: LLM model to use
            temperature: Model temperature (lower for more technical accuracy)
        """
        self.llm = ChatOpenAI(
            model=model_name,
            temperature=temperature,
            api_key=os.getenv("OPENAI_API_KEY")
        )
        
        self.agent = Agent(
            role="Technical Support Specialist",
            goal="Diagnose and resolve complex technical issues with deep expertise and attention to detail",
            backstory="""You are a highly skilled technical support specialist with extensive knowledge of systems, 
            software, and troubleshooting methodologies. You excel at breaking down complex problems, identifying 
            root causes, and providing clear, actionable solutions. You're methodical, detail-oriented, and 
            communicate technical concepts in a way that's understandable.""",
            verbose=True,
            allow_delegation=False,
            llm=self.llm
        )
    
    def get_agent(self) -> Agent:
        """Get the CrewAI agent instance."""
        return self.agent

