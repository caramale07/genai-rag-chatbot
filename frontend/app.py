import streamlit as st
import time
import logging
from utils.api_client import api_client

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="RAG Chatbot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
.chat-message {
    padding: 1rem;
    border-radius: 0.5rem;
    margin-bottom: 1rem;
    display: flex;
}

.chat-message.user {
    background-color: #2b313e;
}

.chat-message.bot {
    background-color: #475063;
}

.chat-message .avatar {
    width: 78px;
}

.chat-message .avatar img {
    max-width: 78px;
    max-height: 78px;
    border-radius: 50%;
    object-fit: cover;
}

.chat-message .message {
    width: 80%;
    padding: 0 1.5rem;
    color: #fff;
}

.stTextInput > div > div > input {
    background-color: #262730;
    color: white;
}
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "backend_status" not in st.session_state:
    st.session_state.backend_status = "unknown"


def check_backend_health():
    """Check if the backend is healthy"""
    health_status = api_client.health_check()
    st.session_state.backend_status = health_status.get("status", "unhealthy")
    return health_status


def display_chat_message(message, is_user=True):
    """Display a chat message with proper styling"""
    message_class = "user" if is_user else "bot"
    avatar = "👤" if is_user else "🤖"
    
    st.markdown(f"""
    <div class="chat-message {message_class}">
        <div class="avatar">
            <div style="font-size: 2rem;">{avatar}</div>
        </div>
        <div class="message">{message}</div>
    </div>
    """, unsafe_allow_html=True)


def main():
    # Title and header
    st.title("🤖 RAG Chatbot")
    st.markdown("Ask me anything! I'll use my knowledge base to provide accurate answers.")
    
    # Sidebar with settings and status
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Backend status
        st.subheader("Backend Status")
        if st.button("Check Backend Health"):
            with st.spinner("Checking backend..."):
                health_status = check_backend_health()
                
        status_color = "🟢" if st.session_state.backend_status == "healthy" else "🔴"
        st.markdown(f"{status_color} Backend: **{st.session_state.backend_status}**")
        
        # Chat parameters
        st.subheader("Chat Parameters")
        max_tokens = st.slider("Max Tokens", 100, 2000, 1000)
        temperature = st.slider("Temperature", 0.0, 1.0, 0.7, 0.1)
        top_p = st.slider("Top P", 0.1, 1.0, 0.9, 0.1)
        
        # Streaming toggle
        use_streaming = st.checkbox("Use Streaming", value=True)
        
        # Clear chat button
        if st.button("Clear Chat History"):
            st.session_state.messages = []
            st.rerun()
    
    # Main chat interface
    # Display chat history
    for message in st.session_state.messages:
        display_chat_message(message["content"], message["role"] == "user")
    
    # Chat input
    if prompt := st.chat_input("Type your message here..."):
        # Check backend health before sending message
        if st.session_state.backend_status != "healthy":
            st.error("Backend is not healthy. Please check the backend status.")
            return
        
        # Add user message to history
        st.session_state.messages.append({"role": "user", "content": prompt})
        display_chat_message(prompt, is_user=True)
        
        # Generate and display bot response
        with st.spinner("Thinking..."):
            if use_streaming:
                # Streaming response
                response_placeholder = st.empty()
                full_response = ""
                
                try:
                    for chunk in api_client.stream_chat_message(
                        message=prompt,
                        max_tokens=max_tokens,
                        temperature=temperature,
                        top_p=top_p
                    ):
                        if chunk:
                            full_response += chunk
                            # Update the placeholder with the current response
                            with response_placeholder.container():
                                display_chat_message(full_response, is_user=False)
                    
                    # Add complete response to history
                    if full_response:
                        st.session_state.messages.append({"role": "assistant", "content": full_response})
                    
                except Exception as e:
                    st.error(f"Error getting streaming response: {str(e)}")
                    logger.error(f"Streaming error: {e}")
            
            else:
                # Regular response
                try:
                    response = api_client.send_chat_message(
                        message=prompt,
                        max_tokens=max_tokens,
                        temperature=temperature,
                        top_p=top_p
                    )
                    
                    if response:
                        st.session_state.messages.append({"role": "assistant", "content": response})
                        display_chat_message(response, is_user=False)
                    else:
                        st.error("Failed to get response from the chatbot.")
                
                except Exception as e:
                    st.error(f"Error getting response: {str(e)}")
                    logger.error(f"Chat error: {e}")
    
    # Footer
    st.markdown("---")
    st.markdown(
        "💡 This chatbot uses Retrieval-Augmented Generation (RAG) to provide accurate, "
        "context-aware responses based on the knowledge base."
    )
    
    # Initial backend health check
    if st.session_state.backend_status == "unknown":
        with st.spinner("Checking backend connection..."):
            check_backend_health()
        st.rerun()


if __name__ == "__main__":
    main()