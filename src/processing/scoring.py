from typing import Dict

def calculate_final_score(ssp_metrics: Dict[str, float], ssa_metrics: Dict[str, float]) -> float:
    """
    Calculate the final productivity score based on passive and active signals.
    Normalizes inputs and applies weights.
    """
    
    # Weight configuration
    """
    Calculate the final productivity score based on granular Passive (SSP) and Active (SSA) weights.
    Total Weight = 100%.
    """
    
    # Granular Weights Configuration
    WEIGHTS = {
        # SSP (60% Total)
        "ssp_collaboration_intensity": 0.15,
        "ssp_responsiveness": 0.15,
        "ssp_initiative": 0.10,
        "ssp_recognition": 0.10,
        "ssp_consistency": 0.10,
        
        # SSA (40% Total)
        "ssa_goal_clarity": 0.15,
        "ssa_progress_momentum": 0.10,
        "ssa_blockers": 0.075,
        "ssa_emotional_tone": 0.05,
        "ssa_confidence": 0.025
    }
    
    # --- SSP Normalization (Mock Thresholds) ---
    # Collaboration Intensity: Max expected ~50 msgs/week
    raw_intensity = ssp_metrics.get("collaboration_intensity", 0)
    norm_intensity = min(raw_intensity / 50.0, 1.0)

    # Responsiveness: Lower is better. Target < 10 mins (1.0). > 60 mins (0.0)
    raw_resp = ssp_metrics.get("responsiveness", 60.0)
    norm_responsiveness = max(0.0, min(1.0, 1.0 - ((raw_resp - 10) / 50.0)))

    # Initiative: Max expected ~20 threads
    raw_initiative = ssp_metrics.get("initiative", 0)
    norm_initiative = min(raw_initiative / 20.0, 1.0)
    
    # Recognition: Max expected ~5 events
    raw_recognition = ssp_metrics.get("recognition", 0)
    norm_recognition = min(raw_recognition / 5.0, 1.0)

    # Consistency (Variance): Lower is better. 
    # Mock assumption: Variance of <2.0 hours is great (1.0), >10.0 hours is erratic (0.0)
    raw_consistency = ssp_metrics.get("consistency", 10.0)
    if raw_consistency == 0.0:
        # If no messages or perfectly consistent (unlikely), treat as neutral or good depending on context
        # For mock, let's say 0.5 default if not calculated, or 1.0 if perfectly aligned
        norm_consistency = 0.5 
    else:
        norm_consistency = max(0.0, min(1.0, 1.0 - ((raw_consistency - 2.0) / 8.0)))

    # --- Active Signals (SSA) ---
    # Already 0.0-1.0 from LLM
    norm_goal = ssa_metrics.get("goal_clarity", 0.0)
    norm_progress = ssa_metrics.get("progress_momentum", 0.0)
    norm_blockers = ssa_metrics.get("blockers", 0.0) # High score = FEW blockers
    norm_emotional = ssa_metrics.get("emotional_tone", 0.0)
    norm_confidence = ssa_metrics.get("confidence", 0.0)

    # --- Final Calculation ---
    final_score = (
        (norm_intensity * WEIGHTS["ssp_collaboration_intensity"]) +
        (norm_responsiveness * WEIGHTS["ssp_responsiveness"]) +
        (norm_initiative * WEIGHTS["ssp_initiative"]) +
        (norm_recognition * WEIGHTS["ssp_recognition"]) +
        (norm_consistency * WEIGHTS["ssp_consistency"]) +
        (norm_goal * WEIGHTS["ssa_goal_clarity"]) +
        (norm_progress * WEIGHTS["ssa_progress_momentum"]) +
        (norm_blockers * WEIGHTS["ssa_blockers"]) +
        (norm_emotional * WEIGHTS["ssa_emotional_tone"]) +
        (norm_confidence * WEIGHTS["ssa_confidence"])
    )
    
    return round(final_score, 4)
