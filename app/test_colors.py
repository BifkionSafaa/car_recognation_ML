"""
Page de test pour les couleurs et styles
Permet de tester visuellement les couleurs et l'effet verre
"""
import streamlit as st

def show_color_test():
    """Page de test pour les couleurs"""
    
    st.title("🎨 Test des Couleurs et Styles")
    st.markdown("---")
    
    # Variables CSS
    st.header("📋 Variables CSS")
    
    colors = {
        "Gray-300": "#A8A9B0",
        "Gray-400": "#8C8D94",
        "Primary": "#667eea",
        "Secondary": "#764ba2",
        "Background Glass": "rgba(42, 44, 52, 0.4)",
        "Background Glass Hover": "rgba(59, 60, 70, 0.5)",
    }
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Couleurs définies")
        for name, color in colors.items():
            st.markdown(f"**{name}:** `{color}`")
    
    with col2:
        st.subheader("Aperçu des couleurs")
        for name, color in colors.items():
            st.markdown(f"""
            <div style="
                background-color: {color};
                padding: 10px;
                margin: 5px 0;
                border-radius: 5px;
                color: {'white' if name in ['Primary', 'Secondary'] else 'black'};
                text-align: center;
            ">{name}</div>
            """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Test de la couleur Gray-400
    st.header("🔍 Test Gray-400 (#8C8D94)")
    
    st.markdown("""
    <div style="
        background-color: #8C8D94;
        padding: 20px;
        border-radius: 10px;
        margin: 20px 0;
        color: white;
        text-align: center;
        font-size: 18px;
        font-weight: bold;
    ">
        Test de la couleur Gray-400 (#8C8D94)
    </div>
    """, unsafe_allow_html=True)
    
    # Test de la couleur Gray-300
    st.header("🔍 Test Gray-300 (#A8A9B0)")
    
    st.markdown("""
    <div style="
        background-color: #A8A9B0;
        padding: 20px;
        border-radius: 10px;
        margin: 20px 0;
        color: white;
        text-align: center;
        font-size: 18px;
        font-weight: bold;
    ">
        Test de la couleur Gray-300 (#A8A9B0) - Couleur du menu
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Test effet verre (glassmorphism)
    st.header("✨ Test Effet Verre (Glassmorphism)")
    
    st.markdown("""
    <div style="
        background: rgba(42, 44, 52, 0.4);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 10px;
        padding: 30px;
        margin: 20px 0;
        color: #A8A9B0;
        text-align: center;
        font-size: 18px;
        font-weight: bold;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    ">
        Effet Verre (Glassmorphism)<br>
        Background: rgba(42, 44, 52, 0.4)<br>
        Backdrop-filter: blur(10px)<br>
        Couleur texte: #A8A9B0
    </div>
    """, unsafe_allow_html=True)
    
    # Test bouton avec effet verre
    st.header("🔘 Test Bouton avec Effet Verre")
    
    st.markdown("""
    <style>
    .test-button {
        background: rgba(42, 44, 52, 0.4) !important;
        backdrop-filter: blur(10px) !important;
        -webkit-backdrop-filter: blur(10px) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 8px !important;
        padding: 12px 24px !important;
        color: #A8A9B0 !important;
        font-size: 14px !important;
        font-weight: 500 !important;
        cursor: pointer !important;
        transition: all 0.2s ease !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1) !important;
        margin: 10px 0 !important;
        display: inline-block !important;
    }
    
    .test-button:hover {
        background: rgba(59, 60, 70, 0.5) !important;
        border-color: rgba(255, 255, 255, 0.2) !important;
        transform: translateX(4px) !important;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15) !important;
    }
    
    .test-button-primary {
        background: rgba(102, 126, 234, 0.25) !important;
        backdrop-filter: blur(12px) !important;
        -webkit-backdrop-filter: blur(12px) !important;
        border-left: 3px solid #667eea !important;
        box-shadow: 0 4px 16px rgba(102, 126, 234, 0.2) !important;
    }
    </style>
    
    <div style="margin: 20px 0;">
        <button class="test-button test-button-primary" onclick="alert('Bouton Primary')">
            🏠 Bouton Primary (Actif)
        </button>
        <br>
        <button class="test-button" onclick="alert('Bouton Secondary')">
            🔍 Bouton Secondary (Inactif)
        </button>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Test dans la sidebar (simulation)
    st.header("📱 Test dans la Sidebar (Simulation)")
    
    st.markdown("""
    <div style="
        background: linear-gradient(180deg, rgba(28, 30, 38, 0.95) 0%, rgba(15, 15, 20, 0.95) 100%);
        padding: 30px;
        border-radius: 10px;
        margin: 20px 0;
    ">
        <div style="
            background: rgba(42, 44, 52, 0.4);
            backdrop-filter: blur(10px);
            -webkit-backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 8px;
            padding: 12px 16px;
            margin: 5px 0;
            color: #A8A9B0;
            font-size: 14px;
        ">
            🏠 Home (Bouton dans sidebar)
        </div>
        <div style="
            background: rgba(102, 126, 234, 0.25);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid rgba(102, 126, 234, 0.3);
            border-left: 3px solid #667eea;
            border-radius: 8px;
            padding: 12px 16px;
            margin: 5px 0;
            color: #A8A9B0;
            font-size: 14px;
            font-weight: 600;
            box-shadow: 0 4px 16px rgba(102, 126, 234, 0.2);
        ">
            🔍 Detection (Bouton actif - Primary)
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Comparaison des couleurs
    st.header("🔬 Comparaison Gray-300 vs Gray-400")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div style="
            background-color: #A8A9B0;
            padding: 30px;
            border-radius: 10px;
            text-align: center;
            color: white;
            font-weight: bold;
        ">
            Gray-300<br>#A8A9B0<br>(Couleur du menu)
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style="
            background-color: #8C8D94;
            padding: 30px;
            border-radius: 10px;
            text-align: center;
            color: white;
            font-weight: bold;
        ">
            Gray-400<br>#8C8D94<br>(Couleur alternative)
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Instructions
    st.header("ℹ️ Instructions")
    st.markdown("""
    1. **Vérifiez la couleur Gray-300 (#A8A9B0)** : C'est la couleur demandée pour le menu
    2. **Vérifiez la couleur Gray-400 (#8C8D94)** : C'est la couleur alternative que vous avez mentionnée
    3. **Vérifiez l'effet verre** : Le fond doit être translucide avec un flou d'arrière-plan
    4. **Comparez avec la sidebar réelle** : Les boutons dans la sidebar doivent avoir la même apparence
    
    **Si les couleurs ne correspondent pas dans la sidebar :**
    - Ouvrez les DevTools (F12)
    - Inspectez un bouton dans la sidebar
    - Vérifiez quels styles sont appliqués
    - Notez les classes CSS réelles utilisées par Streamlit
    """)



