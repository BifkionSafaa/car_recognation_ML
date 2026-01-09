"""
History page
"""
import streamlit as st
import sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.database import DatabaseManager

def show_history():
    """Display history page"""
    st.markdown("## 📜 History")
    
    # Initialize database
    if "db_manager" not in st.session_state:
        st.session_state.db_manager = DatabaseManager()
    
    db_manager = st.session_state.db_manager
    
    # Tab selection
    tab1, tab2 = st.tabs(["Detection History", "Chat History"])
    
    with tab1:
        st.markdown("### Detection History")
        detections = db_manager.get_detection_history(limit=100)
        
        if detections:
            df = pd.DataFrame(
                detections,
                columns=["ID", "Image", "Brand", "Model", "Confidence", "Timestamp"]
            )
            df["Confidence"] = df["Confidence"].apply(lambda x: f"{x:.0%}")
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No detection history yet.")
    
    with tab2:
        st.markdown("### Chat History")
        chat_history = db_manager.get_chat_history(limit=100)
        
        if chat_history:
            df = pd.DataFrame(
                chat_history,
                columns=["User Message", "Bot Response", "Intent", "Timestamp"]
            )
            st.dataframe(df, use_container_width=True, height=500)
        else:
            st.info("No chat history yet.")
