"""
Main application - Car Recognition System with Authentication
Run with: streamlit run app/app.py
"""
import streamlit as st
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.state_manager import StateManager

# Initialize global state
StateManager.init_defaults()

# Page configuration
st.set_page_config(
    page_title="Car Recognition System",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Hide Streamlit default header, menu, footer
hide_streamlit_header = """
<style>
header {visibility: hidden;}
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
</style>
"""
st.markdown(hide_streamlit_header, unsafe_allow_html=True)

# Load custom CSS
css_path = Path(__file__).parent / "assets" / "style.css"
if css_path.exists():
    with open(css_path, "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Initialize session state
if "user_connected" not in st.session_state:
    st.session_state.user_connected = False
    st.session_state.current_user = None

# Initialize Database Manager
if "db_manager" not in st.session_state or st.session_state.db_manager is None:
    from app.database import DatabaseManager
    st.session_state.db_manager = DatabaseManager()


# -----------------------------------------
#  🔐 AUTHENTICATION
# -----------------------------------------

if not st.session_state.user_connected:
    st.session_state.page = "Auth"

    from app.auth.login import show_login
    from app.auth.register import show_register
    
    tab1, tab2 = st.tabs(["🔐 Connexion", "✍️ Inscription"])

    with tab1:
        show_login()

    with tab2:
        show_register()

# -----------------------------------------
#  ✅ USER AUTHENTICATED
# -----------------------------------------
else:
    from app.components.sidebar import render_sidebar
    from app.components.header import render_navbar

    # Navbar en haut
    render_navbar()

    # Header au milieu (titre + sous-titre)
   
    
    # Sidebar à gauche
    render_sidebar()

    # Page routing
    from app.home import show_home
    from app.detection import show_detection
    from app.chatbot import show_chatbot
    from app.dashboard import show_dashboard
    from app.history import show_history

    pages = {
        "Home": show_home,
        "Detection": show_detection,
        "Chatbot": show_chatbot,
        "Dashboard": show_dashboard,
        "History": show_history
    }

    current_page = StateManager.get("page", "Home")

    if current_page in pages:
        pages[current_page]()
    else:
        st.error("Page not found!")
