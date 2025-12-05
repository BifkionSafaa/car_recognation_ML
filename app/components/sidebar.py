import streamlit as st
from app.core.state_manager import StateManager

sidebar_css = """ 
<style>
[data-testid="stSidebar"] { width: 70px !important; transition: width 0.4s; }
[data-testid="stSidebar"]:hover { width: 260px !important; }
.sidebar-logo { display:flex; align-items:center; justify-content:center; padding:20px 16px; margin-bottom:20px; gap:12px; }
.sidebar-logo-icon { font-size:32px; color:#3b82f6; }
.sidebar-logo-text { font-weight:700;color:#fff;font-size:16px;opacity:0;transition:opacity 0.3s ease;white-space:nowrap;}
[data-testid="stSidebar"]:hover .sidebar-logo-text { opacity:1; }
.sidebar-item { display:flex; align-items:center; padding:16px 14px; margin:6px 8px; border-radius:10px; cursor:pointer; font-size:14px; transition: all 0.3s ease; }
.sidebar-icon { min-width:28px; font-size:20px; display:flex; justify-content:center; }
.sidebar-label { opacity:0; transition: opacity 0.3s ease; margin-left:12px; white-space:nowrap; }
[data-testid="stSidebar"]:hover .sidebar-label { opacity:1; }
</style>
"""

def render_sidebar():
    st.markdown(sidebar_css, unsafe_allow_html=True)
    st.markdown("<script src='https://code.iconify.design/iconify-icon/1.0.8/iconify-icon.min.js'></script>", unsafe_allow_html=True)

    with st.sidebar:
        # Logo
        st.markdown("""
        <div class="sidebar-logo">
            <div class="sidebar-logo-icon"><iconify-icon icon="mdi:car" width="32"></iconify-icon></div>
            <div class="sidebar-logo-text">Car Recognition</div>
        </div>
        """, unsafe_allow_html=True)

        # Navigation avec boutons Streamlit
        nav_items = {
            "Home": "mdi:home",
            "Detection": "mdi:magnify",
            "Chatbot": "mdi:chat",
            "Dashboard": "mdi:view-dashboard",
            "History": "mdi:history"
        }

        current_page = StateManager.get("page", "Home")

        for page, icon in nav_items.items():
            col1, col2 = st.columns([1, 4])
            with col1:
                st.markdown(f'<iconify-icon icon="{icon}" width="20"></iconify-icon>', unsafe_allow_html=True)
            with col2:
                if st.button(page, key=f"btn_{page}"):
                    StateManager.navigate_to(page)
                    st.rerun()  # Changed from st.experimental_rerun() to st.rerun()
