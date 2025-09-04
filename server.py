"""
FastAPI server for the RAG-based Intelligent QA System with tool calling
"""
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import uvicorn
from datetime import datetime
from core.tool_manager import ToolManager
from core.llm import LLMManager
from config import settings, create_directories
from utils.logger import log


# Pydantic models for API
class ChatMessage(BaseModel):
    """Chat message model."""
    role: str = Field(..., description="Role of the message sender (user, assistant, system)")
    content: str = Field(..., description="Content of the message")


class ToolCall(BaseModel):
    """Tool call model."""
    tool_name: str = Field(..., description="Name of the tool to call")
    parameters: Dict[str, Any] = Field(..., description="Parameters for the tool")


class ChatRequest(BaseModel):
    """Chat request model."""
    messages: List[ChatMessage] = Field(..., description="List of chat messages")
    tools: Optional[List[str]] = Field(default=None, description="List of tools to use")


class ChatResponse(BaseModel):
    """Chat response model."""
    response: str = Field(..., description="Final response to the user")
    sources: List[Dict[str, Any]] = Field(default=[], description="Source documents used in the response")
    tools_used: List[str] = Field(default=[], description="List of tools that were used")
    tool_results: List[Dict[str, Any]] = Field(default=[], description="Raw results from tool calls")
    timestamp: datetime = Field(default_factory=datetime.now)


class ToolResponse(BaseModel):
    """Tool response model."""
    tool_name: str = Field(..., description="Name of the tool")
    result: Dict[str, Any] = Field(..., description="Result from the tool call")


# Initialize FastAPI app
app = FastAPI(
    title="OxyChat RAG System",
    description="RAG-based Intelligent QA System with tool calling capabilities",
    version="1.0.0"
)

# Initialize managers
tool_manager = None
llm_manager = None


@app.on_event("startup")
async def startup_event():
    """Initialize the application on startup."""
    global tool_manager, llm_manager
    
    # Create necessary directories
    create_directories()
    
    # Initialize managers
    tool_manager = ToolManager()
    llm_manager = LLMManager()
    
    log.info("FastAPI server started successfully")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "OxyChat RAG System",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now(),
        "tools": tool_manager.get_tool_status() if tool_manager else {},
        "llm": llm_manager.get_model_info() if llm_manager else {}
    }


@app.get("/tools")
async def get_tools():
    """Get available tools."""
    if not tool_manager:
        raise HTTPException(status_code=503, detail="Tool manager not initialized")
    
    return {
        "tools": tool_manager.get_available_tools(),
        "status": tool_manager.get_tool_status()
    }


@app.post("/tools/call")
async def call_tool(tool_call: ToolCall):
    """Call a specific tool."""
    if not tool_manager:
        raise HTTPException(status_code=503, detail="Tool manager not initialized")
    
    try:
        result = tool_manager.call_tool(tool_call.tool_name, tool_call.parameters)
        return ToolResponse(tool_name=tool_call.tool_name, result=result)
    except Exception as e:
        log.error(f"Error calling tool {tool_call.tool_name}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat")
async def chat(request: ChatRequest):
    """
    Main chat endpoint implementing the workflow:
    user prompt -> chat model 1 -> tool calling and retrieval -> model 2 -> user
    """
    if not tool_manager or not llm_manager:
        raise HTTPException(status_code=503, detail="Managers not initialized")
    
    try:
        # Extract user message (assuming last message is from user)
        user_message = None
        for message in reversed(request.messages):
            if message.role == "user":
                user_message = message.content
                break
        
        if not user_message:
            raise HTTPException(status_code=400, detail="No user message found")
        
        log.info(f"Processing chat request: {user_message}")
        
        # Step 1: Chat Model 1 - Analyze user prompt and determine tool calls
        available_tools = tool_manager.get_available_tools()
        
        # Filter available tools based on user selection
        if request.tools:
            available_tools = [tool for tool in available_tools if tool["name"] in request.tools]
            log.info(f"User selected tools: {request.tools}")
        else:
            log.info("No tools specified by user, using all available tools")
        
        log.info(f"Available tools after filtering: {[tool['name'] for tool in available_tools]}")
        
        tool_calls = llm_manager.analyze_user_prompt(user_message, available_tools, request.messages)
        log.info(f"LLM decided to call tools: {[call['tool_name'] for call in tool_calls]}")
        
        # Step 2: Tool calling and retrieval with result aggregation
        tool_results = []
        aggregated_results = {"vector_retrieval": [], "web_search": []}
        
        for tool_call in tool_calls:
            try:
                result = tool_manager.call_tool(tool_call["tool_name"], tool_call["parameters"])
                tool_results.append(result)
                
                # Aggregate results by tool type
                tool_name = tool_call["tool_name"]
                if tool_name in aggregated_results and result.get("results"):
                    aggregated_results[tool_name].extend(result["results"])
                    
            except Exception as e:
                log.error(f"Error calling tool {tool_call['tool_name']}: {e}")
                tool_results.append({
                    "tool": tool_call["tool_name"],
                    "error": str(e),
                    "results": []
                })
        
        # Create final aggregated results for LLM processing
        final_tool_results = []
        for tool_name, results in aggregated_results.items():
            if results:  # Only include tools that returned results
                # Remove duplicates while preserving order and score information
                unique_results = []
                seen_content = set()
                
                for result in results:
                    if tool_name == "vector_retrieval":
                        # Use document content for deduplication
                        content_key = result.get("document", "")[:100].strip().lower()
                        if content_key and content_key not in seen_content:
                            seen_content.add(content_key)
                            unique_results.append(result)
                    else:
                        # For web search, use title or URL for deduplication
                        content_key = result.get("title", result.get("url", ""))[:100].strip().lower()
                        if content_key and content_key not in seen_content:
                            seen_content.add(content_key)
                            unique_results.append(result)
                
                # Sort by relevance score if available
                if tool_name == "vector_retrieval":
                    unique_results.sort(key=lambda x: x.get("score", 0), reverse=True)
                
                # Limit results to prevent overwhelming the LLM
                max_results = 8 if tool_name == "vector_retrieval" else 5
                unique_results = unique_results[:max_results]
                
                final_tool_results.append({
                    "tool": tool_name,
                    "results": unique_results,
                    "count": len(unique_results),
                    "total_queries": len([t for t in tool_calls if t["tool_name"] == tool_name])
                })
        
        log.info(f"Aggregated results: {[(r['tool'], r['count']) for r in final_tool_results]}")
        
        # Step 3: Chat Model 2 - Generate final response based on aggregated tool results
        llm_result = llm_manager.generate_final_response(user_message, final_tool_results, request.messages)
        
        return ChatResponse(
            response=llm_result["response"],
            sources=llm_result["sources"],
            tools_used=llm_result["tools_used"],
            tool_results=tool_results  # Keep original results for debugging
        )
        
    except Exception as e:
        log.error(f"Error processing chat request: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(
        "server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    ) 