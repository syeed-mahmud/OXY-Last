# OxyChat RAG System - FastAPI Server

This document describes the FastAPI server implementation of the OxyChat RAG System with tool calling capabilities.

## Overview

The FastAPI server implements the workflow:
**User Prompt → Chat Model 1 → Tool Calling and Retrieval → Model 2 → User**

### Architecture

1. **User Prompt**: User sends a message to the `/chat` endpoint
2. **Chat Model 1**: Analyzes the prompt and determines which tools to call
3. **Tool Calling**: Executes vector retrieval and/or web search tools
4. **Model 2**: Generates final response based on tool results
5. **User**: Receives the final response

## Available Tools

### 1. Vector Retrieval Tool
- **Name**: `vector_retrieval`
- **Purpose**: Search and retrieve relevant documents from the vector database
- **Parameters**:
  - `query` (required): Search query
  - `top_k` (optional): Number of results to return (default: 5)

### 2. Web Search Tool
- **Name**: `web_search`
- **Purpose**: Search the web for current information using Google Custom Search
- **Parameters**:
  - `query` (required): Search query
  - `max_results` (optional): Maximum results to return (default: 2)

## API Endpoints

### Health Check
```
GET /health
```
Returns server health status and tool availability.

### Get Available Tools
```
GET /tools
```
Returns list of available tools with their descriptions and parameters.

### Call Specific Tool
```
POST /tools/call
```
Body:
```json
{
  "tool_name": "vector_retrieval",
  "parameters": {
    "query": "machine learning",
    "top_k": 5
  }
}
```

### Chat Endpoint
```
POST /chat
```
Body:
```json
{
  "messages": [
    {
      "role": "user",
      "content": "What are the latest developments in AI?"
    }
  ],
  "tools": ["vector_retrieval", "web_search"]
}
```

## Setup and Installation

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Environment Configuration
Create a `.env` file with the following variables:
```env
# Google Custom Search API (optional for web search)
GOOGLE_API_KEY=your_google_api_key
GOOGLE_CX=your_custom_search_engine_id

# Server settings
SERVER_HOST=0.0.0.0
SERVER_PORT=8000
```

### 3. Ingest Documents (Optional)
Before using the vector retrieval tool, you need to ingest documents:
```bash
python main.py --ingest /path/to/your/documents
```

### 4. Start the Server
```bash
python server.py
```
Or:
```bash
uvicorn server:app --host 0.0.0.0 --port 8000 --reload
```

## Usage Examples

### Using the Python Client
```python
from client_example import OxyChatClient

client = OxyChatClient()

# Health check
health = client.health_check()
print(health)

# Chat with automatic tool selection
messages = [{"role": "user", "content": "What documents do you have about Python?"}]
response = client.chat(messages)
print(response["response"])

# Direct tool call
result = client.call_tool("vector_retrieval", {
    "query": "machine learning",
    "top_k": 3
})
print(result)
```

### Using curl
```bash
# Health check
curl http://localhost:8000/health

# Chat
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "What are the latest AI news?"}
    ]
  }'

# Direct tool call
curl -X POST http://localhost:8000/tools/call \
  -H "Content-Type: application/json" \
  -d '{
    "tool_name": "vector_retrieval",
    "parameters": {
      "query": "python programming",
      "top_k": 5
    }
  }'
```

## Tool Selection Logic

The system uses heuristic-based tool selection:

### Vector Retrieval Tool
Triggered when user message contains keywords like:
- "document", "file", "knowledge", "database", "stored", "saved"

### Web Search Tool
Triggered when user message contains keywords like:
- "current", "latest", "recent", "news", "today", "now", "web", "internet"

### Default Behavior
If no specific tools are identified, both tools are called with reduced result counts.

## Configuration

### Server Settings
- `SERVER_HOST`: Server host (default: 0.0.0.0)
- `SERVER_PORT`: Server port (default: 8000)

### Web Search Settings
- `GOOGLE_API_KEY`: Google Custom Search API key
- `GOOGLE_CX`: Google Custom Search Engine ID

### Vector Database Settings
- `VECTOR_DB_TYPE`: Vector database type (default: faiss)
- `SIMILARITY_TOP_K`: Default number of results (default: 5)

## Error Handling

The server includes comprehensive error handling:
- Tool configuration errors
- Vector database errors
- Web search API errors
- Invalid request format errors

## Monitoring

The server provides health monitoring through:
- `/health` endpoint for system status
- Tool status information
- Detailed logging via loguru

## Development

### Adding New Tools
1. Create a new tool class in `utils/`
2. Add tool to `ToolManager` in `core/tool_manager.py`
3. Update tool selection logic in `server.py`
4. Add tool to API documentation

### Extending the Workflow
The current workflow can be extended by:
- Adding more sophisticated LLM integration
- Implementing more tools
- Adding conversation memory
- Implementing streaming responses

## Troubleshooting

### Common Issues

1. **Vector store not found**: Run document ingestion first
2. **Web search not working**: Check Google API credentials
3. **Server won't start**: Check port availability and dependencies
4. **Tool errors**: Check tool configuration and dependencies

### Logs
Check the logs directory for detailed error information:
```bash
tail -f logs/rag_system.log
``` 