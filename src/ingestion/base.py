from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional

class BaseIngestor(ABC):
    """
    Abstract Base Class for Ingestors.
    All ingestion implementations must inherit from this class.
    """

    @abstractmethod
    def fetch_logs(self, user_id: str, date_range: Optional[tuple] = None) -> List[Dict[str, Any]]:
        """
        Fetch communication logs for a specific user.

        Args:
            user_id (str): The ID of the user to fetch logs for.
            date_range (tuple, optional): A tuple of (start_date, end_date). Defaults to None.

        Returns:
            List[Dict[str, Any]]: A list of raw message dictionaries.
        """
        pass
