"""
LangChain LLM manager for OpenRouter integration
"""
import json
import re
from typing import List, Dict, Any, Optional

from langchain.chat_models import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain.chains import LLMChain

from config import settings
from utils.logger import log


class LLMManager:
    """Manages LangChain LLM instances for OpenRouter integration with 4-model architecture."""

    def __init__(self):
        """Initialize the LLM manager with four OpenRouter instances."""
        print("Loaded OpenRouter API Key:", settings.OPENROUTER_API_KEY)
        self.model_1 = None   # For analyzing prompts and task coordination
        self.model_t1 = None  # Specialized for vector database search tasks
        self.model_t2 = None  # Specialized for web search tasks
        self.model_2 = None   # For final response synthesis
        self._initialize_models()
        log.info("Initialized LLM manager with 4-model OpenRouter architecture")

    def _initialize_models(self):
        """Initialize the four OpenRouter model instances."""
        try:
            # Model 1: For analyzing user prompts and coordinating tasks
            self.model_1 = ChatOpenAI(
                api_key=settings.OPENROUTER_API_KEY,
                base_url=settings.OPENROUTER_BASE_URL,
                model=settings.OPENROUTER_MODEL_1,
                temperature=0.1,
                max_tokens=settings.MAX_TOKENS,
                default_headers={
                    "HTTP-Referer": settings.OPENROUTER_SITE_URL,
                    "X-Title": settings.OPENROUTER_SITE_NAME,
                }
            )
            
            # Model T1: Specialized for vector database search tasks
            self.model_t1 = ChatOpenAI(
                api_key=settings.OPENROUTER_API_KEY,
                base_url=settings.OPENROUTER_BASE_URL,
                model=settings.OPENROUTER_MODEL_T1,
                temperature=0.2,
                max_tokens=settings.MAX_TOKENS,
                default_headers={
                    "HTTP-Referer": settings.OPENROUTER_SITE_URL,
                    "X-Title": settings.OPENROUTER_SITE_NAME,
                }
            )
            
            # Model T2: Specialized for web search tasks
            self.model_t2 = ChatOpenAI(
                api_key=settings.OPENROUTER_API_KEY,
                base_url=settings.OPENROUTER_BASE_URL,
                model=settings.OPENROUTER_MODEL_T2,
                temperature=0.2,
                max_tokens=settings.MAX_TOKENS,
                default_headers={
                    "HTTP-Referer": settings.OPENROUTER_SITE_URL,
                    "X-Title": settings.OPENROUTER_SITE_NAME,
                }
            )
            
            # Model 2: For synthesizing final responses
            self.model_2 = ChatOpenAI(
                api_key=settings.OPENROUTER_API_KEY,
                base_url=settings.OPENROUTER_BASE_URL,
                model=settings.OPENROUTER_MODEL_2,
                temperature=0.3,
                max_tokens=settings.MAX_TOKENS,
                default_headers={
                    "HTTP-Referer": settings.OPENROUTER_SITE_URL,
                    "X-Title": settings.OPENROUTER_SITE_NAME,
                }
            )
            
            log.info(f"Initialized Model 1 (Coordinator): {settings.OPENROUTER_MODEL_1}")
            log.info(f"Initialized Model T1 (Vector Search): {settings.OPENROUTER_MODEL_T1}")
            log.info(f"Initialized Model T2 (Web Search): {settings.OPENROUTER_MODEL_T2}")
            log.info(f"Initialized Model 2 (Synthesizer): {settings.OPENROUTER_MODEL_2}")
            
        except Exception as e:
            log.error(f"Error initializing OpenRouter models: {e}")
            raise

    def analyze_user_prompt(self, user_message: str, available_tools: List[Dict[str, Any]], chat_history: List[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Use Model 1 to analyze user prompt and coordinate T1 and T2 for specialized query generation.
        
        Args:
            user_message: The user's message
            available_tools: List of available tools with descriptions
            chat_history: Previous conversation messages
            
        Returns:
            List of tool calls to execute with optimized queries from T1 and T2
        """
        try:
            # If no tools are available, return empty list
            if not available_tools:
                log.info("No tools available for selection")
                return []
            
            # Get available tool names
            available_tool_names = [tool["name"] for tool in available_tools]
            
            # Step 1: Model 1 analyzes query and determines which specialized models to use
            task_analysis = self._coordinate_tasks(user_message, available_tool_names, chat_history)
            
            tool_calls = []
            
            # Step 2: Run T1 and T2 in parallel based on task analysis
            if task_analysis.get("use_vector_search") and "vector_retrieval" in available_tool_names:
                vector_queries = self._generate_vector_queries_with_t1(user_message, task_analysis)
                for query in vector_queries:
                    tool_calls.append({
                        "tool_name": "vector_retrieval",
                        "parameters": {
                            "query": query,
                            "top_k": task_analysis.get("vector_results_count", 5)
                        }
                    })
            
            if task_analysis.get("use_web_search") and "web_search" in available_tool_names:
                web_queries = self._generate_web_queries_with_t2(user_message, task_analysis)
                for query in web_queries:
                    tool_calls.append({
                        "tool_name": "web_search",
                        "parameters": {
                            "query": query,
                            "max_results": task_analysis.get("web_results_count", 3)
                        }
                    })
            
            log.info(f"Generated {len(tool_calls)} tool calls using specialized models")
            return tool_calls
                                
        except Exception as e:
            log.error(f"Error in enhanced model analysis: {e}")
            return self._fallback_tool_selection(user_message, available_tools)

    def _coordinate_tasks(self, user_message: str, available_tools: List[str], chat_history: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Model 1 coordinates which specialized models (T1, T2) should be used.
        
        Args:
            user_message: The user's message
            available_tools: List of available tool names
            chat_history: Previous conversation messages
            
        Returns:
            Task coordination decision
        """
        try:
            # Format chat history for context
            history_text = ""
            if chat_history and len(chat_history) > 1:
                recent_history = chat_history[-4:]  # Last 2 exchanges
                for msg in recent_history[:-1]:  # Exclude current user message
                    if hasattr(msg, 'role') and hasattr(msg, 'content'):
                        role = msg.role
                        content = msg.content
                    else:
                        role = msg.get("role", "user")
                        content = msg.get("content", "")
                    
                    content = content.encode('ascii', 'ignore').decode('ascii')
                    history_text += f"{role.title()}: {content}\n"
                if history_text:
                    history_text = f"\nRecent conversation:\n{history_text}\n"
            
            template = '''You are a specialized task coordinator for maritime, oil & gas, and environmental information systems. Your role is to analyze user queries and determine the optimal search strategy using available specialized models.

AVAILABLE TOOLS: {tools}
{history}
USER QUERY: {user_message}

ANALYSIS FRAMEWORK:
Evaluate the query across these dimensions:

1. INFORMATION TYPE ANALYSIS:
   - Historical/Regulatory: Use Vector Database (stored documents, regulations, standards)
   - Current/Dynamic: Use Web Search (recent events, news, market updates)
   - Comprehensive: Use both sources for complete coverage

2. DOMAIN CLASSIFICATION:
   - Maritime: Ship operations, port regulations, maritime safety, IMO standards
   - Oil & Gas: Drilling operations, petroleum regulations, industry standards
   - Environmental: Pollution control, environmental compliance, climate policies
   - Legal: Acts, conventions, liability frameworks, compensation schemes

3. TEMPORAL REQUIREMENTS:
   - Document-based: Historical regulations, established procedures, technical specs
   - Time-sensitive: Recent incidents, current market conditions, latest updates

4. COMPLEXITY ASSESSMENT:
   - Simple: Direct factual queries (3-5 results per tool)
   - Medium: Multi-aspect queries requiring context (5-7 results per tool)
   - Complex: Research requiring comprehensive analysis (7-10 results per tool)

DECISION CRITERIA:
- Vector DB: When query involves regulations, policies, technical documents, historical data, standards, procedures
- Web Search: When query involves recent events, current news, market updates, latest developments, real-time information
- Both: For comprehensive research, comparison queries, or when both historical context and current status are needed

MANDATORY OUTPUT FORMAT (exactly as shown, one item per line):
USE_VECTOR_SEARCH: yes/no
USE_WEB_SEARCH: yes/no
VECTOR_RESULTS_COUNT: [number 3-10]
WEB_RESULTS_COUNT: [number 3-10]
QUERY_COMPLEXITY: simple/medium/complex
REASONING: [brief explanation of decision logic]

RESPONSE:'''

            prompt = PromptTemplate(
                template=template,
                input_variables=["tools", "history", "user_message"]
            )
            
            chain = LLMChain(prompt=prompt, llm=self.model_1)
            
            result_str = chain.run({
                "tools": available_tools,
                "history": history_text,
                "user_message": user_message.encode('ascii', 'ignore').decode('ascii')
            })
            
            log.info(f"Model 1 task coordination: {result_str}")
            
            # Parse the structured text response
            try:
                task_analysis = self._parse_structured_coordination_response(result_str)
                if task_analysis:
                    return task_analysis
                else:
                    log.error(f"Failed to parse structured coordination response: {result_str}")
                    return self._fallback_task_coordination(user_message, available_tools)
                
            except Exception as e:
                log.error(f"Error parsing coordination response: {e}")
                return self._fallback_task_coordination(user_message, available_tools)
                
        except Exception as e:
            log.error(f"Error in task coordination: {e}")
            return self._fallback_task_coordination(user_message, available_tools)

    def _parse_structured_coordination_response(self, response_str: str) -> Dict[str, Any]:
        """
        Parse structured text response from Model 1 coordination.
        
        Args:
            response_str: Raw response from Model 1
            
        Returns:
            Parsed coordination decision dictionary
        """
        try:
            result = {}
            lines = response_str.strip().split('\n')
            
            for line in lines:
                line = line.strip()
                if ':' in line:
                    key, value = line.split(':', 1)
                    key = key.strip().lower()
                    value = value.strip().lower()
                    
                    if 'use_vector_search' in key:
                        result['use_vector_search'] = value in ['yes', 'true', '1']
                    elif 'use_web_search' in key:
                        result['use_web_search'] = value in ['yes', 'true', '1']
                    elif 'vector_results_count' in key:
                        try:
                            result['vector_results_count'] = int(value)
                        except ValueError:
                            result['vector_results_count'] = 5
                    elif 'web_results_count' in key:
                        try:
                            result['web_results_count'] = int(value)
                        except ValueError:
                            result['web_results_count'] = 3
                    elif 'query_complexity' in key:
                        result['query_complexity'] = value
                    elif 'reasoning' in key:
                        result['reasoning'] = value
            
            # Validate required fields
            if 'use_vector_search' not in result:
                result['use_vector_search'] = True
            if 'use_web_search' not in result:
                result['use_web_search'] = False
            if 'vector_results_count' not in result:
                result['vector_results_count'] = 5
            if 'web_results_count' not in result:
                result['web_results_count'] = 3
            if 'query_complexity' not in result:
                result['query_complexity'] = 'medium'
            if 'reasoning' not in result:
                result['reasoning'] = 'Default coordination'
            
            log.info(f"Parsed coordination: {result}")
            return result
            
        except Exception as e:
            log.error(f"Error parsing structured coordination response: {e}")
            return None

    def _generate_vector_queries_with_t1(self, user_message: str, task_analysis: Dict[str, Any]) -> List[str]:
        """
        Use Model T1 to generate specialized vector database queries.
        
        Args:
            user_message: Original user message
            task_analysis: Analysis from Model 1
            
        Returns:
            List of optimized vector search queries
        """
        try:
            template = '''You are T1, a specialized vector database query optimization engine for maritime, oil & gas, and environmental document retrieval systems.

MISSION: Transform user queries into precise, technical search terms that will effectively locate relevant documents in a professional knowledge base.

INPUT CONTEXT:
- Original Query: {user_message}
- Complexity Level: {complexity}
- Target Results: {result_count}
- Required Queries: {max_queries}

DOMAIN EXPERTISE:
Your specialization covers these critical areas:
• Maritime: IMO regulations, SOLAS convention, maritime safety, vessel operations, port state control
• Oil & Gas: Offshore drilling, petroleum operations, API standards, pipeline safety, exploration
• Environmental: Pollution prevention, environmental impact, MARPOL convention, waste management
• Legal: Liability frameworks, compensation schemes, international conventions, compliance

OPTIMIZATION STRATEGY:
1. TECHNICAL TERMINOLOGY: Use precise industry-standard terms that appear in official documents
2. REGULATORY FOCUS: Include relevant regulation codes, standards, and convention references
3. OPERATIONAL CONTEXT: Add operational, safety, and compliance keywords
4. HIERARCHY BREAKDOWN: Split complex queries into specific searchable components

TRANSFORMATION EXAMPLES:
✓ "ship accidents" → "maritime casualty investigation vessel collision grounding"
✓ "oil spill cleanup" → "oil pollution response SOPEP marine environmental emergency"
✓ "drilling safety" → "offshore drilling safety management system well control blowout prevention"
✓ "maritime law" → "maritime legal framework liability compensation international convention"

QUERY ENHANCEMENT RULES:
- Add relevant acronyms (IMO, API, EPA, USCG, BSEE)
- Include regulatory frameworks (MARPOL, SOLAS, OPA, CWA)
- Specify operational contexts (offshore, coastal, deep water, port operations)
- Use professional terminology over colloquial terms

MANDATORY OUTPUT FORMAT (exactly as shown):
QUERY1: [enhanced technical query with domain-specific terminology]
QUERY2: [alternative aspect focus with regulatory keywords]
QUERY3: [operational/safety perspective with industry standards]

GENERATE QUERIES:'''

            prompt = PromptTemplate(
                template=template,
                input_variables=["user_message", "complexity", "result_count", "max_queries"]
            )
            
            chain = LLMChain(prompt=prompt, llm=self.model_t1)
            
            max_queries = min(settings.MAX_VECTOR_QUERIES, 3)
            
            result_str = chain.run({
                "user_message": user_message.encode('ascii', 'ignore').decode('ascii'),
                "complexity": task_analysis.get("query_complexity", "medium"),
                "result_count": task_analysis.get("vector_results_count", 5),
                "max_queries": max_queries
            })
            
            log.info(f"Model T1 vector queries: {result_str}")
            
            # Parse the structured text response
            try:
                queries = self._parse_structured_queries_response(result_str, "QUERY")
                if queries:
                    return queries[:max_queries]
                else:
                    log.warning(f"No queries found in T1 response, using fallback")
                    return self._generate_vector_queries(user_message)
                    
            except Exception as e:
                log.error(f"Failed to parse T1 response: {result_str}, error: {e}")
                return self._generate_vector_queries(user_message)
                
        except Exception as e:
            log.error(f"Error in T1 vector query generation: {e}")
            return self._generate_vector_queries(user_message)

    def _generate_web_queries_with_t2(self, user_message: str, task_analysis: Dict[str, Any]) -> List[str]:
        """
        Use Model T2 to generate specialized web search queries.
        
        Args:
            user_message: Original user message
            task_analysis: Analysis from Model 1
            
        Returns:
            List of optimized web search queries
        """
        try:
            template = '''You are T2, a specialized web search query optimization engine focused on current maritime, oil & gas, and environmental information discovery.

MISSION: Generate search-engine optimized queries that will find the most current, relevant, and authoritative online information.

INPUT CONTEXT:
- Original Query: {user_message}
- Complexity Level: {complexity}
- Target Results: {result_count}
- Required Queries: {max_queries}

CURRENT INFORMATION FOCUS:
Your specialization targets these dynamic areas:
• Breaking News: Maritime incidents, oil spill events, environmental emergencies
• Market Intelligence: Industry trends, commodity prices, regulatory changes
• Technology Updates: New safety systems, environmental technologies, operational innovations
• Policy Changes: Recent regulations, government announcements, industry guidelines
• Incident Reports: Recent accidents, investigations, safety alerts

WEB SEARCH OPTIMIZATION PRINCIPLES:
1. TEMPORAL KEYWORDS: Include "2024", "2025", "latest", "recent", "current", "new"
2. NEWS-FRIENDLY TERMS: Use language that journalists and industry reporters use
3. AUTHORITATIVE SOURCES: Target terms that lead to official sources, industry publications
4. TRENDING TOPICS: Include buzzwords and current industry terminology
5. GEOGRAPHIC RELEVANCE: Add location context when relevant (Gulf of Mexico, North Sea, etc.)

SEARCH ENGINE STRATEGY:
- Use natural language that people actually search for
- Include brand names, company names, and industry leaders
- Add context words that improve search precision
- Balance specificity with discoverability

TRANSFORMATION EXAMPLES:
✓ "ship safety" → "latest maritime safety technology 2024 2025 vessel automation"
✓ "oil prices" → "crude oil market analysis 2025 energy sector outlook"
✓ "drilling regulations" → "offshore drilling environmental regulations 2024 Biden administration"
✓ "maritime accidents" → "recent ship accidents investigation 2024 maritime safety news"

AUTHORITY TARGETING:
Include terms that help find information from:
- Government agencies (USCG, BSEE, EPA, IMO)
- Industry publications (Offshore Magazine, Maritime Executive, Oil & Gas Journal)
- Professional organizations (ABS, DNV, Lloyd's Register)
- News outlets (Reuters, Bloomberg, MarineLink)

MANDATORY OUTPUT FORMAT (exactly as shown):
WEBQUERY1: [current-focused search optimized for news and recent developments]
WEBQUERY2: [alternative angle targeting industry reports and official updates]

GENERATE SEARCH QUERIES:'''

            prompt = PromptTemplate(
                template=template,
                input_variables=["user_message", "complexity", "result_count", "max_queries"]
            )
            
            chain = LLMChain(prompt=prompt, llm=self.model_t2)
            
            max_queries = min(settings.MAX_WEB_QUERIES, 2)
            
            result_str = chain.run({
                "user_message": user_message.encode('ascii', 'ignore').decode('ascii'),
                "complexity": task_analysis.get("query_complexity", "medium"),
                "result_count": task_analysis.get("web_results_count", 3),
                "max_queries": max_queries
            })
            
            log.info(f"Model T2 web queries: {result_str}")
            
            # Parse the structured text response
            try:
                queries = self._parse_structured_queries_response(result_str, "WEBQUERY")
                if queries:
                    return queries[:max_queries]
                else:
                    log.warning(f"No queries found in T2 response, using fallback")
                    return self._generate_web_queries(user_message)
                    
            except Exception as e:
                log.error(f"Failed to parse T2 response: {result_str}, error: {e}")
                return self._generate_web_queries(user_message)
                
        except Exception as e:
            log.error(f"Error in T2 web query generation: {e}")
            return self._generate_web_queries(user_message)

    def _parse_structured_queries_response(self, response_str: str, prefix: str) -> List[str]:
        """
        Parse structured text response to extract queries.
        
        Args:
            response_str: Raw response from T1 or T2
            prefix: Prefix to look for (e.g., "QUERY", "WEBQUERY")
            
        Returns:
            List of extracted queries
        """
        try:
            queries = []
            lines = response_str.strip().split('\n')
            
            for line in lines:
                line = line.strip()
                if ':' in line and prefix.lower() in line.lower():
                    # Extract query after the colon
                    parts = line.split(':', 1)
                    if len(parts) == 2:
                        query = parts[1].strip()
                        if query and len(query) > 3:  # Basic validation
                            queries.append(query)
            
            # If no structured queries found, try to extract from any lines that look like queries
            if not queries:
                log.warning(f"No {prefix} structured format found, trying fallback extraction")
                for line in lines:
                    line = line.strip()
                    # Skip empty lines and lines that look like instructions
                    if (line and len(line) > 10 and 
                        not line.lower().startswith(('your', 'generate', 'provide', 'example', 'guidelines', 'queries:'))):
                        # Remove common prefixes and clean up
                        cleaned = line
                        # Remove number prefixes like "1.", "2.", etc.
                        import re
                        cleaned = re.sub(r'^\d+\.\s*', '', cleaned)
                        # Remove quotes
                        cleaned = cleaned.strip('"').strip("'").strip()
                        
                        if cleaned and len(cleaned) > 5:
                            queries.append(cleaned)
            
            log.info(f"Extracted {len(queries)} queries with prefix '{prefix}': {queries}")
            return queries[:3]  # Limit to 3 queries
            
        except Exception as e:
            log.error(f"Error parsing structured queries response: {e}")
            return []

    def _extract_queries_from_response(self, response_str: str) -> List[str]:
        """
        Extract queries from model response when JSON parsing fails.
        Handles cases where the model returns queries with special characters.
        """
        try:
            queries = []
            
            # Look for content between square brackets
            if '[' in response_str and ']' in response_str:
                start = response_str.find('[')
                end = response_str.rfind(']') + 1
                array_content = response_str[start+1:end-1]
                
                # Split by quotes and commas to extract individual queries
                import re
                # Find all strings within quotes
                pattern = r'"([^"]*)"'
                matches = re.findall(pattern, array_content)
                
                if matches:
                    # Clean up the queries and remove any remaining escape characters
                    for match in matches:
                        cleaned_query = match.replace('\\"', '"').replace('\\\\', '\\').strip()
                        if cleaned_query and len(cleaned_query) > 5:  # Basic validation
                            queries.append(cleaned_query)
                
                # If regex didn't work, try manual splitting
                if not queries:
                    # Split by comma and clean up
                    parts = array_content.split('",')
                    for part in parts:
                        cleaned = part.strip().strip('"').strip("'")
                        if cleaned and len(cleaned) > 5:
                            queries.append(cleaned)
            
            # If we still don't have queries, look for lines that look like queries
            if not queries:
                lines = response_str.split('\n')
                for line in lines:
                    line = line.strip()
                    # Skip empty lines and lines that look like explanations
                    if (line and not line.startswith('Query') and not line.startswith('Response') 
                        and not line.startswith('Guidelines') and len(line) > 10):
                        # Remove leading numbers, quotes, and other formatting
                        cleaned = re.sub(r'^\d+\.\s*', '', line)  # Remove "1. "
                        cleaned = cleaned.strip('"').strip("'").strip()
                        if cleaned and len(cleaned) > 5:
                            queries.append(cleaned)
            
            log.info(f"Manually extracted {len(queries)} queries: {queries}")
            return queries[:3]  # Limit to 3 queries
            
        except Exception as e:
            log.error(f"Error extracting queries manually: {e}")
            return []

    def _fallback_task_coordination(self, user_message: str, available_tools: List[str]) -> Dict[str, Any]:
        """Fallback task coordination using simple heuristics."""
        # Default coordination logic
        use_vector = "vector_retrieval" in available_tools
        use_web = "web_search" in available_tools
        
        # Adjust based on message content
        message_lower = user_message.lower()
        
        # If asking for current info, prioritize web search
        if any(keyword in message_lower for keyword in ["current", "latest", "recent", "news", "today", "now"]):
            use_web = True
            
        # If asking for documents/regulations, prioritize vector search
        if any(keyword in message_lower for keyword in ["document", "regulation", "policy", "act", "convention"]):
            use_vector = True
        
        return {
            "use_vector_search": use_vector,
            "use_web_search": use_web,
            "vector_results_count": 5,
            "web_results_count": 3,
            "query_complexity": "medium",
            "reasoning": "Fallback coordination"
        }

    def generate_final_response(self, user_message: str, tool_results: List[Dict[str, Any]], chat_history: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Use Model 2 to generate final response based on tool results.
        
        Args:
            user_message: The original user message
            tool_results: Results from tool executions
            chat_history: Previous conversation messages
            
        Returns:
            Dictionary containing final response and extracted sources
        """
        try:
            # Extract sources from tool results (but we'll filter them later based on usage)
            all_sources = []
            
            # Format tool results for the prompt
            tool_results_text = ""
            source_to_content_map = {}  # Map source names to their content for later filtering
            
            for result in tool_results:
                tool_name = result.get("tool", "unknown")
                results = result.get("results", [])
                
                tool_results_text += f"\n\n{tool_name.upper()} RESULTS:\n"
                if results:
                    # Remove duplicates and limit results to what was actually requested
                    seen_content = set()
                    unique_results = []
                    for item in results:
                        if tool_name == "vector_retrieval":
                            content = item.get("document", "")
                            # Use first 100 chars as key to detect similar content
                            content_key = content[:100].strip().lower()
                            if content_key and content_key not in seen_content:
                                seen_content.add(content_key)
                                unique_results.append(item)
                                
                                # Extract source information from metadata
                                metadata = item.get("metadata", {})
                                source_name = metadata.get("source", metadata.get("filename", "Unknown Source"))
                                snippet = content[:300]  # First 300 characters as snippet
                                
                                source_info = {
                                    "source": source_name,
                                    "snippet": snippet,
                                    "score": item.get("score", 0.0),
                                    "full_content": content  # Keep full content for filtering
                                }
                                all_sources.append(source_info)
                                source_to_content_map[source_name] = content
                        else:
                            unique_results.append(item)
                            
                            # For web search results
                            if tool_name == "web_search":
                                title = item.get("title", "Unknown Source")
                                content = item.get("content", "")
                                
                                source_info = {
                                    "source": title,
                                    "snippet": content[:300],
                                    "url": item.get("url", ""),
                                    "full_content": content
                                }
                                all_sources.append(source_info)
                                source_to_content_map[title] = content
                    
                    # Only show the results that were actually retrieved (not hard-coded limit)
                    for i, item in enumerate(unique_results, 1):
                        if tool_name == "vector_retrieval":
                            content = item.get("document", "")[:500]  # Show more content
                            # Clean content to avoid encoding issues
                            content = content.encode('ascii', 'ignore').decode('ascii')
                            tool_results_text += f'{i}. {content}...\n'
                        elif tool_name == "web_search":
                            title = item.get("title", "")
                            content = item.get("content", "")[:300]  # Show more content
                            # Clean content to avoid encoding issues
                            title = title.encode('ascii', 'ignore').decode('ascii')
                            content = content.encode('ascii', 'ignore').decode('ascii')
                            tool_results_text += f'{i}. {title}: {content}...\n'
                else:
                    tool_results_text += "No results found.\n"
            
            # Format chat history for context
            history_text = ""
            if chat_history and len(chat_history) > 1:
                recent_history = chat_history[-6:]  # Last 3 exchanges
                for msg in recent_history[:-1]:  # Exclude current user message
                    # Handle both dict and ChatMessage objects
                    if hasattr(msg, 'role') and hasattr(msg, 'content'):
                        # ChatMessage object
                        role = msg.role
                        content = msg.content
                    else:
                        # Dictionary
                        role = msg.get("role", "user")
                        content = msg.get("content", "")
                    
                    # Clean content to avoid encoding issues
                    content = content.encode('ascii', 'ignore').decode('ascii')
                    history_text += f"{role.title()}: {content}\n"
                if history_text:
                    history_text = f"\nRecent conversation:\n{history_text}\n"
            
            template = '''You are Model 2, an expert maritime, oil & gas, and environmental information synthesizer. Your role is to create comprehensive, authoritative responses by integrating retrieved information with domain expertise.

SYNTHESIS MISSION:
Transform retrieved data into professional, actionable insights that directly address the user's information needs.

CONTEXT:
{history}
USER QUESTION: {user_message}

RETRIEVED INFORMATION:
{tool_results}

RESPONSE FRAMEWORK:

1. RELEVANCE ASSESSMENT:
   - Evaluate how retrieved information addresses the user's specific question
   - Identify gaps where additional context or clarification is needed
   - Determine if information is current and authoritative

2. DOMAIN INTEGRATION:
   - Apply maritime, oil & gas, and environmental expertise to interpret findings
   - Connect regulatory frameworks to practical applications
   - Explain technical concepts in accessible terms while maintaining accuracy

3. STRUCTURED SYNTHESIS:
   - Lead with direct answers to the user's question
   - Provide supporting details and context
   - Include relevant regulatory or industry standards
   - Highlight current developments or recent changes

4. PROFESSIONAL STANDARDS:
   - Cite specific sources when referencing retrieved information
   - Distinguish between established facts and evolving situations
   - Acknowledge limitations or areas requiring additional research
   - Provide actionable next steps when appropriate

RESPONSE QUALITY REQUIREMENTS:
✓ ACCURACY: All statements must be supported by retrieved information or established domain knowledge
✓ COMPLETENESS: Address all aspects of the user's question comprehensively
✓ CLARITY: Use professional but accessible language appropriate for the user's context
✓ CURRENCY: Prioritize recent information while noting historical context when relevant
✓ ACTIONABILITY: Include practical implications and next steps where appropriate

SOURCE INTEGRATION GUIDELINES:
- Reference document sources by name when specific information is cited
- Distinguish between regulatory requirements and industry best practices
- Note when information comes from official sources vs. industry publications
- Highlight any conflicting information and provide context

RESPONSE STRUCTURE:
1. Direct answer to the user's question
2. Supporting details and regulatory context
3. Current developments or recent changes (if applicable)
4. Practical implications and recommendations
5. Areas for further research (if needed)

GENERATE RESPONSE:'''

            prompt = PromptTemplate(
                template=template,
                input_variables=["history", "user_message", "tool_results"]
            )
            
            # Create LLM chain
            chain = LLMChain(prompt=prompt, llm=self.model_2)
            
            # Execute the chain
            response = chain.run({
                "history": history_text,
                "user_message": user_message.encode('ascii', 'ignore').decode('ascii'),
                "tool_results": tool_results_text.encode('ascii', 'ignore').decode('ascii')
            })
            
            log.info("Model 2 generated final response")
            
            # Filter sources to only include ones that are likely referenced in the response
            # This is a simple heuristic - in production, you might want more sophisticated matching
            filtered_sources = []
            response_lower = response.lower()
            
            for source in all_sources:
                source_name = source["source"].lower()
                snippet = source["snippet"].lower()
                
                # Check if the source name or key terms from the snippet appear in the response
                if (source_name.replace(".pdf", "").replace(".docx", "") in response_lower or
                    any(word in response_lower for word in snippet.split() if len(word) > 4)):
                    # Remove full_content before adding to final sources
                    filtered_source = {k: v for k, v in source.items() if k != "full_content"}
                    filtered_sources.append(filtered_source)
            
            # If no sources were filtered (response is very general), include top 3 sources
            if not filtered_sources and all_sources:
                filtered_sources = [{k: v for k, v in source.items() if k != "full_content"} 
                                  for source in all_sources[:3]]
            
            # Return response with filtered sources
            return {
                "response": response.strip(),
                "sources": filtered_sources,
                "tools_used": [result.get("tool") for result in tool_results if result.get("tool")]
            }
            
        except Exception as e:
            log.error(f"Error in Model 2 response generation: {e}")
            fallback_result = self._fallback_response_generation(user_message, tool_results)
            return {
                "response": fallback_result,
                "sources": [],
                "tools_used": []
            }

    def _fallback_tool_selection(self, user_message: str, available_tools: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Fallback tool selection using simple heuristics with optimized queries."""
        tool_calls = []
        
        # Get available tool names
        available_tool_names = [tool["name"] for tool in available_tools]
        
        # Generate optimized queries based on the user message
        vector_queries = self._generate_vector_queries(user_message)
        web_queries = self._generate_web_queries(user_message)
        
        # Check if user is asking for document/knowledge base information
        doc_keywords = ["document", "file", "knowledge", "database", "stored", "saved", "regulation", "policy", "act", "convention", "guideline"]
        if any(keyword in user_message.lower() for keyword in doc_keywords) and "vector_retrieval" in available_tool_names:
            for query in vector_queries:
                tool_calls.append({
                    "tool_name": "vector_retrieval",
                    "parameters": {
                        "query": query,
                        "top_k": 5
                    }
                })
        
        # Check if user is asking for current/recent information
        current_keywords = ["current", "latest", "recent", "news", "today", "now", "web", "internet", "update"]
        if any(keyword in user_message.lower() for keyword in current_keywords) and "web_search" in available_tool_names:
            for query in web_queries:
                tool_calls.append({
                    "tool_name": "web_search",
                    "parameters": {
                        "query": query,
                        "max_results": 3
                    }
                })
        
        # If no specific tools identified, try vector retrieval first (most common use case)
        if not tool_calls and available_tool_names:
            if "vector_retrieval" in available_tool_names:
                for query in vector_queries[:2]:  # Use top 2 queries
                    tool_calls.append({
                        "tool_name": "vector_retrieval",
                        "parameters": {
                            "query": query,
                            "top_k": 5
                        }
                    })
            # Only add web search if vector retrieval is not available
            elif "web_search" in available_tool_names:
                for query in web_queries[:2]:  # Use top 2 queries
                    tool_calls.append({
                        "tool_name": "web_search",
                        "parameters": {
                            "query": query,
                            "max_results": 3
                        }
                    })
        
        return tool_calls

    def _generate_vector_queries(self, user_message: str) -> List[str]:
        """Generate optimized queries for vector database search."""
        if not settings.ENABLE_QUERY_OPTIMIZATION:
            return [user_message]
            
        queries = [user_message]  # Start with original query
        
        # Generate domain-specific variations
        message_lower = user_message.lower()
        
        # Maritime/Oil & Gas specific terms
        if any(term in message_lower for term in ["ship", "vessel", "maritime", "marine", "ocean", "sea"]):
            queries.append(f"maritime safety {user_message}")
            queries.append(f"vessel operations {user_message}")
        
        if any(term in message_lower for term in ["oil", "gas", "drilling", "petroleum", "energy"]):
            queries.append(f"oil gas operations {user_message}")
            queries.append(f"petroleum industry {user_message}")
        
        if any(term in message_lower for term in ["environment", "pollution", "safety", "regulation"]):
            queries.append(f"environmental compliance {user_message}")
            queries.append(f"safety regulations {user_message}")
        
        # Remove duplicates and return limited number
        unique_queries = list(dict.fromkeys(queries))[:settings.MAX_VECTOR_QUERIES]
        return unique_queries

    def _generate_web_queries(self, user_message: str) -> List[str]:
        """Generate optimized queries for web search."""
        if not settings.ENABLE_QUERY_OPTIMIZATION:
            return [user_message]
            
        current_year = "2024 2025"
        
        # Base query with current year for relevance
        queries = [f"{user_message} {current_year}"]
        
        # Add "latest" or "recent" for time-sensitive queries
        if not any(term in user_message.lower() for term in ["latest", "recent", "current", "new"]):
            queries.append(f"latest {user_message}")
        
        # Add original query as fallback
        if user_message not in [q.replace(f" {current_year}", "").replace("latest ", "") for q in queries]:
            queries.append(user_message)
        
        # Return limited number of web queries
        return queries[:settings.MAX_WEB_QUERIES]

    def _fallback_response_generation(self, user_message: str, tool_results: List[Dict[str, Any]]) -> str:
        """Fallback response generation using simple formatting."""
        response_parts = []
        
        # Process vector retrieval results
        vector_results = [r for r in tool_results if r.get("tool") == "vector_retrieval"]
        if vector_results and vector_results[0].get("results"):
            response_parts.append("Based on the knowledge base:")
            seen_content = set()
            for i, result in enumerate(vector_results[0]["results"], 1):
                content = result.get("document", "")[:300]  # Show more content
                # Clean content to avoid encoding issues and remove duplicates
                content = content.encode('ascii', 'ignore').decode('ascii')
                content_key = content[:50].strip().lower()
                if content_key and content_key not in seen_content:
                    seen_content.add(content_key)
                    response_parts.append(f"{len(seen_content)}. {content}...")
                if len(seen_content) >= 2:  # Limit to 2 unique results
                    break
        
        # Process web search results
        web_results = [r for r in tool_results if r.get("tool") == "web_search"]
        if web_results and web_results[0].get("results"):
            response_parts.append("\nFrom web search:")
            for i, result in enumerate(web_results[0]["results"], 1):
                title = result.get("title", "")
                content = result.get("content", "")[:200]  # Show more content
                # Clean content to avoid encoding issues
                title = title.encode('ascii', 'ignore').decode('ascii')
                content = content.encode('ascii', 'ignore').decode('ascii')
                response_parts.append(f"{i}. {title}: {content}...")
        
        # If no results found
        if not response_parts:
            response_parts.append("I couldn't find specific information for your query. Please try rephrasing or ask about a different topic.")
        
        return "\n".join(response_parts)

    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the configured models."""
        return {
            "model_1": {
                "name": settings.OPENROUTER_MODEL_1,
                "purpose": "Analyzing prompts and task coordination",
                "temperature": 0.1
            },
            "model_t1": {
                "name": settings.OPENROUTER_MODEL_T1,
                "purpose": "Specialized vector database search query generation",
                "temperature": 0.2
            },
            "model_t2": {
                "name": settings.OPENROUTER_MODEL_T2,
                "purpose": "Specialized web search query generation",
                "temperature": 0.2
            },
            "model_2": {
                "name": settings.OPENROUTER_MODEL_2,
                "purpose": "Final response synthesis",
                "temperature": 0.3
            },
            "api_key_configured": bool(settings.OPENROUTER_API_KEY),
            "base_url": settings.OPENROUTER_BASE_URL,
            "architecture": "4-model specialized system"
        }