"""
Home page of the Car Recognition System
"""
import streamlit as st

def show_home():
    """Display home page"""
    st.markdown("""
    <div style='text-align: center; padding: 40px 0;'>
        <h1 style='font-size: 3.5rem; margin: 0; background: linear-gradient(135deg, #6366f1, #8b5cf6); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; color: #6366f1;'>
            🚗 Car Recognition System
        </h1>
        <p style='font-size: 1.2rem; color: #64748b; margin-top: 10px;'>
            Détection et classification de voitures avec Intelligence Artificielle
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Feature cards with hover effects
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class='card' style='text-align: center; padding: 30px;'>
            <div style='font-size: 3rem; margin-bottom: 15px;'>🔍</div>
            <h3 style='color: #6366f1; margin: 15px 0;'>Détection</h3>
            <p style='color: #64748b; line-height: 1.6;'>
                Uploadez des images pour détecter et identifier des voitures avec des modèles IA avancés.
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class='card' style='text-align: center; padding: 30px;'>
            <div style='font-size: 3rem; margin-bottom: 15px;'>💬</div>
            <h3 style='color: #6366f1; margin: 15px 0;'>Chatbot</h3>
            <p style='color: #64748b; line-height: 1.6;'>
                Obtenez des spécifications, des conseils de réparation et des recommandations de voitures.
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class='card' style='text-align: center; padding: 30px;'>
            <div style='font-size: 3rem; margin-bottom: 15px;'>📊</div>
            <h3 style='color: #6366f1; margin: 15px 0;'>Dashboard</h3>
            <p style='color: #64748b; line-height: 1.6;'>
                Visualisez les statistiques et analyses de votre historique de détections.
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Features section
    st.markdown("## Key Features")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **Machine Learning Models:**
        - YOLO for real-time car detection
        - CNN for brand and model classification
        - Support for 196+ car models
        """)
    
    with col2:
        st.markdown("""
        **Smart Chatbot:**
        - Multi-mode responses
        - Technical specifications
        - Repair diagnostics
        - Vehicle recommendations
        """)
    
    st.markdown("---")
    
    # Getting started
    st.markdown("## Getting Started")
    st.write("""
    1. **Upload an Image**: Go to the Detection page and upload a car image
    2. **Get Results**: View detected cars, brand, model, and confidence scores
    3. **Chat**: Ask questions about the detected cars or any car-related topics
    4. **Track History**: View all your previous detections and chat conversations
    """)
    
    st.markdown("---")
    
    # Tech stack
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        **Backend:**
        - Python 3.10+
        - TensorFlow/Keras
        - PyTorch (YOLO)
        """)
    
    with col2:
        st.markdown("""
        **Frontend:**
        - Streamlit
        - Web technologies
        - Interactive components
        """)
    
    with col3:
        st.markdown("""
        **Data:**
        - SQLite database
        - JSON knowledge base
        - Car specifications
        """)
