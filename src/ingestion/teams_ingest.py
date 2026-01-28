from typing import List, Dict, Any, Optional
from datetime import datetime
import os
import requests
import msal
import logging
from dotenv import load_dotenv
from .base import BaseIngestor

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class TeamsIngestor(BaseIngestor):
    """
    Microsoft Teams implementation of the data ingestor using MS Graph API.
    """

    def __init__(self):
        load_dotenv()
        self.client_id = os.getenv("AZURE_CLIENT_ID")
        self.client_secret = os.getenv("AZURE_CLIENT_SECRET")
        self.tenant_id = os.getenv("AZURE_TENANT_ID")
        
        # Validations
        if not all([self.client_id, self.client_secret, self.tenant_id]):
            logger.warning("Azure credentials missing in .env. Mock data might be used or errors will occur.")

        self.authority = f"https://login.microsoftonline.com/{self.tenant_id}"
        self.scopes = ["https://graph.microsoft.com/.default"]
        self.access_token = None
        self.app = None
        
        if self.client_id and self.client_secret:
             self.app = msal.ConfidentialClientApplication(
                self.client_id,
                authority=self.authority,
                client_credential=self.client_secret
            )

    def _get_access_token(self) -> Optional[str]:
        if self.access_token:
            return self.access_token
        
        if not self.app:
            return None
            
        result = self.app.acquire_token_for_client(scopes=self.scopes)
        if "access_token" in result:
            self.access_token = result["access_token"]
            return self.access_token
        else:
            logger.error(f"Failed to acquire token: {result.get('error')}")
            return None

    def _get_headers(self) -> Dict[str, str]:
        token = self._get_access_token()
        if not token:
             raise Exception("No valid access token available.")
        return {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

    def fetch_logs(self, user_id: str, date_range: Optional[tuple] = None) -> List[Dict[str, Any]]:
        """
        Fetch Teams logs. 
        Note: Currently fetches RECENT messages from ALL joined teams.
        Filtering by user_id happens post-fetch or here if possible.
        """
        logger.info(f"Fetching Teams logs for user: {user_id}")
        
        if not self.app:
            logger.error("No Azure credentials configured. Returning empty list.")
            return []

        try:
            # 1. Get Joined Teams
            teams_url = "https://graph.microsoft.com/v1.0/groups?$filter=resourceProvisioningOptions/Any(x:x eq 'Team')"
            resp = requests.get(teams_url, headers=self._get_headers())
            if resp.status_code != 200:
                logger.error(f"Error fetching teams: {resp.text}")
                return []
            
            teams = resp.json().get('value', [])
            all_messages = []
            
            # Limit traversal for performance in this demo
            max_teams = 5 
            
            for team in teams[:max_teams]:
                team_id = team['id']
                # Get Channels
                ch_url = f"https://graph.microsoft.com/v1.0/teams/{team_id}/channels"
                ch_resp = requests.get(ch_url, headers=self._get_headers())
                if ch_resp.status_code != 200: 
                    continue
                    
                channels = ch_resp.json().get('value', [])
                for channel in channels:
                    channel_id = channel['id']
                    
                    # Get Messages
                    msg_url = f"https://graph.microsoft.com/v1.0/teams/{team_id}/channels/{channel_id}/messages"
                    # Top 20 messages per channel
                    msg_resp = requests.get(msg_url, headers=self._get_headers(), params={"$top": 20})
                    
                    if msg_resp.status_code == 200:
                        raw_msgs = msg_resp.json().get('value', [])
                        
                        for m in raw_msgs:
                            # Parse to schema expected by ssp_calculator
                            try:
                                msg_type = m.get('messageType', 'message')
                                content = m.get('body', {}).get('content', "")
                                sender_id = m.get('from', {}).get('user', {}).get('id')
                                
                                # Optional: Filter by user_id if we strictly only want their messages
                                # For "Engagement" we might want context, but let's filter strict to match "logs for user"
                                if user_id and sender_id != user_id:
                                    continue
                                    
                                parsed_msg = {
                                    "id": m.get('id'),
                                    "text": content,
                                    "timestamp": m.get('createdDateTime'),
                                    "type": msg_type,
                                    "user_id": sender_id,
                                    "channel_id": channel_id
                                }
                                all_messages.append(parsed_msg)
                            except Exception as e:
                                continue
                                
            logger.info(f"Fetched {len(all_messages)} relevant messages for {user_id}")
            return all_messages

        except Exception as e:
            logger.error(f"Error in fetch_logs: {e}")
            return []
