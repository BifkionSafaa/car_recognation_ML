"""
Chatbot page
"""
import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.chatbot.chatbot_core import CarRecognitionChatbot
from app.database import DatabaseManager

def show_chatbot():
    """Display chatbot page"""
    st.markdown("## 💬 Smart Chatbot")
    
    # Initialize chatbot and database
    if "chatbot" not in st.session_state:
        st.session_state.chatbot = CarRecognitionChatbot(DatabaseManager())
    
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    
    chatbot = st.session_state.chatbot
    
    # Display chat history
    st.markdown("### Chat History")
    chat_container = st.container(height=400, border=True)
    
    for message in st.session_state.chat_history:
        if message["role"] == "user":
            with chat_container:
                st.markdown(f"**You:** {message['content']}")
        else:
            with chat_container:
                st.markdown(f"**Bot:** {message['content']}")
    
    # Chat input
    st.markdown("### Your Message")
    
    # Vérifier s'il y a une suggestion du dashboard
    default_value = ""
    if 'chatbot_suggestion' in st.session_state and st.session_state.chatbot_suggestion:
        default_value = st.session_state.chatbot_suggestion
        # Afficher un message informatif
        st.info(f"💡 **Suggestion du Dashboard** : {default_value}")
        # Nettoyer la suggestion après l'avoir utilisée
        suggestion_used = st.session_state.chatbot_suggestion
        st.session_state.chatbot_suggestion = ""  # Nettoyer après affichage
    
    user_input = st.text_input("Type your message:", value=default_value, key="user_input")
    
    col1, col2 = st.columns([3, 1])
    
    with col2:
        send_button = st.button("Send")
    
    if send_button and user_input:
        # Add user message to history
        st.session_state.chat_history.append({
            "role": "user",
            "content": user_input
        })
        
        # Get bot response
        response_dict = chatbot.process_message(user_input)
        bot_response = response_dict["response"]
        
        # Add bot response to history
        st.session_state.chat_history.append({
            "role": "bot",
            "content": bot_response
        })
        
        st.rerun()
    
    # Quick help
    st.markdown("---")
    st.markdown("### Quick Tips")
    st.info("""
    Ask me about:
    - Car specifications: "Tell me about Toyota Corolla"
    - Repairs: "My car won't start"
    - Recommendations: "What are the best fuel-efficient cars?"
    - Image analysis: Upload an image and I'll identify the cars
    """)
