"""
Modern navigation menu component
Replaces st.radio with a custom HTML/CSS menu similar to modern web apps
"""
import streamlit as st
from typing import Dict

def render_modern_navigation(
    nav_options: Dict[str, str], 
    current_page: str, 
    key_prefix: str = "nav"
):
    """
    Render a modern navigation menu with icons and sections
    
    Args:
        nav_options: Dictionary of {page_name: icon} or {page_id: label}
        current_page: Currently selected page (page_id)
        key_prefix: Prefix for button keys (e.g., "admin" or "user")
    """
    
    # Detect if nav_options is {page_id: label} or {label: page_id}
    # For admin: {"Adashboard": "📊 Dashboard"} → page_id: label
    # For user: {"Home": "🏠"} → page_name: icon
    
    # Auto-detect format based on first item
    first_key = list(nav_options.keys())[0]
    first_val = list(nav_options.values())[0]
    
    # If value looks like an emoji (1-2 chars), it's user format
    is_user_format = len(first_val) <= 2
    
    # CSS moderne pour le menu
    st.markdown("""
    <style>
    /* Titres de section */
    .nav-section-title {
        padding: 8px 16px 4px 16px;
        font-size: 11px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 1.2px;
        color: #64748b !important;
        margin: 4px 0 2px 0 !important;
    }
    
    /* Divider */
    .nav-divider {
        height: 1px;
        background: rgba(226, 232, 240, 0.5) !important;
        margin: 8px 16px !important;
        border: none;
    }
    
    /* Wrapper pour boutons */
    .nav-button-wrapper {
        width: 100%;
        margin: 2px 0 !important;
        padding: 0 !important;
    }
    
    /* Styles des boutons Streamlit */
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
        color: #1e293b !important;
        font-size: 14px !important;
        font-weight: 500 !important;
        transition: all 0.2s ease !important;
        box-shadow: none !important;
    }
    
    .nav-button-wrapper .stButton > button:hover {
        background: rgba(255, 255, 255, 0.8) !important;
        color: #6366f1 !important;
        transform: translateX(4px) !important;
        border-color: rgba(99, 102, 241, 0.3) !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1) !important;
    }
    
    /* Bouton actif (primary) */
    .nav-button-wrapper .stButton > button[kind="primary"] {
        background: rgba(99, 102, 241, 0.15) !important;
        color: #6366f1 !important;
        font-weight: 600 !important;
        border-left: 3px solid #6366f1 !important;
        box-shadow: 0 0 10px rgba(99, 102, 241, 0.2) !important;
    }
    
    /* Bouton inactif (secondary) */
    .nav-button-wrapper .stButton > button[kind="secondary"] {
        background: rgba(255, 255, 255, 0.6) !important;
        color: #64748b !important;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Définir la variable session_state à utiliser
    state_var = f"{key_prefix}_page"
    
    if is_user_format:
        # Format User: {"Home": "🏠", "Detection": "🔍", ...}
        primary_pages = ["Home", "Detection", "Chatbot", "Dashboard"]
        secondary_pages = ["Recommendations", "Reports", "History", "Aide"]
        
        # Section Navigation Principale
        st.markdown('<div class="nav-section-title">Navigation</div>', unsafe_allow_html=True)
        
        for page_name in primary_pages:
            if page_name in nav_options:
                icon = nav_options[page_name]
                is_active = (page_name == current_page)
                
                st.markdown(f'<div class="nav-button-wrapper">', unsafe_allow_html=True)
                
                if st.button(
                    f"{icon} {page_name}",
                    key=f"{key_prefix}_btn_{page_name}",
                    use_container_width=True,
                    type="primary" if is_active else "secondary"
                ):
                    st.session_state[state_var] = page_name
                    st.rerun()
                
                st.markdown('</div>', unsafe_allow_html=True)
        
        # Divider
        st.markdown('<div class="nav-divider"></div>', unsafe_allow_html=True)
        
        # Section Autres
        st.markdown('<div class="nav-section-title">Autres</div>', unsafe_allow_html=True)
        
        for page_name in secondary_pages:
            if page_name in nav_options:
                icon = nav_options[page_name]
                is_active = (page_name == current_page)
                
                st.markdown(f'<div class="nav-button-wrapper">', unsafe_allow_html=True)
                
                if st.button(
                    f"{icon} {page_name}",
                    key=f"{key_prefix}_btn_{page_name}",
                    use_container_width=True,
                    type="primary" if is_active else "secondary"
                ):
                    st.session_state[state_var] = page_name
                    st.rerun()
                
                st.markdown('</div>', unsafe_allow_html=True)
    
    else:
        # Format Admin: {"Adashboard": "📊 Dashboard", "analytics": "📈 Analytics", ...}
        # On inverse pour avoir {page_id: label}
        
        primary_pages = ["Adashboard", "analytics", "user_manager", "chatbot_manager"]
        secondary_pages = ["reports", "system", "site_settings"]
        
        # Section Admin Principale
        st.markdown('<div class="nav-section-title">Administration</div>', unsafe_allow_html=True)
        
        for page_id in primary_pages:
            if page_id in nav_options:
                label = nav_options[page_id]
                is_active = (page_id == current_page)
                
                st.markdown(f'<div class="nav-button-wrapper">', unsafe_allow_html=True)
                
                if st.button(
                    label,
                    key=f"{key_prefix}_btn_{page_id}",
                    use_container_width=True,
                    type="primary" if is_active else "secondary"
                ):
                    st.session_state[state_var] = page_id
                    st.rerun()
                
                st.markdown('</div>', unsafe_allow_html=True)
        
        # Divider
        st.markdown('<div class="nav-divider"></div>', unsafe_allow_html=True)
        
        # Section Paramètres
        st.markdown('<div class="nav-section-title">Paramètres</div>', unsafe_allow_html=True)
        
        for page_id in secondary_pages:
            if page_id in nav_options:
                label = nav_options[page_id]
                is_active = (page_id == current_page)
                
                st.markdown(f'<div class="nav-button-wrapper">', unsafe_allow_html=True)
                
                if st.button(
                    label,
                    key=f"{key_prefix}_btn_{page_id}",
                    use_container_width=True,
                    type="primary" if is_active else "secondary"
                ):
                    st.session_state[state_var] = page_id
                    st.rerun()
                
                st.markdown('</div>', unsafe_allow_html=True)