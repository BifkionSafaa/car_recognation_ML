"""
Button components for Streamlit app
"""
import streamlit as st
from app.core.config import AppConfig
from typing import Optional, Callable


def render_primary_button(
    label: str,
    key: str,
    icon: str = "",
    on_click: Optional[Callable] = None,
    use_container_width: bool = True
):
    """
    Render a primary button with custom styling
    
    Args:
        label: Button label
        key: Unique button key
        icon: Optional icon emoji
        on_click: Optional callback function
        use_container_width: Use full container width
    
    Example:
        render_primary_button("Télécharger", "btn_download", "⬇️")
    """
    button_label = f"{icon} {label}" if icon else label
    
    # Use Streamlit's native button with custom CSS
    return st.button(
        button_label,
        key=key,
        on_click=on_click,
        use_container_width=use_container_width,
        type="primary"
    )


def render_secondary_button(
    label: str,
    key: str,
    icon: str = "",
    on_click: Optional[Callable] = None,
    use_container_width: bool = False
):
    """
    Render a secondary button with custom styling
    
    Args:
        label: Button label
        key: Unique button key
        icon: Optional icon emoji
        on_click: Optional callback function
        use_container_width: Use full container width
    
    Example:
        render_secondary_button("Annuler", "btn_cancel", "❌")
    """
    button_label = f"{icon} {label}" if icon else label
    
    return st.button(
        button_label,
        key=key,
        on_click=on_click,
        use_container_width=use_container_width,
        type="secondary"
    )


def render_icon_button(icon: str, tooltip: str, key: str, on_click: Optional[Callable] = None):
    """
    Render an icon-only button
    
    Args:
        icon: Icon emoji or text
        tooltip: Tooltip text
        key: Unique button key
        on_click: Optional callback function
    
    Example:
        render_icon_button("🗑️", "Supprimer", "btn_delete")
    """
    return st.button(
        icon,
        key=key,
        on_click=on_click,
        help=tooltip
    )










