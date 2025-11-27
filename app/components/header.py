"""
Header component for Streamlit app
"""
import streamlit as st
from app.core.config import AppConfig

def render_header(title: str = None, subtitle: str = None):
    """
    Render application header
    
    Args:
        title: Custom title (default: uses AppConfig)
        subtitle: Custom subtitle
    """
    title = title or AppConfig.PAGE_TITLE
    subtitle = subtitle or "Détection et classification de voitures avec Intelligence Artificielle"
    
    st.markdown(f"""
    <div style='text-align: center; padding: 40px 0;'>
        <h1 style='font-size: 3.5rem; margin: 0; background: linear-gradient(135deg, {AppConfig.PRIMARY_COLOR}, {AppConfig.SECONDARY_COLOR}); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;'>
            {AppConfig.PAGE_ICON} {title}
        </h1>
        <p style='font-size: 1.2rem; color: #4b5563; margin-top: 10px;'>
            {subtitle}
        </p>
    </div>
    """, unsafe_allow_html=True)









