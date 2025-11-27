"""
Sidebar component for Streamlit app
"""
import streamlit as st
from app.core.config import AppConfig
from app.core.state_manager import StateManager

def render_sidebar():
    """Render application sidebar with navigation"""
    
    # Logo and title
    st.markdown(f"""
    <div style='text-align: center; padding: 20px 0;'>
        <h1 style='font-size: 2rem; margin: 0;'>{AppConfig.PAGE_ICON}</h1>
        <h2 style='font-size: 1.2rem; margin: 10px 0; color: {AppConfig.PRIMARY_COLOR};'>Car Recognition</h2>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Navigation
    st.markdown("### Navigation")
    
    nav_options = AppConfig.get_nav_items()
    current_page = StateManager.get("page", "Home")
    
    # Create navigation buttons
    for page_name, page_info in nav_options.items():
        icon = page_info["icon"]
        label = page_info.get("label", page_name)
        
        # Highlight current page
        if page_name == current_page:
            button_style = f"background-color: {AppConfig.PRIMARY_COLOR}; color: white; padding: 10px; border-radius: 5px; margin: 5px 0;"
        else:
            button_style = "padding: 10px; border-radius: 5px; margin: 5px 0; cursor: pointer;"
        
        if st.button(f"{icon} {label}", key=f"nav_{page_name}", use_container_width=True):
            StateManager.navigate_to(page_name)
    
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
    pipeline = StateManager.get_pipeline()
    if pipeline:
        st.success("✅ Système opérationnel")
        
        # Performance stats (if available)
        if hasattr(pipeline, 'get_performance_stats'):
            stats = pipeline.get_performance_stats()
            if stats and "cache" in stats:
                cache_stats = stats["cache"]
                st.caption(f"Cache: {cache_stats.get('hit_rate', 'N/A')}")
    else:
        st.warning("⚠️ Pipeline non initialisé")









