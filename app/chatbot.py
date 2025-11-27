"""
Chatbot page améliorée (UI moderne style ChatGPT/v0)
"""
import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.chatbot.chatbot_core import CarRecognitionChatbot
from app.database import DatabaseManager


def show_chatbot():
    # <CHANGE> Improved professional UI with modern styling
    st.set_page_config(layout="wide", page_title="Smart Car Chatbot")
    
    # <CHANGE> Custom CSS for professional modern design
    st.markdown("""
    <style>
    /* Main container styling */
    .main {
        padding: 0;
    }
    
    /* Chat container styling */
    .chat-container {
        display: flex;
        flex-direction: column;
        height: 100vh;
        background: linear-gradient(135deg, #f5f5f5 0%, #ffffff 100%);
    }
    
    /* Header styling */
    .chat-header {
        background: linear-gradient(135deg, #1e1e2e 0%, #2d2d44 100%);
        color: white;
        padding: 20px;
        text-align: center;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        border-bottom: 1px solid rgba(255,255,255,0.1);
    }
    
    .chat-header h1 {
        margin: 0;
        font-size: 28px;
        font-weight: 600;
    }
    
    /* Messages area */
    .messages-area {
        flex: 1;
        overflow-y: auto;
        padding: 20px;
        background: white;
    }
    
    /* Input area - sticky at bottom */
    .input-area {
        background: white;
        padding: 20px;
        border-top: 1px solid #e0e0e0;
        box-shadow: 0 -2px 10px rgba(0,0,0,0.05);
    }
    
    /* User message styling */
    .user-message {
        display: flex;
        justify-content: flex-end;
        margin: 12px 0;
    }
    
    .user-message-bubble {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 12px 18px;
        border-radius: 18px;
        max-width: 70%;
        word-wrap: break-word;
        box-shadow: 0 2px 8px rgba(102, 126, 234, 0.3);
        font-size: 14px;
        line-height: 1.4;
    }
    
    /* Bot message styling */
    .bot-message {
        display: flex;
        justify-content: flex-start;
        margin: 12px 0;
    }
    
    .bot-message-bubble {
        background: #f0f0f5;
        color: #333;
        padding: 12px 18px;
        border-radius: 18px;
        max-width: 70%;
        word-wrap: break-word;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        font-size: 14px;
        line-height: 1.4;
        border: 1px solid #e5e5ea;
    }
    
    /* Input field styling */
    .stTextInput input {
        border-radius: 12px !important;
        border: 2px solid #e0e0e0 !important;
        padding: 12px 16px !important;
        font-size: 14px !important;
        transition: all 0.3s ease;
    }
    
    .stTextInput input:focus {
        border-color: #667eea !important;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1) !important;
    }
    
    /* Button styling */
    .stButton button {
        border-radius: 10px !important;
        padding: 10px 20px !important;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
        border: none !important;
        font-weight: 600 !important;
        transition: all 0.3s ease;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3) !important;
    }
    
    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(102, 126, 234, 0.4) !important;
    }
    
    /* File uploader styling */
    .stFileUploader {
        border-radius: 10px !important;
    }
    
    /* Info box styling */
    .stInfo {
        background: linear-gradient(135deg, #667eea15 0%, #764ba215 100%);
        border-left: 4px solid #667eea;
        border-radius: 8px;
        padding: 16px;
    }
    
    /* Scrollbar styling */
    ::-webkit-scrollbar {
        width: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: #f1f1f1;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #ccc;
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #999;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # <CHANGE> Header with professional branding
    st.markdown("""
    <div class='chat-header'>
        <h1>🤖 Smart Car Chatbot</h1>
        <p style='margin: 8px 0 0 0; opacity: 0.9; font-size: 14px;'>Your AI Assistant for Car Information & Analysis</p>
    </div>
    """, unsafe_allow_html=True)

    # ... existing code ...
    if "chatbot" not in st.session_state:
        st.session_state.chatbot = CarRecognitionChatbot(DatabaseManager())

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    if "uploaded_image" not in st.session_state:
        st.session_state.uploaded_image = None

    chatbot = st.session_state.chatbot

    # <CHANGE> Messages display area with professional styling
    with st.container():
        st.markdown("<div class='messages-area'>", unsafe_allow_html=True)
        
        if len(st.session_state.chat_history) == 0:
            st.markdown("""
            <div style='text-align: center; padding: 60px 20px; color: #999;'>
                <p style='font-size: 16px; margin-bottom: 10px;'>👋 Welcome to Smart Car Chatbot</p>
                <p style='font-size: 14px;'>Start a conversation or upload an image to get started</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            for msg in st.session_state.chat_history:
                if msg["role"] == "user":
                    st.markdown(f"""
                    <div class='user-message'>
                        <div class='user-message-bubble'>{msg['content']}</div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class='bot-message'>
                        <div class='bot-message-bubble'>{msg['content']}</div>
                    </div>
                    """, unsafe_allow_html=True)
        
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div class='input-area'>", unsafe_allow_html=True)
    
    # <CHANGE> Input bar with integrated image upload button (top layout)
    col1, col2, col3, col4 = st.columns([1, 4, 1, 0.8])
    
    with col1:
        uploaded_file = st.file_uploader(
            "📸",
            type=["jpg", "jpeg", "png"],
            label_visibility="collapsed",
            help="Upload a car image for analysis"
        )
    
    with col2:
        user_input = st.text_input(
            "Type your message...",
            key="chat_input",
            label_visibility="collapsed",
            placeholder="Ask about cars or upload an image..."
        )
    
    with col3:
        send_button = st.button("Send", use_container_width=True)
    
    with col4:
        if uploaded_file is not None:
            st.markdown("✓ Ready", unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)

    # <CHANGE> Image processing when uploaded
    if uploaded_file is not None and st.session_state.uploaded_image != uploaded_file.name:
        st.session_state.uploaded_image = uploaded_file.name
        
        with st.spinner("🔍 Analyzing image..."):
            try:
                result = chatbot.process_image(uploaded_file)
                bot_msg = result.get("response", "Image analyzed successfully.")
            except:
                bot_msg = "⚠ Unable to analyze the image. Please try another one."
        
        st.session_state.chat_history.append({
            "role": "bot",
            "content": bot_msg
        })
        
        st.rerun()

    # <CHANGE> Text message processing
    if send_button and user_input.strip() != "":
        st.session_state.chat_history.append({
            "role": "user",
            "content": user_input
        })

        response_dict = chatbot.process_message(user_input)
        bot_response = response_dict.get("response", "...")

        st.session_state.chat_history.append({
            "role": "bot",
            "content": bot_response
        })

        st.rerun()

    # <CHANGE> Professional tips section
    