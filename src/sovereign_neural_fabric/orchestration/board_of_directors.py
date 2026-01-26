"""
Board of Directors Orchestration Pattern using LangGraph
Coordinates multiple specialized agents for complex decision-making
"""

from typing import Dict, Any, List
from langgraph.graph import StateGraph, END
from langchain.schema import HumanMessage, AIMessage

from sovereign_neural_fabric.agents.legal_enforcer import LegalEnforcerAgent
from sovereign_neural_fabric.core.logging import get_logger, audit_log
from sovereign_neural_fabric.core.types import AgentState, ComplianceResult
from sovereign_neural_fabric.core.errors import AgentExecutionError

logger = get_logger(__name__)


class BoardOfDirectors:
    """
    Board of Directors Pattern using LangGraph
    
    Orchestrates multiple specialized agents:
    - Legal Enforcer: Legal compliance and multi-hop reasoning
    - (Future agents can be added: Wealth Optimizer, Risk Sentinel, etc.)
    
    Workflow:
    1. Analyze query and route to appropriate agent(s)
    2. Execute agent workflows
    3. Aggregate results
    4. Make final decision with confidence scoring
    """
    
    def __init__(self):
        self.legal_enforcer = LegalEnforcerAgent()
        
        # Build the workflow graph
        self.graph = self._build_graph()
        
        logger.info("Board of Directors orchestration initialized")
    
    def _build_graph(self) -> StateGraph:
        """
        Build the LangGraph workflow
        
        Returns:
            StateGraph for agent orchestration
        """
        # Create workflow
        workflow = StateGraph(AgentState)
        
        # Add nodes for each agent
        workflow.add_node("legal_enforcer", self._execute_legal_enforcer)
        workflow.add_node("aggregator", self._aggregate_results)
        workflow.add_node("decision", self._make_decision)
        
        # Define the flow
        workflow.set_entry_point("legal_enforcer")
        
        workflow.add_edge("legal_enforcer", "aggregator")
        workflow.add_edge("aggregator", "decision")
        workflow.add_edge("decision", END)
        
        return workflow.compile()
    
    async def _execute_legal_enforcer(self, state: AgentState) -> AgentState:
        """
        Execute Legal Enforcer agent
        
        Args:
            state: Current agent state
        
        Returns:
            Updated state with legal analysis
        """
        logger.info("Executing Legal Enforcer agent")
        
        try:
            updated_state = await self.legal_enforcer.process(state)
            
            # Add message to state
            if updated_state.result:
                updated_state.messages.append({
                    "agent": "legal_enforcer",
                    "result": updated_state.result.dict(),
                    "timestamp": updated_state.result.analyzed_at.isoformat()
                })
            
            return updated_state
        
        except Exception as e:
            logger.error(f"Legal Enforcer failed: {e}")
            state.error = str(e)
            return state
    
    async def _aggregate_results(self, state: AgentState) -> AgentState:
        """
        Aggregate results from all agents
        
        Args:
            state: Current agent state
        
        Returns:
            State with aggregated results
        """
        logger.info("Aggregating agent results")
        
        # In this implementation, we only have legal_enforcer
        # Future: aggregate from multiple agents and calculate consensus
        
        if state.result:
            state.context["aggregated_confidence"] = state.result.confidence_score
            state.context["agent_count"] = 1
        
        audit_log(
            user="BOARD_OF_DIRECTORS",
            action="AGGREGATE_RESULTS",
            details=f"Aggregated results from {len(state.messages)} agents"
        )
        
        return state
    
    async def _make_decision(self, state: AgentState) -> AgentState:
        """
        Make final decision based on aggregated results
        
        Args:
            state: Current agent state
        
        Returns:
            State with final decision
        """
        logger.info("Making final decision")
        
        if state.result:
            # Log the final decision
            audit_log(
                user="BOARD_OF_DIRECTORS",
                action="FINAL_DECISION",
                details=f"Status: {state.result.status}, Confidence: {state.result.confidence_score:.2%}",
                query_id=state.result.query_id
            )
            
            state.context["final_decision"] = {
                "status": state.result.status.value,
                "confidence": state.result.confidence_score,
                "requires_human_review": state.result.requires_human_review
            }
        
        return state
    
    async def execute_query(
        self,
        query: str,
        context: Dict[str, Any] = None
    ) -> ComplianceResult:
        """
        Execute a compliance query through the Board of Directors
        
        Args:
            query: Compliance question
            context: Additional context
        
        Returns:
            ComplianceResult from the board's analysis
        
        Raises:
            AgentExecutionError: If execution fails
        """
        logger.info(f"Board executing query: {query}")
        
        # Initialize state
        initial_state = AgentState(
            messages=[],
            query=query,
            context=context or {},
            result=None,
            error=None
        )
        
        # Add query ID if not provided
        if "query_id" not in initial_state.context:
            from uuid import uuid4
            initial_state.context["query_id"] = str(uuid4())
        
        try:
            # Execute the graph
            final_state = await self.graph.ainvoke(initial_state)
            
            if final_state.error:
                raise AgentExecutionError(
                    agent_name="BoardOfDirectors",
                    message=final_state.error
                )
            
            if not final_state.result:
                raise AgentExecutionError(
                    agent_name="BoardOfDirectors",
                    message="No result generated"
                )
            
            logger.info("Board decision complete")
            return final_state.result
        
        except Exception as e:
            logger.error(f"Board execution failed: {e}")
            raise AgentExecutionError(
                agent_name="BoardOfDirectors",
                message=str(e)
            )
    
    def close(self):
        """Clean up resources"""
        if hasattr(self.legal_enforcer, 'close'):
            self.legal_enforcer.close()
        logger.info("Board of Directors closed")
