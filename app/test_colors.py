"""
Test Colors page for the Car Recognition System
Allows testing and previewing color schemes and UI components
"""
import streamlit as st


def show_color_test():
    """Display color testing page"""
    st.markdown("""
    <div style='text-align: center; padding: 20px 0;'>
        <h1 style='font-size: 2.5rem; margin: 0; color: #6366f1;'>🎨 Test des Couleurs</h1>
        <p style='font-size: 1.1rem; color: #64748b; margin-top: 10px;'>
            Prévisualisation des couleurs et composants de l'interface
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Color Palette Section
    st.markdown("## 🎨 Palette de Couleurs")
    
    colors = {
        "Primary": "#6366f1",
        "Secondary": "#8b5cf6",
        "Success": "#10b981",
        "Error": "#ef4444",
        "Warning": "#f59e0b",
        "Info": "#3b82f6",
        "Dark": "#1e293b",
        "Light": "#f8fafc",
        "Gray": "#64748b"
    }
    
    cols = st.columns(3)
    color_items = list(colors.items())
    
    for idx, (name, color) in enumerate(color_items):
        with cols[idx % 3]:
            st.markdown(f"""
            <div style='
                padding: 20px;
                border-radius: 10px;
                background: {color};
                color: white;
                text-align: center;
                margin-bottom: 15px;
                box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            '>
                <h3 style='margin: 0; color: white;'>{name}</h3>
                <p style='margin: 10px 0 0 0; font-size: 0.9rem; opacity: 0.9;'>{color}</p>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Streamlit Components Section
    st.markdown("## 📦 Composants Streamlit")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Messages")
        st.success("✅ Message de succès")
        st.error("❌ Message d'erreur")
        st.warning("⚠️ Message d'avertissement")
        st.info("ℹ️ Message d'information")
    
    with col2:
        st.markdown("### Badges")
        st.markdown("""
        <div style='display: flex; gap: 10px; flex-wrap: wrap;'>
            <span style='padding: 5px 15px; background: #6366f1; color: white; border-radius: 20px; font-size: 0.9rem;'>Primary</span>
            <span style='padding: 5px 15px; background: #10b981; color: white; border-radius: 20px; font-size: 0.9rem;'>Success</span>
            <span style='padding: 5px 15px; background: #ef4444; color: white; border-radius: 20px; font-size: 0.9rem;'>Error</span>
            <span style='padding: 5px 15px; background: #f59e0b; color: white; border-radius: 20px; font-size: 0.9rem;'>Warning</span>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("### Boutons")
        if st.button("Bouton Primary", type="primary"):
            st.success("Bouton primary cliqué!")
        if st.button("Bouton Secondary", type="secondary"):
            st.info("Bouton secondary cliqué!")
    
    st.markdown("---")
    
    # Card Styles Section
    st.markdown("## 🎴 Styles de Cartes")
    
    card_cols = st.columns(3)
    
    with card_cols[0]:
        st.markdown("""
        <div style='
            padding: 20px;
            border-radius: 10px;
            background: linear-gradient(135deg, #6366f1, #8b5cf6);
            color: white;
            box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3);
        '>
            <h3 style='margin: 0 0 10px 0;'>Carte Gradient</h3>
            <p style='margin: 0; opacity: 0.9;'>Style avec dégradé de couleurs</p>
        </div>
        """, unsafe_allow_html=True)
    
    with card_cols[1]:
        st.markdown("""
        <div style='
            padding: 20px;
            border-radius: 10px;
            background: #f8fafc;
            border: 2px solid #e2e8f0;
            color: #1e293b;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        '>
            <h3 style='margin: 0 0 10px 0; color: #6366f1;'>Carte Light</h3>
            <p style='margin: 0; color: #64748b;'>Style avec fond clair</p>
        </div>
        """, unsafe_allow_html=True)
    
    with card_cols[2]:
        st.markdown("""
        <div style='
            padding: 20px;
            border-radius: 10px;
            background: #1e293b;
            color: white;
            box-shadow: 0 4px 12px rgba(0,0,0,0.2);
        '>
            <h3 style='margin: 0 0 10px 0;'>Carte Dark</h3>
            <p style='margin: 0; opacity: 0.9;'>Style avec fond sombre</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Typography Section
    st.markdown("## ✍️ Typographie")
    
    typo_cols = st.columns(2)
    
    with typo_cols[0]:
        st.markdown("""
        ### Titres
        <h1 style='color: #6366f1;'>Titre H1</h1>
        <h2 style='color: #6366f1;'>Titre H2</h2>
        <h3 style='color: #6366f1;'>Titre H3</h3>
        <h4 style='color: #6366f1;'>Titre H4</h4>
        """, unsafe_allow_html=True)
    
    with typo_cols[1]:
        st.markdown("""
        ### Texte
        <p style='color: #1e293b; font-size: 1rem;'>Texte normal</p>
        <p style='color: #64748b; font-size: 0.9rem;'>Texte secondaire</p>
        <p style='color: #6366f1; font-weight: 600;'>Texte en gras</p>
        <p style='color: #10b981; font-style: italic;'>Texte en italique</p>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Interactive Elements Section
    st.markdown("## 🎛️ Éléments Interactifs")
    
    inter_cols = st.columns(3)
    
    with inter_cols[0]:
        st.markdown("### Inputs")
        text_input = st.text_input("Texte", placeholder="Entrez du texte...")
        number_input = st.number_input("Nombre", min_value=0, max_value=100, value=50)
        date_input = st.date_input("Date")
    
    with inter_cols[1]:
        st.markdown("### Sélecteurs")
        select_option = st.selectbox("Selectbox", ["Option 1", "Option 2", "Option 3"])
        multiselect_options = st.multiselect("Multiselect", ["A", "B", "C", "D"])
        slider_value = st.slider("Slider", 0, 100, 50)
    
    with inter_cols[2]:
        st.markdown("### Autres")
        checkbox_value = st.checkbox("Checkbox")
        radio_option = st.radio("Radio", ["Option A", "Option B", "Option C"])
        toggle_value = st.toggle("Toggle")
    
    st.markdown("---")
    
    # Code Display Section
    st.markdown("## 💻 Affichage de Code")
    
    code_cols = st.columns(2)
    
    with code_cols[0]:
        st.markdown("### Code Python")
        st.code("""
def show_color_test():
    st.markdown("# Test Colors")
    st.success("Success!")
    st.error("Error!")
        """, language="python")
    
    with code_cols[1]:
        st.markdown("### Code JSON")
        st.code("""
{
    "primary": "#6366f1",
    "success": "#10b981",
    "error": "#ef4444"
}
        """, language="json")
    
    st.markdown("---")
    
    # Footer
    st.markdown("""
    <div style='text-align: center; padding: 20px 0; color: #64748b;'>
        <p>Page de test pour valider les couleurs et composants de l'interface</p>
        <p>🎨 Utilisez cette page pour vérifier la cohérence visuelle</p>
    </div>
    """, unsafe_allow_html=True)






