import streamlit as st
import requests
import time
import json
import base64
from pathlib import Path

# --- App Configuration ---
st.set_page_config(
    page_title="OXY AI Assistant",
    page_icon="oxylogo.png",
    layout="wide",
    initial_sidebar_state="expanded",
)

def get_logo_base64():
    """Convert logo image to base64 string for embedding in HTML"""
    try:
        logo_path = Path("oxylogo.png")
        if logo_path.exists():
            with open(logo_path, "rb") as image_file:
                return base64.b64encode(image_file.read()).decode()
        else:
            # Return empty string if logo not found
            return ""
    except Exception:
        return ""

# --- Custom CSS for Light Blue and White Theme ---
st.markdown("""
<style>
    /* Main app background */
    .stApp {
        background: linear-gradient(135deg, #f0f8ff 0%, #e6f3ff 100%);
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background: linear-gradient(180deg, #87ceeb 0%, #b0e0e6 100%);
    }
    
    /* Header styling */
    .stHeader {
        background: linear-gradient(90deg, #4682b4 0%, #87ceeb 100%);
        color: white;
    }
    
    /* Chat message containers */
    .stChatMessage {
        background: rgba(255, 255, 255, 0.9);
        border-radius: 15px;
        border: 1px solid #b0e0e6;
        box-shadow: 0 2px 4px rgba(135, 206, 235, 0.2);
        margin: 10px 0;
    }
    
    /* User message styling */
    .stChatMessage[data-testid="user-message"] {
        background: linear-gradient(135deg, #e6f3ff 0%, #cce7ff 100%);
        border-left: 4px solid #4682b4;
    }
    
    /* Assistant message styling */
    .stChatMessage[data-testid="assistant-message"] {
        background: linear-gradient(135deg, #ffffff 0%, #f8fcff 100%);
        border-left: 4px solid #87ceeb;
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(45deg, #4682b4 0%, #87ceeb 100%);
        color: white;
        border: none;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(70, 130, 180, 0.3);
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        background: linear-gradient(45deg, #5a9bd4 0%, #9ad4eb 100%);
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(70, 130, 180, 0.4);
    }
    
    /* Primary button styling */
    .stButton > button[kind="primary"] {
        background: linear-gradient(45deg, #1e90ff 0%, #4169e1 100%);
    }
    
    /* Multiselect styling */
    .stMultiSelect {
        background: rgba(255, 255, 255, 0.9);
        border-radius: 10px;
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        background: linear-gradient(90deg, #b0e0e6 0%, #87ceeb 100%);
        color: #2c5282;
        border-radius: 10px;
    }
    
    /* Success message styling */
    .stSuccess {
        background: linear-gradient(135deg, #e6ffe6 0%, #ccffcc 100%);
        border-left: 4px solid #20b2aa;
        border-radius: 8px;
    }
    
    /* Warning message styling */
    .stWarning {
        background: linear-gradient(135deg, #fff4e6 0%, #ffe6cc 100%);
        border-left: 4px solid #ff8c00;
        border-radius: 8px;
    }
    
    /* Info message styling */
    .stInfo {
        background: linear-gradient(135deg, #e6f3ff 0%, #cce7ff 100%);
        border-left: 4px solid #4682b4;
        border-radius: 8px;
    }
    
    /* Text input styling */
    .stTextInput > div > div > input {
        background: rgba(255, 255, 255, 0.9);
        border: 2px solid #b0e0e6;
        border-radius: 10px;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #4682b4;
        box-shadow: 0 0 0 2px rgba(70, 130, 180, 0.2);
    }
    
    /* Chat input styling */
    .stChatInput {
        background: rgba(255, 255, 255, 0.95);
        border-radius: 15px;
        border: 2px solid #b0e0e6;
    }
    
    /* Markdown content styling */
    .stMarkdown {
        color: #2c5282;
    }
    
    /* Caption styling */
    .stCaption {
        color: #4682b4;
        font-style: italic;
    }
    
    /* Header with logo styling */
    .main-header {
        background: linear-gradient(90deg, #4682b4 0%, #87ceeb 100%);
        color: white;
        padding: 20px;
        border-radius: 15px;
        margin-bottom: 20px;
        text-align: center;
        box-shadow: 0 4px 8px rgba(70, 130, 180, 0.3);
    }
    
    /* Logo styling */
    .logo-container {
        display: flex;
        align-items: center;
        justify-content: center;
        margin-bottom: 10px;
    }
    
    .logo-container img {
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    }
    
    /* Chat avatar styling */
    .stChatMessage img {
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(70, 130, 180, 0.2);
        border: 2px solid #87ceeb;
    }
    
    /* Assistant avatar specific styling */
    .stChatMessage[data-testid="assistant-message"] img {
        background: linear-gradient(135deg, #ffffff 0%, #f8fcff 100%);
        padding: 2px;
    }
</style>
""", unsafe_allow_html=True)

API_URL = "http://localhost:8000/chat"

def send_message_streaming(messages, tools=None):
    """Send message to API and yield streaming response"""
    payload = {"messages": messages}
    if tools:
        payload["tools"] = tools
    
    try:
        response = requests.post(API_URL, json=payload, timeout=200)  # Increased to 2 minutes
        if response.status_code == 200:
            response_data = response.json()
            full_response = response_data.get("response", "No response")
            # Simulate streaming by yielding character by character
            for char in full_response:
                yield char
                time.sleep(0.01)
            # Return both response and sources
            return full_response, response_data.get("sources", [])
        else:
            error_msg = f"Error: {response.status_code} - {response.text}"
            for char in error_msg:
                yield char
                time.sleep(0.01)
            return error_msg, []
    except requests.exceptions.RequestException as e:
        error_msg = f"Connection error: {str(e)}. Please make sure the server is running."
        for char in error_msg:
            yield char
            time.sleep(0.01)
        return error_msg, []

def get_api_response_with_sources(messages, tools=None):
    """Get complete response with sources from API"""
    payload = {"messages": messages}
    if tools:
        payload["tools"] = tools
    
    try:
        response = requests.post(API_URL, json=payload, timeout=200)  # Increased to 2 minutes
        if response.status_code == 200:
            response_data = response.json()
            return {
                "response": response_data.get("response", "No response"),
                "sources": response_data.get("sources", []),
                "tools_used": response_data.get("tools_used", []),
                "tool_results": response_data.get("tool_results", [])
            }
        else:
            return {
                "response": f"Error: {response.status_code} - {response.text}",
                "sources": [],
                "tools_used": [],
                "tool_results": []
            }
    except requests.exceptions.RequestException as e:
        return {
            "response": f"Connection error: {str(e)}. Please make sure the server is running.",
            "sources": [],
            "tools_used": [],
            "tool_results": []
        }


# --- Main App Logic ---
def main():
    # --- Sidebar ---
    with st.sidebar:
        # Sidebar header with styling
        st.markdown("""
        <div style="text-align: center; padding: 10px; background: linear-gradient(135deg, #4682b4 0%, #87ceeb 100%); 
                    border-radius: 10px; margin-bottom: 15px; color: white; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
            <h2 style="margin: 0; text-shadow: 1px 1px 2px rgba(0,0,0,0.3);">💬 Chat History</h2>
        </div>
        """, unsafe_allow_html=True)

        # Initialize session state
        if "sessions" not in st.session_state:
            st.session_state.sessions = {"Session 1": []}
        if "current_session" not in st.session_state:
            st.session_state.current_session = "Session 1"
        if "tools" not in st.session_state:
            st.session_state.tools = ["vector_retrieval", "web_search"]

        # Session management
        session_container = st.container()
        for session_name in list(st.session_state.sessions.keys()):
            if session_container.button(session_name, key=f"session_{session_name}", use_container_width=True):
                st.session_state.current_session = session_name
                st.rerun()

        if st.button("New Chat", use_container_width=True, type="primary"):
            session_num = len(st.session_state.sessions) + 1
            new_session_name = f"Session {session_num}"
            st.session_state.sessions[new_session_name] = []
            st.session_state.current_session = new_session_name
            st.rerun()

        st.markdown("---")
        st.markdown("""
        <div style="text-align: center; padding: 8px; background: linear-gradient(135deg, #87ceeb 0%, #b0e0e6 100%); 
                    border-radius: 8px; margin-bottom: 10px; color: #2c5282;">
            <h3 style="margin: 0;">⚙️ Settings</h3>
        </div>
        """, unsafe_allow_html=True)
        
        # Tool selection
        tool_options = ["vector_retrieval", "web_search"]
        st.session_state.tools = st.multiselect(
            "Select tools to use:", 
            tool_options, 
            default=st.session_state.tools,
            key="tool_selection"
        )

        
        # Show selected tools status
        if st.session_state.tools:
            st.success(f"✅ {len(st.session_state.tools)} tools selected")
            for tool in st.session_state.tools:
                tool_name = "📚 Knowledge Base" if tool == "vector_retrieval" else "🌐 Web Search"
                st.write(f"- {tool_name}")
        else:
            st.warning("⚠️ No tools selected - I won't be able to search for information!")
            
        # Add information about tool selection
        with st.expander("ℹ️ Tool Selection Guide"):
            st.markdown("""
            **📚 Knowledge Base (Vector Retrieval):**
            - Searches your uploaded documents
            - Best for: regulations, policies, stored documents
            - Powered by specialized T1 model for domain-specific queries
            
            **🌐 Web Search:**
            - Searches current information from the internet
            - Best for: recent news, current events, live data
            - Powered by specialized T2 model for optimized web queries
            
            **🏗️ Enhanced 4-Model Architecture:**
            - Model 1: Intelligent task coordination and analysis
            - Model T1: Specialized vector database search optimization
            - Model T2: Specialized web search query generation
            - Model 2: Advanced response synthesis and source integration
            
            **⚡ Parallel Processing:**
            - T1 and T2 models work simultaneously for faster results
            - Multiple optimized queries generated per search type
            - Results automatically aggregated and deduplicated
            
            **💡 Tip:** Ask complex questions! The enhanced architecture breaks them down into specialized searches for superior results.
            """)
            
        # Advanced settings
        with st.expander("⚙️ Advanced Settings"):
            st.session_state.llm_autonomy = st.checkbox(
                "Allow AI to override tool selection", 
                value=getattr(st.session_state, 'llm_autonomy', True),
                help="Let the AI decide which tools to use regardless of your selection"
            )
            
            st.session_state.show_queries = st.checkbox(
                "Show generated search queries",
                value=getattr(st.session_state, 'show_queries', False),
                help="Display the optimized queries generated by the AI"
            )

            
            st.session_state.show_architecture = st.checkbox(
                "Show model architecture info",
                value=getattr(st.session_state, 'show_architecture', False),
                help="Display information about the 4-model architecture"
            )

        # Model Architecture Information
        if getattr(st.session_state, 'show_architecture', False):
            with st.expander("🏗️ 4-Model Architecture", expanded=True):
                st.markdown("""
                **Enhanced Specialized Architecture:**
                
                🧠 **Model 1 (Coordinator):** `z-ai/glm-4.5-air`
                - Analyzes user queries
                - Determines task complexity
                - Coordinates T1 and T2 models
                
                🔍 **Model T1 (Vector Specialist):** `meta-llama/llama-3.2-3b`
                - Optimizes document search queries
                - Domain-specific maritime/oil&gas terminology
                - Technical regulation expertise
                
                🌐 **Model T2 (Web Specialist):** `microsoft/phi-3-mini-128k`
                - Generates web-optimized search queries
                - Current events and news focus
                - SEO-friendly query formatting
                
                🎯 **Model 2 (Synthesizer):** `deepseek/deepseek-r1`
                - Combines all search results
                - Generates comprehensive responses
                - Source attribution and filtering
                
                **⚡ Parallel Processing:** T1 and T2 work simultaneously for faster, more comprehensive results.
                """)

        # Clear current session button
        if st.button("Clear Current Chat", use_container_width=True):
            st.session_state.sessions[st.session_state.current_session] = []
            st.rerun()

    # --- Main Chat Panel ---
    # Custom header with logo
    st.markdown("""
    <div class="main-header">
        <div class="logo-container">
            <img src="data:image/png;base64,{}" width="60" height="60" style="margin-right: 15px;">
            <h1 style="margin: 0; font-size: 2.5em; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);">
                Occidental Petroleum Corporation (OXY) AI Assistant
            </h1>
        </div>
        <p style="margin: 5px 0 0 0; opacity: 0.9; font-size: 1.1em;">
            🛡️ Your Maritime Safety & Environmental Compliance Expert
        </p>
    </div>
    """.format(get_logo_base64()), unsafe_allow_html=True)

    # Display chat messages from history
    current_chat = st.session_state.sessions.get(st.session_state.current_session, [])
    
    # If no messages, show welcome message
    if not current_chat:
        with st.chat_message("assistant", avatar="oxylogo.png"):
            st.markdown("""
            <div style="background: linear-gradient(135deg, #f0f8ff 0%, #e6f3ff 100%); 
                        padding: 20px; border-radius: 15px; border: 2px solid #b0e0e6; 
                        text-align: center; margin: 10px 0;">
                <h2 style="color: #4682b4; margin-top: 0;">👋 Welcome to OXY AI Assistant!</h2>
                <p style="color: #2c5282; font-size: 1.1em; margin-bottom: 0;">
                    I'm here to save you time and effort with maritime regulations, environmental guidelines, 
                    and oil & gas operations. Ask me any question you'd like!
                </p>
                <div style="margin-top: 15px;">
                    <span style="background: #87ceeb; color: white; padding: 5px 10px; border-radius: 15px; margin: 0 5px;">🛡️ Safety</span>
                    <span style="background: #4682b4; color: white; padding: 5px 10px; border-radius: 15px; margin: 0 5px;">🌊 Maritime</span>
                    <span style="background: #20b2aa; color: white; padding: 5px 10px; border-radius: 15px; margin: 0 5px;">🌱 Environmental</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

    # Display existing messages
    for message in current_chat:
        avatar = "oxylogo.png" if message["role"] == "assistant" else None
        with st.chat_message(message["role"], avatar=avatar):
            st.markdown(message["content"])
            # Display sources and tools if they exist for assistant messages
            if message["role"] == "assistant":
                sources = message.get("sources")
                tools_used = message.get("tools_used")
                
                if sources:
                    with st.expander("Show Sources"):
                        for i, source in enumerate(sources, 1):
                            if isinstance(source, dict):
                                source_name = source.get("source", "Unknown Source")
                                snippet = source.get("snippet", "No preview available")
                                score = source.get("score")
                                url = source.get("url")
                                
                                st.markdown(f"**📄 Source {i}: {source_name}**")
                                if score is not None:
                                    st.caption(f"Relevance Score: {score:.3f}")
                                if url:
                                    st.caption(f"🔗 [View Source]({url})")
                                st.info(snippet)
                            else:
                                st.info(f"**📄 Source {i}:** {source}")
                            
                            if i < len(sources):
                                st.markdown("---")
                
                if tools_used:
                    tool_display = []
                    for tool in tools_used:
                        if tool == "vector_retrieval":
                            tool_display.append("Knowledge Base")
                        elif tool == "web_search":
                            tool_display.append("Web Search")
                        else:
                            tool_display.append(f"🔧 {tool}")
                    
                    st.markdown(f"**🛠️ Tools Used:** {' • '.join(tool_display)}")

    # Accept user input
    if prompt := st.chat_input("🔍 Ask me anything about maritime regulations, environmental guidelines, or oil & gas operations..."):
        # Add user message to session state
        st.session_state.sessions[st.session_state.current_session].append({"role": "user", "content": prompt})

        # Display user message in chat message container
        with st.chat_message("user"):
            st.markdown(prompt)

        # Display assistant response in chat message container
        with st.chat_message("assistant", avatar="oxylogo.png"):
            # Get complete response with sources from API
            messages = [{"role": msg["role"], "content": msg["content"]} for msg in st.session_state.sessions[st.session_state.current_session]]
            
            # Determine which tools to send based on user settings
            tools_to_use = None if getattr(st.session_state, 'llm_autonomy', True) else st.session_state.tools
            
            # First get the complete response with sources
            api_response = get_api_response_with_sources(messages, tools_to_use)
            
            # Stream the response text
            response = st.write_stream(send_message_streaming(messages, tools_to_use))
            
            # Get sources from API response
            sources = api_response.get("sources", [])
            tools_used = api_response.get("tools_used", [])
            tool_results_raw = api_response.get("tool_results", [])
            
            # Show generated queries if enabled
            if getattr(st.session_state, 'show_queries', False) and tool_results_raw:
                with st.expander("🔍 Generated Search Queries"):
                    query_count = {"vector_retrieval": 0, "web_search": 0}
                    for tool_result in tool_results_raw:
                        tool_name = tool_result.get("tool", "unknown")
                        query = tool_result.get("query", "")
                        if query:
                            query_count[tool_name] += 1
                            icon = "📚" if tool_name == "vector_retrieval" else "🌐"
                            st.text(f"{icon} {tool_name.replace('_', ' ').title()} #{query_count[tool_name]}: {query}")
            
            # If no tools_used from API, fall back to selected tools
            if not tools_used and st.session_state.tools:
                tools_used = []
                if "vector_retrieval" in st.session_state.tools:
                    tools_used.append("VectorDB")
                if "web_search" in st.session_state.tools:
                    tools_used.append("WebSearch")
            
            # Display sources and tools after the stream is complete
            if sources:
                with st.expander("Show Sources"):
                    for i, source in enumerate(sources, 1):
                        # Handle different source formats from the API
                        if isinstance(source, dict):
                            source_name = source.get("source", "Unknown Source")
                            snippet = source.get("snippet", "No preview available")
                            score = source.get("score")
                            url = source.get("url")
                            
                            # Create a nice display for each source
                            st.markdown(f"**📄 Source {i}: {source_name}**")
                            if score is not None:
                                st.caption(f"Relevance Score: {score:.3f}")
                            if url:
                                st.caption(f"🔗 [View Source]({url})")
                            st.info(snippet)
                            
                        else:
                            # If source is just a string
                            st.info(f"**📄 Source {i}:** {source}")
                        
                        # Add separator between sources
                        if i < len(sources):
                            st.markdown("---")
                
            if tools_used:
                # Create a nice display for tools used
                tool_display = []
                for tool in tools_used:
                    if tool == "vector_retrieval":
                        tool_display.append("Knowledge Base")
                    elif tool == "web_search":
                        tool_display.append("Web Search")
                    else:
                        tool_display.append(f"🔧 {tool}")
                
                st.markdown(f"**🛠️ Tools Used:** {' • '.join(tool_display)}")

        # Add assistant response to session state
        st.session_state.sessions[st.session_state.current_session].append({
            "role": "assistant",
            "content": response,
            "sources": sources if sources else None,
            "tools_used": tools_used if tools_used else None
        })

if __name__ == "__main__":
    main()
