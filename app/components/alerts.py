"""
Alert components for displaying messages
"""
import streamlit as st
from app.core.config import AppConfig
from typing import Optional


def render_success_alert(message: str, title: Optional[str] = None):
    """
    Render a success alert message
    
    Args:
        message: Alert message
        title: Optional alert title
    
    Example:
        render_success_alert("Image téléchargée avec succès!")
    """
    if title:
        st.success(f"**{title}**\n\n{message}")
    else:
        st.success(message)


def render_error_alert(message: str, title: Optional[str] = None):
    """
    Render an error alert message
    
    Args:
        message: Alert message
        title: Optional alert title
    
    Example:
        render_error_alert("Erreur lors du téléchargement")
    """
    if title:
        st.error(f"**{title}**\n\n{message}")
    else:
        st.error(message)


def render_warning_alert(message: str, title: Optional[str] = None):
    """
    Render a warning alert message
    
    Args:
        message: Alert message
        title: Optional alert title
    
    Example:
        render_warning_alert("Fichier volumineux, traitement peut être lent")
    """
    if title:
        st.warning(f"**{title}**\n\n{message}")
    else:
        st.warning(message)


def render_info_alert(message: str, title: Optional[str] = None):
    """
    Render an info alert message
    
    Args:
        message: Alert message
        title: Optional alert title
    
    Example:
        render_info_alert("Utilisez des images de bonne qualité pour de meilleurs résultats")
    """
    if title:
        st.info(f"**{title}**\n\n{message}")
    else:
        st.info(message)


def render_custom_alert(
    message: str,
    alert_type: str = "info",
    icon: str = "ℹ️",
    title: Optional[str] = None
):
    """
    Render a custom styled alert
    
    Args:
        message: Alert message
        alert_type: Alert type ("success", "error", "warning", "info")
        icon: Icon emoji
        title: Optional alert title
    
    Example:
        render_custom_alert("Nouvelle fonctionnalité disponible!", "success", "🎉")
    """
    colors = {
        "success": AppConfig.SUCCESS_COLOR,
        "error": AppConfig.ERROR_COLOR,
        "warning": AppConfig.WARNING_COLOR,
        "info": AppConfig.PRIMARY_COLOR
    }
    
    color = colors.get(alert_type, AppConfig.PRIMARY_COLOR)
    display_title = title or alert_type.capitalize()
    
    alert_html = f"""
    <div style='padding: 15px 20px; border-radius: 8px; background: {color}15; 
                border-left: 4px solid {color}; margin: 10px 0;'>
        <div style='display: flex; align-items: center; gap: 10px;'>
            <span style='font-size: 1.2rem;'>{icon}</span>
            <div>
                <div style='font-weight: bold; color: {color}; margin-bottom: 5px;'>{display_title}</div>
                <div style='color: #4b5563;'>{message}</div>
            </div>
        </div>
    </div>
    """
    
    st.markdown(alert_html, unsafe_allow_html=True)










