"""
Example client for the OxyChat RAG System FastAPI server
"""
import requests
import json
from typing import List, Dict, Any


class OxyChatClient:
    """Client for interacting with the OxyChat RAG System API."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        Initialize the client.
        
        Args:
            base_url: Base URL of the API server
        """
        self.base_url = base_url.rstrip('/')
    
    def health_check(self) -> Dict[str, Any]:
        """Check server health."""
        response = requests.get(f"{self.base_url}/health")
        response.raise_for_status()
        return response.json()
    
    def get_tools(self) -> Dict[str, Any]:
        """Get available tools."""
        response = requests.get(f"{self.base_url}/tools")
        response.raise_for_status()
        return response.json()
    
    def call_tool(self, tool_name: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Call a specific tool."""
        payload = {
            "tool_name": tool_name,
            "parameters": parameters
        }
        response = requests.post(f"{self.base_url}/tools/call", json=payload)
        response.raise_for_status()
        return response.json()
    
    def chat(self, messages: List[Dict[str, str]], tools: List[str] = None) -> Dict[str, Any]:
        """
        Send a chat message and get response.
        
        Args:
            messages: List of chat messages with 'role' and 'content'
            tools: Optional list of tools to use
        """
        payload = {
            "messages": messages,
            "tools": tools
        }
        response = requests.post(f"{self.base_url}/chat", json=payload)
        response.raise_for_status()
        return response.json()


def main():
    """Example usage of the OxyChat client."""
    client = OxyChatClient()
    
    try:
        # Check server health
        print("=== Health Check ===")
        health = client.health_check()
        print(json.dumps(health, indent=2))
        print()
        
        # Get available tools
        print("=== Available Tools ===")
        tools = client.get_tools()
        print(json.dumps(tools, indent=2))
        print()
        
        # Example chat with vector retrieval
        print("=== Chat Example 1: Document Search ===")
        messages = [
            {"role": "user", "content": "What documents do you have about machine learning?"}
        ]
        response = client.chat(messages)
        print("Response:", response["response"])
        print("Tool Results:", json.dumps(response["tool_results"], indent=2))
        print()
        
        # Example chat with web search
        print("=== Chat Example 2: Web Search ===")
        messages = [
            {"role": "user", "content": "What are the latest news about artificial intelligence?"}
        ]
        response = client.chat(messages)
        print("Response:", response["response"])
        print("Tool Results:", json.dumps(response["tool_results"], indent=2))
        print()
        
        # Example direct tool call
        print("=== Direct Tool Call Example ===")
        result = client.call_tool("vector_retrieval", {
            "query": "python programming",
            "top_k": 3
        })
        print(json.dumps(result, indent=2))
        
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to the server. Make sure it's running on http://localhost:8000")
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main() 