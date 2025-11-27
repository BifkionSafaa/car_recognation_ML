"""
Card components for Streamlit app
"""
import streamlit as st
from app.core.config import AppConfig

def render_feature_card(icon: str, title: str, description: str, col=None):
    """
    Render a feature card
    
    Args:
        icon: Icon emoji or text
        title: Card title
        description: Card description
        col: Streamlit column (optional)
    """
    card_html = f"""
    <div style='text-align: center; padding: 30px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); background: white; margin: 10px 0;'>
        <div style='font-size: 3rem; margin-bottom: 15px;'>{icon}</div>
        <h3 style='color: {AppConfig.PRIMARY_COLOR}; margin: 15px 0;'>{title}</h3>
        <p style='color: #4b5563; line-height: 1.6;'>
            {description}
        </p>
    </div>
    """
    
    if col:
        with col:
            st.markdown(card_html, unsafe_allow_html=True)
    else:
        st.markdown(card_html, unsafe_allow_html=True)

def render_info_card(title: str, content: str, icon: str = "ℹ️"):
    """
    Render an info card
    
    Args:
        title: Card title
        content: Card content
        icon: Icon emoji
    """
    st.markdown(f"""
    <div style='padding: 20px; border-radius: 10px; background: #f0f9ff; border-left: 4px solid {AppConfig.PRIMARY_COLOR}; margin: 10px 0;'>
        <h4 style='color: {AppConfig.PRIMARY_COLOR}; margin: 0 0 10px 0;'>{icon} {title}</h4>
        <p style='color: #4b5563; margin: 0;'>{content}</p>
    </div>
    """, unsafe_allow_html=True)

def render_stat_card(label: str, value: str, icon: str = "📊"):
    """
    Render a statistics card
    
    Args:
        label: Stat label
        value: Stat value
        icon: Icon emoji
    """
    st.markdown(f"""
    <div style='text-align: center; padding: 20px; border-radius: 10px; background: linear-gradient(135deg, {AppConfig.PRIMARY_COLOR}, {AppConfig.SECONDARY_COLOR}); color: white; margin: 10px 0;'>
        <div style='font-size: 2rem; margin-bottom: 10px;'>{icon}</div>
        <div style='font-size: 2rem; font-weight: bold; margin-bottom: 5px;'>{value}</div>
        <div style='font-size: 0.9rem; opacity: 0.9;'>{label}</div>
    </div>
    """, unsafe_allow_html=True)









