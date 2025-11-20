"""
Main Streamlit application - Car Recognition System
Run with: streamlit run app/app.py
"""
import streamlit as st
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import StateManager for internal state management (improvement)
from app.core.state_manager import StateManager

# Initialize global state (internal improvement - doesn't change display)
StateManager.init_defaults()

# Page configuration
st.set_page_config(
    page_title="Car Recognition System",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Set theme to light for better visibility (or dark if preferred)
# You can change this in Streamlit settings: Settings > Theme

# Initialize session state (ORIGINAL DISPLAY)
if "page" not in st.session_state:
    st.session_state.page = "Home"

# Load custom CSS
css_path = Path(__file__).parent / "assets" / "style.css"
if css_path.exists():
    with open(css_path, "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Sidebar navigation with icons (ORIGINAL DISPLAY)
with st.sidebar:
    st.markdown("""
    <div style='text-align: center; padding: 20px 0;'>
        <h1 style='font-size: 2rem; margin: 0;'>🚗</h1>
        <h2 style='font-size: 1.2rem; margin: 10px 0; color: #667eea;'>Car Recognition</h2>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Navigation with icons
    nav_options = {
        "Home": "🏠",
        "Detection": "🔍",
        "Chatbot": "💬",
        "Dashboard": "📊",
        "History": "📜"
    }
    
    st.markdown("### Navigation")
    page = st.radio(
        "Select a page:",
        list(nav_options.keys()),
        format_func=lambda x: f"{nav_options[x]} {x}",
        label_visibility="collapsed",
        key="nav_radio"
    )
    st.session_state.page = page
    
    st.markdown("---")
    
    # About section
    st.markdown("### ℹ️ À propos")
    st.info(
        "**Système de reconnaissance de voitures**\n\n"
        "Détection et classification de voitures avec IA (YOLO et CNN)."
    )
    
    st.markdown("---")
    
    # Status indicator
    st.markdown("### 📊 Statut")
    st.success("✅ Système opérationnel")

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

# Display selected page
if st.session_state.page in pages:
    pages[st.session_state.page]()
else:
    st.error("Page not found!")
