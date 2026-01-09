"""
Metric components for displaying statistics and KPIs
"""
import streamlit as st
from app.core.config import AppConfig
from typing import Optional


def render_metric_card(
    label: str,
    value: str | int | float,
    icon: str = "📊",
    trend: Optional[str] = None,
    color: Optional[str] = None,
    col=None
):
    """
    Render a metric card with value and label
    
    Args:
        label: Metric label
        value: Metric value (will be formatted)
        icon: Icon emoji or text
        trend: Optional trend indicator ("up", "down", or None)
        color: Optional custom color (hex code)
        col: Streamlit column (optional)
    
    Example:
        render_metric_card("Total détections", 150, "🚗", trend="up")
    """
    # Format value
    if isinstance(value, float):
        if value >= 1000:
            formatted_value = f"{value/1000:.1f}K"
        elif value >= 1:
            formatted_value = f"{value:.1f}"
        else:
            formatted_value = f"{value:.2f}"
    else:
        formatted_value = str(value)
    
    # Trend indicator
    trend_html = ""
    if trend == "up":
        trend_html = '<span style="color: #10b981; font-size: 0.8rem;">↗️ +12%</span>'
    elif trend == "down":
        trend_html = '<span style="color: #ef4444; font-size: 0.8rem;">↘️ -5%</span>'
    
    # Color
    bg_color = color or AppConfig.PRIMARY_COLOR
    
    card_html = f"""
    <div style='text-align: center; padding: 25px; border-radius: 12px; 
                background: linear-gradient(135deg, {bg_color}, {AppConfig.SECONDARY_COLOR}); 
                color: white; margin: 10px 0; box-shadow: 0 4px 6px rgba(0,0,0,0.1);'>
        <div style='font-size: 2.5rem; margin-bottom: 10px;'>{icon}</div>
        <div style='font-size: 2.5rem; font-weight: bold; margin-bottom: 5px;'>{formatted_value}</div>
        <div style='font-size: 0.95rem; opacity: 0.95; margin-bottom: 5px;'>{label}</div>
        {trend_html}
    </div>
    """
    
    if col:
        with col:
            st.markdown(card_html, unsafe_allow_html=True)
    else:
        st.markdown(card_html, unsafe_allow_html=True)


def render_simple_metric(label: str, value: str | int | float, col=None):
    """
    Render a simple metric (minimal style)
    
    Args:
        label: Metric label
        value: Metric value
        col: Streamlit column (optional)
    
    Example:
        render_simple_metric("Précision", "85%")
    """
    metric_html = f"""
    <div style='padding: 15px; border-radius: 8px; background: #f9fafb; 
                border-left: 4px solid {AppConfig.PRIMARY_COLOR}; margin: 5px 0;'>
        <div style='font-size: 0.85rem; color: #6b7280; margin-bottom: 5px;'>{label}</div>
        <div style='font-size: 1.5rem; font-weight: bold; color: #1f2937;'>{value}</div>
    </div>
    """
    
    if col:
        with col:
            st.markdown(metric_html, unsafe_allow_html=True)
    else:
        st.markdown(metric_html, unsafe_allow_html=True)










