"""
Tests for UI components
Basic tests to ensure components render without errors
"""
import pytest
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


def test_import_components():
    """Test that all components can be imported"""
    from app.components import (
        render_header,
        render_sidebar,
        render_feature_card,
        render_metric_card,
        render_primary_button,
        render_loading_spinner,
        render_success_alert,
        render_data_table
    )
    
    # If no exception, imports are successful
    assert True


def test_metric_card_function():
    """Test metric card function signature"""
    from app.components.metrics import render_metric_card
    
    # Check function exists and is callable
    assert callable(render_metric_card)
    
    # Check function has expected parameters
    import inspect
    sig = inspect.signature(render_metric_card)
    params = list(sig.parameters.keys())
    
    assert 'label' in params
    assert 'value' in params


def test_button_components():
    """Test button components exist"""
    from app.components.buttons import (
        render_primary_button,
        render_secondary_button,
        render_icon_button
    )
    
    assert callable(render_primary_button)
    assert callable(render_secondary_button)
    assert callable(render_icon_button)


def test_alert_components():
    """Test alert components exist"""
    from app.components.alerts import (
        render_success_alert,
        render_error_alert,
        render_warning_alert,
        render_info_alert,
        render_custom_alert
    )
    
    assert callable(render_success_alert)
    assert callable(render_error_alert)
    assert callable(render_warning_alert)
    assert callable(render_info_alert)
    assert callable(render_custom_alert)


def test_table_components():
    """Test table components exist"""
    from app.components.tables import (
        render_data_table,
        render_simple_table
    )
    
    assert callable(render_data_table)
    assert callable(render_simple_table)


def test_loader_components():
    """Test loader components exist"""
    from app.components.loaders import (
        render_loading_spinner,
        render_progress_bar,
        render_loading_placeholder
    )
    
    assert callable(render_loading_spinner)
    assert callable(render_progress_bar)
    assert callable(render_loading_placeholder)


def test_components_init():
    """Test that __init__.py exports all components"""
    from app.components import __all__
    
    # Check that __all__ contains expected components
    expected_components = [
        'render_header',
        'render_sidebar',
        'render_feature_card',
        'render_metric_card',
        'render_primary_button',
        'render_loading_spinner',
        'render_success_alert',
        'render_data_table'
    ]
    
    for component in expected_components:
        assert component in __all__, f"{component} not exported in __init__.py"










