"""
Help page for the Car Recognition System
"""
import streamlit as st


def show_help():
    """Display help page with usage instructions - Thème bleu professionnel"""
    
    # Styles CSS professionnels
    st.markdown("""
    <style>
    .help-header {
        text-align: center;
        padding: 50px 30px;
        background: linear-gradient(135deg, #162447 0%, #2563EB 50%, #162447 100%);
        border-radius: 16px;
        margin-bottom: 40px;
        box-shadow: 0 8px 32px rgba(14, 22, 40, 0.4);
        border: 1px solid rgba(37, 99, 235, 0.3);
    }
    
    .help-header h1 {
        color: #E5E7EB;
        font-size: 2.5rem;
        font-weight: 700;
        margin: 0;
        letter-spacing: -0.5px;
    }
    
    .help-header p {
        color: #9CA3AF;
        font-size: 1.1rem;
        margin-top: 12px;
        font-weight: 400;
    }
    
    .help-section {
        background: #162447;
        border: 1px solid rgba(37, 99, 235, 0.2);
        border-radius: 12px;
        padding: 25px;
        margin: 20px 0;
        box-shadow: 0 4px 16px rgba(14, 22, 40, 0.4);
    }
    
    .help-section h3 {
        color: #2563EB;
        font-size: 1.3rem;
        font-weight: 600;
        margin-bottom: 15px;
    }
    
    .help-section p, .help-section li {
        color: #9CA3AF;
        line-height: 1.8;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Header professionnel
    st.markdown("""
    <div class='help-header'>
        <h1>📚 Aide</h1>
        <p>Guide d'utilisation du système de reconnaissance de voitures</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Quick Start Section
    st.markdown("## 🚀 Démarrage rapide")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        ### 1. Détection d'images
        1. Allez sur la page **Detection**
        2. Cliquez sur **"Upload a car image"**
        3. Sélectionnez une image (JPG, PNG, ou BMP)
        4. Visualisez les résultats de détection et classification
        
        **Fonctionnalités :**
        - Détection YOLO en temps réel
        - Classification CNN avec scores de confiance
        - Dessin des boîtes de délimitation
        - Sauvegarde automatique dans la base de données
        """)
    
    with col2:
        st.markdown("""
        ### 2. Chatbot interactif
        1. Naviguez vers la page **Chatbot**
        2. Posez des questions sur les voitures
        3. Ou uploadez une image pour analyse
        
        **Exemples de questions :**
        - "Parle-moi de la Toyota Corolla"
        - "Ma BMW ne démarre pas"
        - "Quelles sont les voitures économes en carburant ?"
        - "Coûts de réparation pour la transmission ?"
        """)
    
    st.markdown("---")
    
    # Features Section
    st.markdown("## ✨ Fonctionnalités principales")
    
    features = [
        {
            "icon": "🔍",
            "title": "Détection",
            "description": "Détection et identification de voitures à partir d'images avec modèles IA (YOLO et CNN)"
        },
        {
            "icon": "💬",
            "title": "Chatbot",
            "description": "Assistant intelligent pour spécifications techniques, diagnostics de réparation et recommandations"
        },
        {
            "icon": "🎯",
            "title": "Recommandations",
            "description": "Recommandations personnalisées basées sur vos critères (budget, consommation, puissance, etc.)"
        },
        {
            "icon": "📊",
            "title": "Dashboard",
            "description": "Statistiques et analyses de vos détections : marques, modèles, confiance moyenne, tendances"
        },
        {
            "icon": "📄",
            "title": "Rapports",
            "description": "Génération de rapports PDF avec analyses détaillées de vos détections"
        },
        {
            "icon": "📜",
            "title": "Historique",
            "description": "Consultation de l'historique des détections et des conversations avec le chatbot"
        }
    ]
    
    cols = st.columns(3)
    for idx, feature in enumerate(features):
        with cols[idx % 3]:
            st.markdown(f"""
            <div style='padding: 20px; border-radius: 10px; background: #f8fafc; margin-bottom: 20px;'>
                <div style='font-size: 2.5rem; text-align: center; margin-bottom: 10px;'>{feature['icon']}</div>
                <h3 style='color: #6366f1; text-align: center; margin: 10px 0;'>{feature['title']}</h3>
                <p style='color: #64748b; text-align: center; line-height: 1.6;'>{feature['description']}</p>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Usage Examples Section
    st.markdown("## 💡 Exemples d'utilisation")
    
    with st.expander("🔍 Détection d'image", expanded=True):
        st.markdown("""
        **Scénario :** Vous avez une photo de voiture et voulez savoir quelle marque et modèle c'est.
        
        1. Allez sur **Detection**
        2. Uploadez votre image
        3. Le système détecte automatiquement :
           - Le nombre de voitures dans l'image
           - La marque et le modèle de chaque voiture
           - Le score de confiance
           - Les boîtes de délimitation dessinées sur l'image
        
        **Résultat :** Les informations sont sauvegardées et apparaissent dans votre historique.
        """)
    
    with st.expander("💬 Utilisation du Chatbot"):
        st.markdown("""
        **Le chatbot peut répondre à plusieurs types de questions :**
        
        - **Spécifications techniques :** "Quelle est la puissance de la BMW M3 ?"
        - **Diagnostics de réparation :** "Ma voiture fait un bruit étrange"
        - **Recommandations :** "Je cherche une voiture économique et fiable"
        - **Comparaisons :** "Compare Toyota Corolla et Honda Civic"
        - **Analyse d'image :** Uploadez une image directement dans le chatbot
        
        **Astuce :** Plus votre question est précise, meilleure sera la réponse !
        """)
    
    with st.expander("🎯 Recommandations personnalisées"):
        st.markdown("""
        **Trouvez la voiture parfaite selon vos critères :**
        
        1. Allez sur **Recommendations**
        2. Remplissez le formulaire avec vos préférences :
           - Budget maximum
           - Consommation minimale (MPG)
           - Puissance minimale (CV)
           - Catégorie (hatchback, sedan, SUV, etc.)
           - Nombre de places
           - Type de carburant
           - Cas d'usage (économique, familiale, sport, etc.)
        3. Cliquez sur **"Rechercher"**
        
        **Résultat :** Liste de voitures triées par score de pertinence.
        """)
    
    st.markdown("---")
    
    # Tips Section
    st.markdown("## 💡 Conseils et astuces")
    
    tips = [
        "📸 **Qualité d'image :** Plus l'image est claire et nette, meilleure sera la détection",
        "🎯 **Questions précises :** Pour le chatbot, soyez spécifique dans vos questions pour de meilleures réponses",
        "📊 **Suivi :** Consultez régulièrement le Dashboard pour voir vos tendances de détection",
        "💾 **Sauvegarde :** Toutes vos détections sont automatiquement sauvegardées",
        "📄 **Rapports :** Générez des rapports PDF pour partager vos analyses"
    ]
    
    for tip in tips:
        st.markdown(f"- {tip}")
    
    st.markdown("---")
    
    # Footer
    st.markdown("""
    <div style='text-align: center; padding: 20px 0; color: #64748b;'>
        <p>Système de reconnaissance de voitures avec Intelligence Artificielle</p>
        <p>🚗 Propulsé par YOLO et CNN (EfficientNetV2)</p>
    </div>
    """, unsafe_allow_html=True)






