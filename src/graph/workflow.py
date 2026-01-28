from langgraph.graph import StateGraph, END
from typing import Dict, Any

from .state import PipelineState
from ..ingestion.teams_ingest import TeamsIngestor
from ..processing.ssp_calculator import calculate_passive_signals
from ..processing.scoring import calculate_final_score
from ..agents.ssa_analyzer import SSAAnalyzer

# Node Implementations

def ingest_node(state: PipelineState) -> Dict[str, Any]:
    """
    Node to fetch raw logs for the user.
    """
    user_id = state["user_id"]
    ingestor = TeamsIngestor()
    # Fetch logs (last 7 days by default in mock)
    messages = ingestor.fetch_logs(user_id)
    return {"raw_messages": messages}

def ssp_node(state: PipelineState) -> Dict[str, Any]:
    """
    Node to calculate Passive Signals (SSP).
    """
    messages = state.get("raw_messages", [])
    ssp_metrics = calculate_passive_signals(messages)
    return {"ssp_metrics": ssp_metrics}

def ssa_node(state: PipelineState) -> Dict[str, Any]:
    """
    Node to derive Active Signals (SSA) using LLM.
    """
    messages = state.get("raw_messages", [])
    analyzer = SSAAnalyzer()
    ssa_metrics = analyzer.analyze(messages)
    return {"ssa_metrics": ssa_metrics}

def scoring_node(state: PipelineState) -> Dict[str, Any]:
    """
    Node to calculate the final score.
    """
    ssp = state.get("ssp_metrics", {})
    ssa = state.get("ssa_metrics", {})
    final_score = calculate_final_score(ssp, ssa)
    return {"final_score": final_score}

# Graph Definition

def create_engagement_graph():
    """
    Builds the LangGraph workflow.
    """
    workflow = StateGraph(PipelineState)

    # Add Nodes
    workflow.add_node("ingest_node", ingest_node)
    workflow.add_node("ssp_node", ssp_node)
    workflow.add_node("ssa_node", ssa_node)
    workflow.add_node("scoring_node", scoring_node)

    # Define Edges
    # Flow: Ingest -> SSP -> SSA -> Scoring -> End
    # Note: Sequential execution chosen for robustness. 
    # Parallel execution of SSP/SSA is possible but requires a join mechanism or separate branches converging.
    
    workflow.set_entry_point("ingest_node")
    workflow.add_edge("ingest_node", "ssp_node")
    workflow.add_edge("ssp_node", "ssa_node")
    workflow.add_edge("ssa_node", "scoring_node")
    workflow.add_edge("scoring_node", END)

    # Compile
    app = workflow.compile()
    return app
