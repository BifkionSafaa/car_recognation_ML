"""
History page - Thème bleu professionnel
"""
import streamlit as st
import pandas as pd
from app.database import DatabaseManager

# Styles professionnels
st.markdown("""
<style>
.history-header {
    background: linear-gradient(135deg, #162447 0%, #2563EB 50%, #162447 100%);
    padding: 25px;
    border-radius: 12px;
    color: #E5E7EB;
    text-align: center;
    margin-bottom: 30px;
    box-shadow: 0 4px 16px rgba(14, 22, 40, 0.4);
    border: 1px solid rgba(37, 99, 235, 0.3);
}

.history-header h2 {
    color: #E5E7EB;
    font-size: 2rem;
    font-weight: 700;
    margin: 0;
}

.section-title {
    color: #E5E7EB;
    font-size: 1.4rem;
    font-weight: 600;
    margin: 20px 0 15px 0;
}
</style>
""", unsafe_allow_html=True)

def show_history():
    """Display history page avec thème bleu professionnel"""
    
    st.markdown("""
    <div class="history-header">
        <h2>📜 Historique</h2>
        <p style='color: #CBD5E1; margin: 10px 0 0 0;'>Consultez vos détections et conversations</p>
    </div>
    """, unsafe_allow_html=True)

    if "db_manager" not in st.session_state:
        st.session_state.db_manager = DatabaseManager()

    db = st.session_state.db_manager

    tab1, tab2 = st.tabs(["🔍 Historique des Détections", "💬 Historique des Conversations"])

    with tab1:
        st.markdown("### <span class='section-title'>Historique des Détections</span>", unsafe_allow_html=True)
        detections = db.get_detection_history()

        if detections:
            df = pd.DataFrame(
                detections,
                columns=["ID", "Image", "Brand", "Model", "Confidence", "Timestamp"]
            )
            st.dataframe(df, use_container_width=True, height=400)
        else:
            st.info("📭 Aucun historique de détection pour le moment.")

    with tab2:
        st.markdown("### <span class='section-title'>Historique des Conversations</span>", unsafe_allow_html=True)
        chats = db.get_chat_history()

        if chats:
            df = pd.DataFrame(
                chats,
                columns=["User Message", "Bot Response", "Intent", "Timestamp"]
            )
            st.dataframe(df, use_container_width=True, height=400)
        else:
            st.info("📭 Aucun historique de conversation pour le moment.")
