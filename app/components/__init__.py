"""
UI Components for Streamlit application
Reusable components library for consistent UI across the app
"""
# Core components
from app.components.header import render_header
from app.components.sidebar import render_sidebar
from app.components.cards import render_feature_card, render_info_card, render_stat_card

# Metric components
from app.components.metrics import render_metric_card, render_simple_metric

# Button components
from app.components.buttons import render_primary_button, render_secondary_button, render_icon_button

# Loading components
from app.components.loaders import render_loading_spinner, render_progress_bar, render_loading_placeholder

# Alert components
from app.components.alerts import (
    render_success_alert, render_error_alert, render_warning_alert,
    render_info_alert, render_custom_alert
)

# Table components
from app.components.tables import render_data_table, render_simple_table

__all__ = [
    # Core
    'render_header',
    'render_sidebar',
    'render_feature_card',
    'render_info_card',
    'render_stat_card',
    # Metrics
    'render_metric_card',
    'render_simple_metric',
    # Buttons
    'render_primary_button',
    'render_secondary_button',
    'render_icon_button',
    # Loaders
    'render_loading_spinner',
    'render_progress_bar',
    'render_loading_placeholder',
    # Alerts
    'render_success_alert',
    'render_error_alert',
    'render_warning_alert',
    'render_info_alert',
    'render_custom_alert',
    # Tables
    'render_data_table',
    'render_simple_table'
]
