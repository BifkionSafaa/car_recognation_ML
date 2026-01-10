"""
Home page of the Car Recognition System - Thème bleu professionnel
"""
import streamlit as st

def show_home():
    """Display home page avec thème bleu professionnel"""
    
    # Styles CSS professionnels
    st.markdown("""
    <style>
    .home-header {
        text-align: center;
        padding: 60px 30px;
        background: linear-gradient(135deg, #162447 0%, #2563EB 50%, #162447 100%);
        border-radius: 16px;
        margin-bottom: 40px;
        box-shadow: 0 8px 32px rgba(14, 22, 40, 0.4);
        border: 1px solid rgba(37, 99, 235, 0.3);
    }
    
    .home-header h1 {
        color: #E5E7EB;
        font-size: 3rem;
        font-weight: 700;
        margin: 0;
        letter-spacing: -1px;
    }
    
    .home-header p {
        color: #9CA3AF;
        font-size: 1.2rem;
        margin-top: 15px;
        font-weight: 400;
    }
    
    .feature-card {
        background: #162447;
        border: 1px solid rgba(37, 99, 235, 0.2);
        border-radius: 12px;
        padding: 30px 20px;
        text-align: center;
        transition: all 0.3s ease;
        height: 100%;
    }
    
    .feature-card:hover {
        border-color: #2563EB;
        box-shadow: 0 8px 24px rgba(37, 99, 235, 0.3);
        transform: translateY(-4px);
    }
    
    .feature-card-icon {
        font-size: 3rem;
        margin-bottom: 15px;
    }
    
    .feature-card h3 {
        color: #E5E7EB;
        font-size: 1.4rem;
        font-weight: 600;
        margin: 15px 0;
    }
    
    .feature-card p {
        color: #9CA3AF;
        line-height: 1.6;
        font-size: 0.95rem;
    }
    
    .section-title {
        color: #E5E7EB;
        font-size: 1.8rem;
        font-weight: 600;
        margin: 30px 0 20px 0;
    }
    
    .info-box {
        background: #162447;
        border: 1px solid rgba(37, 99, 235, 0.2);
        border-radius: 10px;
        padding: 20px;
        margin: 15px 0;
    }
    
    .info-box h4 {
        color: #2563EB;
        font-size: 1.1rem;
        font-weight: 600;
        margin: 0 0 10px 0;
    }
    
    .info-box ul {
        color: #9CA3AF;
        margin: 10px 0;
        padding-left: 20px;
    }
    
    .info-box li {
        margin: 8px 0;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Header professionnel
    st.markdown("""
    <div class="home-header">
        <h1>🚗 Car Recognition System</h1>
        <p>Détection et classification de voitures avec Intelligence Artificielle</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Feature cards professionnelles
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class='feature-card'>
            <div class='feature-card-icon'>🔍</div>
            <h3>Détection</h3>
            <p>
                Uploadez des images pour détecter et identifier des voitures avec des modèles IA avancés.
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class='feature-card'>
            <div class='feature-card-icon'>💬</div>
            <h3>Chatbot</h3>
            <p>
                Obtenez des spécifications, des conseils de réparation et des recommandations de voitures.
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class='feature-card'>
            <div class='feature-card-icon'>📊</div>
            <h3>Dashboard</h3>
            <p>
                Visualisez les statistiques et analyses de votre historique de détections.
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Getting started professionnel
    st.markdown("### <span style='color: #F8FAFC; font-weight: 600;'>Guide de Démarrage</span>", unsafe_allow_html=True)
    
    steps_col1, steps_col2 = st.columns([1, 1])
    with steps_col1:
        st.markdown("""
        <div class='info-box'>
            <h4>📸 Étape 1 : Upload d'Image</h4>
            <p style='color: #CBD5E1; margin: 0;'>Allez sur la page Détection et uploadez une image de voiture</p>
        </div>
        """, unsafe_allow_html=True)
    
    with steps_col2:
        st.markdown("""
        <div class='info-box'>
            <h4>📊 Étape 2 : Résultats</h4>
            <p style='color: #CBD5E1; margin: 0;'>Visualisez les voitures détectées, marque, modèle et scores de confiance</p>
        </div>
        """, unsafe_allow_html=True)
    
    steps_col3, steps_col4 = st.columns([1, 1])
    with steps_col3:
        st.markdown("""
        <div class='info-box'>
            <h4>💬 Étape 3 : Chat</h4>
            <p style='color: #CBD5E1; margin: 0;'>Posez des questions sur les voitures détectées ou tout sujet automobile</p>
        </div>
        """, unsafe_allow_html=True)
    
    with steps_col4:
        st.markdown("""
        <div class='info-box'>
            <h4>📜 Étape 4 : Historique</h4>
            <p style='color: #CBD5E1; margin: 0;'>Consultez toutes vos détections et conversations précédentes</p>
        </div>
        """, unsafe_allow_html=True)
