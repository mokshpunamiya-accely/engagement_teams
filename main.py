
import sys
import os
import json
import logging
from typing import Optional

# Ensure src is in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__))))

from src.ingestion.teams_ingest import TeamsIngestor
from src.processing.ssp_calculator import calculate_passive_signals
from src.processing.scoring import calculate_final_score
from src.agents.ssa_analyzer import SSAAnalyzer

# Configure Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def run_pipeline(target_user_id: Optional[str] = None):
    logger.info("Initializing Engagement Pipeline...")
    
    # 1. Ingestion
    logger.info("Step 1: Ingesting Data from Microsoft Teams...")
    try:
        ingestor = TeamsIngestor()
        all_messages = ingestor.fetch_logs(user_id=target_user_id)
        logger.info(f"Fetched {len(all_messages)} total messages.")
    except Exception as e:
        logger.error(f"Ingestion Failed: {e}")
        return
    
    if not all_messages:
        logger.warning("No messages found. Ensure the user is in an active Team.")
        return

    # If no target user specified, pick the first one found (for demo purposes)
    if not target_user_id:
        valid_msgs = [m for m in all_messages if m.get('user_id')]
        if not valid_msgs:
            logger.warning("No valid user IDs found in messages.")
            return
        target_user_id = valid_msgs[0]['user_id']
        logger.info(f"Auto-selected Target User: {target_user_id}")
    
    # Filter messages for this user
    user_messages = [m for m in all_messages if m.get('user_id') == target_user_id]
    logger.info(f"Analyzing {len(user_messages)} messages for user {target_user_id}...")
    
    # 2. Passive Signals (SSP)
    logger.info("Step 2: Calculating Passive Signals (SSP)...")
    try:
        ssp_metrics = calculate_passive_signals(user_messages)
        logger.info(f"SSP Metrics: {json.dumps(ssp_metrics, indent=2)}")
    except Exception as e:
        logger.error(f"SSP Calculation Failed: {e}")
        return

    # 3. Active Signals (SSA)
    logger.info("Step 3: Calculating Active Signals (SSA) using Azure OpenAI...")
    try:
        analyzer = SSAAnalyzer()
        ssa_metrics = analyzer.analyze(user_messages)
        logger.info(f"SSA Metrics: {json.dumps(ssa_metrics, indent=2)}")
    except Exception as e:
        logger.error(f"SSA Analysis Failed: {e}")
        ssa_metrics = {} 

    # 4. Scoring
    logger.info("Step 4: Calculating Final Engagement Score...")
    final_score = calculate_final_score(ssp_metrics, ssa_metrics)
    
    print("\n" + "="*40)
    print(f"📊 ENGAGEMENT REPORT FOR: {target_user_id}")
    print("="*40)
    print(f"🔹 Passive Signals (Activity):")
    for k, v in ssp_metrics.items():
        print(f"   - {k.replace('_', ' ').title()}: {v}")
    
    print(f"\n🧠 Active Signals (Mindset):")
    if ssa_metrics:
        for k, v in ssa_metrics.items():
            print(f"   - {k.replace('_', ' ').title()}: {v}")
    else:
        print("   - (Data Unavailable - Check Logs)")
        
    print("-" * 40)
    print(f"⭐ FINAL ENGAGEMENT SCORE: {final_score}")
    print("=" * 40 + "\n")

if __name__ == "__main__":
    # Optional: accept user_id argument
    import argparse
    parser = argparse.ArgumentParser(description="Run Engagement Pipeline")
    parser.add_argument("--user", help="Target User ID (optional)", default=None)
    args = parser.parse_args()
    
    run_pipeline(args.user)
