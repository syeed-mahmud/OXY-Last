"""
Tool management for the RAG system with vector retrieval and web search capabilities
"""
from typing import List, Dict, Any, Optional
from enum import Enum

from core.rag_pipeline import RAGPipeline
from utils.web_search import GoogleSearch
from utils.logger import log


class ToolType(Enum):
    """Available tool types."""
    VECTOR_RETRIEVAL = "vector_retrieval"
    WEB_SEARCH = "web_search"


class ToolManager:
    """Manages tool calling for vector retrieval and web search."""
    
    def __init__(self):
        """Initialize the tool manager."""
        self.rag_pipeline = RAGPipeline()
        self.web_search = GoogleSearch()
        
        log.info("Initialized tool manager")
    
    def get_available_tools(self) -> List[Dict[str, Any]]:
        """Get list of available tools with their descriptions."""
        tools = [
            {
                "name": "vector_retrieval",
                "description": "Search and retrieve relevant documents from the vector database",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "The search query to find relevant documents"
                        },
                        "top_k": {
                            "type": "integer",
                            "description": "Number of top results to return (default: 5)",
                            "default": 5
                        }
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "web_search",
                "description": "Search the web for current information using Google Custom Search",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "The search query to find web information"
                        },
                        "max_results": {
                            "type": "integer",
                            "description": "Maximum number of results to return (default: 2)",
                            "default": 2
                        }
                    },
                    "required": ["query"]
                }
            }
        ]
        return tools
    
    def call_tool(self, tool_name: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Call a specific tool with given parameters.
        
        Args:
            tool_name: Name of the tool to call
            parameters: Parameters for the tool
            
        Returns:
            Tool execution result
        """
        try:
            log.info(f"Calling tool: {tool_name} with parameters: {parameters}")
            
            if tool_name == "vector_retrieval":
                return self._call_vector_retrieval(parameters)
            elif tool_name == "web_search":
                return self._call_web_search(parameters)
            else:
                raise ValueError(f"Unknown tool: {tool_name}")
                
        except Exception as e:
            log.error(f"Error calling tool {tool_name}: {e}")
            raise
    
    def _call_vector_retrieval(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Call the vector retrieval tool."""
        query = parameters.get("query")
        top_k = parameters.get("top_k", 5)
        
        if not query:
            raise ValueError("Query parameter is required for vector retrieval")
        
        # Search vector database
        results = self.rag_pipeline.query(query, top_k)
        
        return {
            "tool": "vector_retrieval",
            "query": query,
            "results": results,
            "count": len(results)
        }
    
    def _call_web_search(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Call the web search tool."""
        query = parameters.get("query")
        max_results = parameters.get("max_results", 2)
        
        if not query:
            raise ValueError("Query parameter is required for web search")
        
        if not self.web_search.is_configured():
            return {
                "tool": "web_search",
                "query": query,
                "error": "Web search not configured - missing API credentials",
                "results": []
            }
        
        # Perform web search
        results = self.web_search.search(query, max_results)
        
        return {
            "tool": "web_search",
            "query": query,
            "results": results,
            "count": len(results)
        }
    
    def get_tool_status(self) -> Dict[str, Any]:
        """Get status of all tools."""
        return {
            "vector_retrieval": {
                "available": True,
                "status": "ready"
            },
            "web_search": {
                "available": self.web_search.is_configured(),
                "status": "ready" if self.web_search.is_configured() else "not_configured"
            }
        } 