import streamlit as st
import pandas as pd
from app.database import DatabaseManager

def show_history():
    st.markdown("## 📜 History")

    if "db_manager" not in st.session_state:
        st.session_state.db_manager = DatabaseManager()

    db = st.session_state.db_manager

    tab1, tab2 = st.tabs(["Detection History", "Chat History"])

    with tab1:
        st.markdown("### Detection History")
        detections = db.get_detection_history()

        if detections:
            df = pd.DataFrame(
                detections,
                columns=["ID", "Image", "Brand", "Model", "Confidence", "Timestamp"]
            )
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No detection history yet.")

    with tab2:
        st.markdown("### Chat History")
        chats = db.get_chat_history()

        if chats:
            df = pd.DataFrame(
                chats,
                columns=["User Message", "Bot Response", "Intent", "Timestamp"]
            )
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No chat history yet.")
