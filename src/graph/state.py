from typing import TypedDict, List, Dict, Any

class PipelineState(TypedDict):
    """
    Represents the state of the engagement pipeline graph.
    """
    user_id: str
    raw_messages: List[Dict[str, Any]]
    ssp_metrics: Dict[str, float]  # Passive signals
    ssa_metrics: Dict[str, float]  # Active signals
    final_score: float
