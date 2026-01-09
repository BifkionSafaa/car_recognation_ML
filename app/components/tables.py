"""
Table components for displaying data
"""
import streamlit as st
import pandas as pd
from typing import List, Dict, Optional
from app.core.config import AppConfig


def render_data_table(
    data: pd.DataFrame | List[Dict],
    title: Optional[str] = None,
    show_index: bool = False,
    height: Optional[int] = None
):
    """
    Render a styled data table
    
    Args:
        data: DataFrame or list of dictionaries
        title: Optional table title
        show_index: Show row index
        height: Optional table height in pixels
    
    Example:
        df = pd.DataFrame({"Nom": ["Toyota", "BMW"], "Modèle": ["Camry", "X5"]})
        render_data_table(df, "Liste des voitures")
    """
    if title:
        st.subheader(title)
    
    # Convert list of dicts to DataFrame if needed
    if isinstance(data, list):
        data = pd.DataFrame(data)
    
    # Display table
    if height:
        st.dataframe(
            data,
            use_container_width=True,
            hide_index=not show_index,
            height=height
        )
    else:
        st.dataframe(
            data,
            use_container_width=True,
            hide_index=not show_index
        )


def render_simple_table(data: List[Dict], columns: Optional[List[str]] = None):
    """
    Render a simple table (alternative to dataframe)
    
    Args:
        data: List of dictionaries
        columns: Optional column order
    
    Example:
        data = [{"Nom": "Toyota", "Prix": "25000"}, {"Nom": "BMW", "Prix": "50000"}]
        render_simple_table(data)
    """
    if not data:
        st.info("Aucune donnée à afficher")
        return
    
    # Get columns
    if columns is None:
        columns = list(data[0].keys())
    
    # Create table HTML
    table_html = f"""
    <div style='overflow-x: auto; margin: 10px 0;'>
        <table style='width: 100%; border-collapse: collapse; border: 1px solid #e5e7eb;'>
            <thead>
                <tr style='background: {AppConfig.PRIMARY_COLOR}; color: white;'>
    """
    
    # Header
    for col in columns:
        table_html += f"<th style='padding: 12px; text-align: left; border: 1px solid #e5e7eb;'>{col}</th>"
    
    table_html += """
                </tr>
            </thead>
            <tbody>
    """
    
    # Rows
    for row in data:
        table_html += "<tr>"
        for col in columns:
            value = row.get(col, "")
            table_html += f"<td style='padding: 10px; border: 1px solid #e5e7eb;'>{value}</td>"
        table_html += "</tr>"
    
    table_html += """
            </tbody>
        </table>
    </div>
    """
    
    st.markdown(table_html, unsafe_allow_html=True)










