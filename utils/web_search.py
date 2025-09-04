"""
Web search functionality using Google Custom Search API
"""
import requests
from typing import List, Dict, Any, Optional
from config import settings
from utils.logger import log


class GoogleSearch:
    """Google Custom Search API wrapper for web search functionality."""
    
    def __init__(self, api_key: Optional[str] = None, cx: Optional[str] = None):
        """
        Initialize the Google Search tool.
        
        Args:
            api_key: Google Custom Search API key
            cx: Google Custom Search Engine ID
        """
        self.api_key = api_key or getattr(settings, 'GOOGLE_API_KEY', None)
        self.cx = cx or getattr(settings, 'GOOGLE_CX', None)
        
        if not self.api_key or not self.cx:
            log.warning("Google Search API credentials not configured")
            log.warning("Set GOOGLE_API_KEY and GOOGLE_CX in your .env file or environment variables")
        else:
            log.info("Google Search API credentials configured")
        
        log.info("Initialized Google Search tool")
    
    def search(self, query: str, max_results: int = 2) -> List[Dict[str, Any]]:
        """
        Search the web using Google Custom Search API.
        
        Args:
            query: Search query
            max_results: Maximum number of results to return
            
        Returns:
            List of search results with title, url, and content
        """
        try:
            if not self.api_key or not self.cx:
                log.warning("Google Search API credentials not configured - returning empty results")
                return []
            
            url = "https://www.googleapis.com/customsearch/v1"
            params = {
                "key": self.api_key,
                "cx": self.cx,
                "q": query,
                "num": max_results
            }
            
            log.info(f"Performing web search for: {query}")
            response = requests.get(url, params=params, timeout=120)
            response.raise_for_status()
            data = response.json()
            
            results = [
                {
                    "title": item.get("title", "No title"),
                    "url": item.get("link", ""),
                    "content": item.get("snippet", "No content")
                } for item in data.get("items", [])
            ]
            
            log.info(f"Web search completed, found {len(results)} results")
            return results
            
        except requests.exceptions.RequestException as e:
            log.error(f"Network error during web search: {e}")
            return []
        except Exception as e:
            log.error(f"Error during web search: {e}")
            return []
    
    def is_configured(self) -> bool:
        """Check if the search tool is properly configured."""
        return bool(self.api_key and self.cx)
    
    def get_config_status(self) -> Dict[str, Any]:
        """Get configuration status for debugging."""
        return {
            "configured": self.is_configured(),
            "api_key_present": bool(self.api_key),
            "cx_present": bool(self.cx),
            "api_key_length": len(self.api_key) if self.api_key else 0,
            "cx_length": len(self.cx) if self.cx else 0
        } 