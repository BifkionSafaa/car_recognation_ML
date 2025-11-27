"""
Header + Navbar component for Streamlit app
"""
import streamlit as st
from app.core.config import AppConfig

# Assurer les états
if "user_connected" not in st.session_state:
    st.session_state.user_connected = False
    st.session_state.current_user = None

def render_header(title: str = None, subtitle: str = None):
    """
    Header central (section de présentation)
    """
    title = title or AppConfig.PAGE_TITLE
    subtitle = subtitle or "Détection et classification de voitures avec Intelligence Artificielle"
    
    st.markdown(f"""
    <div style='text-align: center; padding: 40px 0;'>
        <h1 style='font-size: 3.5rem; margin: 0; background: linear-gradient(135deg, {AppConfig.PRIMARY_COLOR}, {AppConfig.SECONDARY_COLOR}); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>
            {AppConfig.PAGE_ICON} {title}
        </h1>
        <p style='font-size: 1.2rem; color: #4b5563; margin-top: 10px;'>
            {subtitle}
        </p>
    </div>
    """, unsafe_allow_html=True)


def render_navbar():
    st.markdown("""
        <style>
        .custom-navbar {
            position: fixed;
            top: 0;
            left: 0;
            z-index: 9999;
            width: 100%;
            background: gray;
            padding: 12px 25px;
            display: flex;
            justify-content: space-between;
            color: white;
            font-size: 18px;
            font-weight: bold;
            border-bottom: 1px solid rgba(255,255,255,0.2);
        }
        body {
            padding-top: 70px;
            margin: 0;
        }
        </style>

        <div class="custom-navbar">
            <div>🚗 Car Recognition System</div>
        </div>
    """, unsafe_allow_html=True)


    # Boutons Streamlit placés dans une ligne invisible
    col1, col2 = st.columns([0.8, 0.2])

    with col2:
        if st.session_state.user_connected:
            if st.button("🚪 Déconnexion"):
                st.session_state.user_connected = False
                st.session_state.current_user = None
                st.rerun()
