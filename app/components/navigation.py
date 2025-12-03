"""
Modern navigation menu component
Replaces st.radio with a custom HTML/CSS menu similar to modern web apps
"""
import streamlit as st
from typing import Dict

def render_modern_navigation(nav_options: Dict[str, str], current_page: str):
    """
    Render a modern navigation menu with icons and sections
    Similar to the image provided - clean vertical menu with sections
    
    Args:
        nav_options: Dictionary of {page_name: icon}
        current_page: Currently selected page
    """
    # Inject CSS simple et propre pour le menu
    st.markdown("""
    <style>
    /* Titres de section - espacement réduit */
    .nav-section-title {
        padding: 8px 16px 4px 16px;
        font-size: 11px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 1.2px;
        color: #64748b !important;
        margin: 4px 0 2px 0 !important;
    }
    
    /* Divider - espacement réduit */
    .nav-divider {
        height: 1px;
        background: rgba(226, 232, 240, 0.5) !important;
        margin: 4px 16px !important;
        border: none;
    }
    
    /* Wrapper pour boutons - espacement minimal */
    .nav-button-wrapper {
        width: 100%;
        margin: 0 !important;
        padding: 0 !important;
    }
    
    /* Styles pour boutons Streamlit dans wrapper - espacement réduit */
    .nav-button-wrapper .stButton {
        margin: 0 !important;
        padding: 0 !important;
    }
    
    .nav-button-wrapper .stButton > button {
        width: 100% !important;
        text-align: left !important;
        padding: 10px 16px !important;
        margin: 0 !important;
        border-radius: 8px !important;
        border: 1px solid rgba(226, 232, 240, 0.5) !important;
        background: rgba(255, 255, 255, 0.6) !important;
        backdrop-filter: blur(10px) !important;
        -webkit-backdrop-filter: blur(10px) !important;
        color: #1e293b !important;
        font-size: 14px !important;
        font-weight: 500 !important;
        transition: all 0.2s ease !important;
        box-shadow: none !important;
    }
    
    .nav-button-wrapper .stButton > button:hover {
        background: rgba(255, 255, 255, 0.8) !important;
        backdrop-filter: blur(12px) !important;
        -webkit-backdrop-filter: blur(12px) !important;
        color: #6366f1 !important;
        transform: translateX(4px) !important;
        border-color: rgba(99, 102, 241, 0.3) !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1) !important;
    }
    
    /* Bouton actif (primary) */
    .nav-button-wrapper .stButton > button[kind="primary"] {
        background: rgba(99, 102, 241, 0.15) !important;
        backdrop-filter: blur(12px) !important;
        -webkit-backdrop-filter: blur(12px) !important;
        color: #6366f1 !important;
        font-weight: 600 !important;
        border-left: 3px solid #6366f1 !important;
        border-color: rgba(99, 102, 241, 0.3) !important;
        box-shadow: 0 0 10px rgba(99, 102, 241, 0.2) !important;
    }
    
    /* Bouton inactif (secondary) */
    .nav-button-wrapper .stButton > button[kind="secondary"] {
        background: rgba(255, 255, 255, 0.6) !important;
        backdrop-filter: blur(10px) !important;
        -webkit-backdrop-filter: blur(10px) !important;
        color: #64748b !important;
    }
    
    /* Forcer couleur sur enfants */
    .nav-button-wrapper .stButton > button * {
        color: inherit !important;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Group navigation items into sections (like in the image)
    primary_pages = ["Home", "Detection", "Chatbot", "Dashboard"]
    secondary_pages = ["Recommendations", "Reports", "History", "Aide", "Test Colors"]
    
    # Primary Navigation Section
    st.markdown('<div class="nav-section-title">Navigation</div>', unsafe_allow_html=True)
    
    for page_name in primary_pages:
        if page_name in nav_options:
            icon = nav_options[page_name]
            is_active = (page_name == current_page)
            
            # Utiliser st.button mais avec un wrapper CSS personnalisé
            button_key = f"nav_btn_{page_name}"
            button_label = f"{icon} {page_name}"
            
            # Wrapper avec div personnalisé pour forcer les styles
            st.markdown(f'<div class="nav-button-wrapper" data-page="{page_name}">', unsafe_allow_html=True)
            
            if st.button(
                button_label,
                key=button_key,
                use_container_width=True,
                type="primary" if is_active else "secondary"
            ):
                st.session_state.page = page_name
                st.rerun()
            
            st.markdown('</div>', unsafe_allow_html=True)
    
    # Divider
    st.markdown('<div class="nav-divider"></div>', unsafe_allow_html=True)
    
    # Secondary Navigation Section
    st.markdown('<div class="nav-section-title">Autres</div>', unsafe_allow_html=True)
    
    for page_name in secondary_pages:
        if page_name in nav_options:
            icon = nav_options[page_name]
            is_active = (page_name == current_page)
            
            # Utiliser st.button mais avec un wrapper CSS personnalisé
            button_key = f"nav_btn_{page_name}"
            button_label = f"{icon} {page_name}"
            
            # Wrapper avec div personnalisé pour forcer les styles
            st.markdown(f'<div class="nav-button-wrapper" data-page="{page_name}">', unsafe_allow_html=True)
            
            if st.button(
                button_label,
                key=button_key,
                use_container_width=True,
                type="primary" if is_active else "secondary"
            ):
                st.session_state.page = page_name
                st.rerun()
            
            st.markdown('</div>', unsafe_allow_html=True)

