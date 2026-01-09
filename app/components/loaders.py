"""
Loading components for Streamlit app
"""
import streamlit as st
from typing import Optional


def render_loading_spinner(message: str = "Chargement..."):
    """
    Render a loading spinner with message
    
    Args:
        message: Loading message
    
    Example:
        with render_loading_spinner("Traitement de l'image..."):
            # Your code here
            process_image()
    """
    return st.spinner(message)


def render_progress_bar(progress: float, message: Optional[str] = None):
    """
    Render a progress bar
    
    Args:
        progress: Progress value (0.0 to 1.0)
        message: Optional progress message
    
    Example:
        render_progress_bar(0.5, "50% complété")
    """
    if message:
        st.caption(message)
    st.progress(progress)


def render_loading_placeholder(message: str = "Chargement en cours..."):
    """
    Render a loading placeholder (for async operations)
    
    Args:
        message: Loading message
    
    Example:
        placeholder = render_loading_placeholder("Analyse en cours...")
        # Do work
        placeholder.empty()
    """
    return st.empty()










