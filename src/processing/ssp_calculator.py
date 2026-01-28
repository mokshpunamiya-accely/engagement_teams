from typing import List, Dict, Any
import statistics

def calculate_passive_signals(messages: List[Dict[str, Any]]) -> Dict[str, float]:
    """
    Calculate passive signals from raw messages including:
    - Collaboration Intensity (message count)
    - Responsiveness (mock median reply time)
    - Initiative (thread count)
    """
    
    if not messages:
        return {
            "collaboration_intensity": 0.0,
            "responsiveness": 0.0,
            "initiative": 0.0,
            "recognition": 0.0,
            "consistency": 0.0
        }

    # 1. Collaboration Intensity: Simple count of messages sent by the user
    collaboration_intensity = float(len(messages))

    # 2. Responsiveness: Mock calculation (Median Reply Time)
    responsiveness = 30.0 # e.g., 30 minutes

    # 3. Initiative: Count of new threads started (vs replies)
    thread_starts = sum(1 for m in messages if m.get("type") == "message")
    initiative = float(thread_starts)

    # 4. Recognition & Pro-Social: Count of 'thank', 'great', 'good job' in text
    # In a real app, this would also sum reactions receipt count
    pro_social_keywords = ["thank", "great work", "good job", "appreciate", "kudos", "well done"]
    recognition_count = sum(1 for m in messages if any(k in m.get("text", "").lower() for k in pro_social_keywords))
    recognition = float(recognition_count)

    # 5. Consistency: Measure of activity variance
    # For this mock, we'll calculate the standard deviation of message gaps
    # Lower std_dev roughly implies more consistent activity (regular intervals)
    # We will just return a raw variance score for now
    if len(messages) > 1:
        # Sort by timestamp
        try:
            from datetime import datetime
            timestamps = sorted([datetime.fromisoformat(m["timestamp"]) for m in messages])
            gaps = [(timestamps[i+1] - timestamps[i]).total_seconds() / 3600.0 for i in range(len(timestamps)-1)]
            consistency_variance = statistics.stdev(gaps) if len(gaps) > 1 else 0.0
        except Exception:
            consistency_variance = 0.0
    else:
        consistency_variance = 0.0

    return {
        "collaboration_intensity": collaboration_intensity,
        "responsiveness": responsiveness,
        "initiative": initiative,
        "recognition": recognition,
        "consistency": consistency_variance
    }
