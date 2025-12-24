"""
Crew Manager - Orchestrates the multi-agent crew.
"""

from typing import Any, Dict, Optional

from crewai import Crew, Process
from crewai.task import Task

from .escalation_agent import EscalationAgent
from .qa_agent import QAAgent
from .support_agent import SupportAgent
from .technical_agent import TechnicalAgent


class CrewManager:
    """
    Manages the CrewAI crew of agents for customer support.
    
    Coordinates multiple agents to handle customer inquiries:
    - Support Agent: First response
    - Technical Agent: Complex technical issues
    - Escalation Agent: High-priority issues
    - QA Agent: Quality review
    """
    
    def __init__(
        self,
        model_name: str = "gpt-4",
        use_qa: bool = True
    ):
        """
        Initialize the Crew Manager.
        
        Args:
            model_name: LLM model to use
            use_qa: Whether to include QA agent in the crew
        """
        self.model_name = model_name
        self.use_qa = use_qa
        
        # Initialize agents
        self.support_agent = SupportAgent(model_name=model_name)
        self.technical_agent = TechnicalAgent(model_name=model_name)
        self.escalation_agent = EscalationAgent(model_name=model_name)
        
        if use_qa:
            self.qa_agent = QAAgent(model_name=model_name)
    
    def process_inquiry(
        self,
        customer_message: str,
        context: Optional[Dict[str, Any]] = None,
        priority: str = "medium"
    ) -> Dict[str, Any]:
        """
        Process a customer inquiry using the appropriate agent(s).
        
        Args:
            customer_message: The customer's message
            context: Additional context (ticket history, customer info, etc.)
            priority: Issue priority (low, medium, high, urgent)
            
        Returns:
            Dictionary with response and metadata
        """
        # Determine which agent(s) to use based on priority and context
        if priority in ["high", "urgent"]:
            return self._handle_escalated_inquiry(customer_message, context)
        else:
            return self._handle_standard_inquiry(customer_message, context)
    
    def _handle_standard_inquiry(
        self,
        customer_message: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Handle a standard customer inquiry."""
        # Create task for support agent
        task_description = f"""Customer inquiry: {customer_message}
        
        Context: {context or "No additional context"}
        
        Please provide a helpful, professional response. If this is a technical issue that requires 
        specialized knowledge, note that it should be escalated to the technical specialist."""
        
        task = Task(
            description=task_description,
            agent=self.support_agent.get_agent(),
            expected_output="A helpful, professional response to the customer inquiry"
        )
        
        # Create crew
        agents = [self.support_agent.get_agent()]
        if self.use_qa:
            agents.append(self.qa_agent.get_agent())
        
        crew = Crew(
            agents=agents,
            tasks=[task],
            process=Process.sequential,
            verbose=True
        )
        
        # Execute
        result = crew.kickoff()
        
        return {
            "response": str(result),
            "agent": "support_agent",
            "agents_used": ["support_agent"] + (["qa_agent"] if self.use_qa else [])
        }
    
    def _handle_escalated_inquiry(
        self,
        customer_message: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Handle an escalated customer inquiry."""
        # Create tasks for multiple agents
        support_task = Task(
            description=f"Initial assessment of escalated issue: {customer_message}",
            agent=self.support_agent.get_agent(),
            expected_output="Initial assessment and context"
        )
        
        technical_task = Task(
            description=f"Technical analysis of: {customer_message}. Context: {context}",
            agent=self.technical_agent.get_agent(),
            expected_output="Technical diagnosis and solution"
        )
        
        escalation_task = Task(
            description=f"Review and coordinate resolution for escalated issue: {customer_message}",
            agent=self.escalation_agent.get_agent(),
            expected_output="Final response and resolution plan"
        )
        
        # Create crew with all agents
        agents = [
            self.support_agent.get_agent(),
            self.technical_agent.get_agent(),
            self.escalation_agent.get_agent()
        ]
        
        if self.use_qa:
            agents.append(self.qa_agent.get_agent())
        
        crew = Crew(
            agents=agents,
            tasks=[support_task, technical_task, escalation_task],
            process=Process.sequential,
            verbose=True
        )
        
        # Execute
        result = crew.kickoff()
        
        return {
            "response": str(result),
            "agent": "escalation_agent",
            "agents_used": ["support_agent", "technical_agent", "escalation_agent"] + (["qa_agent"] if self.use_qa else [])
        }
    
    def get_agent_response(
        self,
        customer_message: str,
        agent_type: str = "auto",
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Get a response from a specific agent or auto-select.
        
        Args:
            customer_message: Customer's message
            agent_type: "auto", "support", "technical", "escalation"
            context: Additional context
            
        Returns:
            Agent response string
        """
        if agent_type == "support":
            task = Task(
                description=customer_message,
                agent=self.support_agent.get_agent(),
                expected_output="Response to customer"
            )
            crew = Crew(
                agents=[self.support_agent.get_agent()],
                tasks=[task],
                process=Process.sequential
            )
            return str(crew.kickoff())
        
        elif agent_type == "technical":
            task = Task(
                description=customer_message,
                agent=self.technical_agent.get_agent(),
                expected_output="Technical response"
            )
            crew = Crew(
                agents=[self.technical_agent.get_agent()],
                tasks=[task],
                process=Process.sequential
            )
            return str(crew.kickoff())
        
        elif agent_type == "escalation":
            return self._handle_escalated_inquiry(customer_message, context)["response"]
        
        else:  # auto
            # Simple heuristic: check for technical keywords
            technical_keywords = ["error", "bug", "crash", "install", "configure", "api", "database", "server"]
            if any(keyword in customer_message.lower() for keyword in technical_keywords):
                priority = "high"
            else:
                priority = "medium"
            
            result = self.process_inquiry(customer_message, context, priority)
            return result["response"]

