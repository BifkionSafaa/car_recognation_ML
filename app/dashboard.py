"""
Analytics dashboard page
"""
import streamlit as st
import sys
from pathlib import Path
from collections import Counter

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.database import DatabaseManager

def show_dashboard():
    """Display dashboard page"""
    st.markdown("## 📊 Dashboard")
    
    # Initialize database
    if "db_manager" not in st.session_state:
        st.session_state.db_manager = DatabaseManager()
    
    db_manager = st.session_state.db_manager
    
    # Get detection history
    detections = db_manager.get_detection_history(limit=100)
    
    if not detections:
        st.info("No detection history yet. Start by uploading an image in the Detection page.")
        return
    
    # Statistics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Detections", len(detections))
    
    with col2:
        brands = [d[2] for d in detections]
        st.metric("Unique Brands", len(set(brands)))
    
    with col3:
        models = [d[3] for d in detections]
        st.metric("Unique Models", len(set(models)))
    
    with col4:
        avg_confidence = sum(d[4] for d in detections) / len(detections)
        st.metric("Avg Confidence", f"{avg_confidence:.0%}")
    
    st.markdown("---")
    
    # Brand distribution
    st.markdown("### Brand Distribution")
    brands = [d[2] for d in detections]
    brand_counts = Counter(brands)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.bar_chart(dict(brand_counts))
    
    with col2:
        st.write("**Top Brands:**")
        for brand, count in brand_counts.most_common(10):
            st.write(f"- {brand}: {count}")
    
    st.markdown("---")
    
    # Recent detections
    st.markdown("### Recent Detections")
    
    import pandas as pd
    df = pd.DataFrame(
        detections,
        columns=["ID", "Image", "Brand", "Model", "Confidence", "Timestamp"]
    )
    
    # Format confidence as percentage
    df["Confidence"] = df["Confidence"].apply(lambda x: f"{x:.0%}")
    
    st.dataframe(df, use_container_width=True)
