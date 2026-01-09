"""
Recommendations page with form interface
"""
import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.chatbot.recommendation_engine import RecommendationEngine
from src.logger import setup_logger

logger = setup_logger(__name__)

def show_recommendations():
    """Display recommendations page with form"""
    st.markdown("""
    <div style='text-align: center; padding: 20px 0;'>
        <h1 style='font-size: 2.5rem; margin: 0; background: linear-gradient(135deg, #667eea, #764ba2); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>
            🎯 Recommandations de Voitures
        </h1>
        <p style='font-size: 1.1rem; color: #4b5563; margin-top: 10px;'>
            Trouvez la voiture idéale selon vos critères
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize recommendation engine
    if "recommendation_engine" not in st.session_state:
        st.session_state.recommendation_engine = RecommendationEngine()
    
    engine = st.session_state.recommendation_engine
    
    # Default values (used if user doesn't change them)
    DEFAULT_MAX_PRICE = 30000
    DEFAULT_MIN_MPG = 30
    DEFAULT_MIN_HORSEPOWER = 100
    DEFAULT_MIN_SEATS = 5
    
    # Create form for criteria
    with st.form("recommendation_form", clear_on_submit=False):
        st.markdown("### 📋 Critères de recherche")
        st.caption("💡 Les valeurs par défaut sont utilisées. Mettez 0 pour ignorer un critère (aucune contrainte).")
        
        col1, col2 = st.columns(2)
        
        with col1:
            max_price = st.number_input(
                "💰 Budget maximum (€)",
                min_value=0,
                max_value=200000,
                value=DEFAULT_MAX_PRICE,
                step=1000,
                help="Prix maximum que vous souhaitez payer (mettez 0 pour aucune limite)"
            )
            
            min_mpg = st.number_input(
                "⛽ Consommation minimale (MPG)",
                min_value=0,
                max_value=200,
                value=DEFAULT_MIN_MPG,
                step=1,
                help="Consommation minimale souhaitée (mettez 0 pour aucune contrainte)"
            )
            
            min_horsepower = st.number_input(
                "⚡ Puissance minimale (CV)",
                min_value=0,
                max_value=1000,
                value=DEFAULT_MIN_HORSEPOWER,
                step=10,
                help="Puissance minimale souhaitée (mettez 0 pour aucune contrainte)"
            )
        
        with col2:
            category = st.selectbox(
                "🚗 Catégorie",
                options=["", "hatchback", "sedan", "suv", "coupe", "wagon", "convertible", "minivan", "pickup"],
                help="Type de voiture recherché (laissez vide si non pertinent)"
            )
            
            min_seats = st.number_input(
                "👥 Nombre de places minimum",
                min_value=0,
                max_value=9,
                value=DEFAULT_MIN_SEATS,
                step=1,
                help="Nombre minimum de places nécessaires (mettez 0 pour aucune contrainte)"
            )
            
            fuel_type = st.selectbox(
                "⛽ Type de carburant",
                options=["", "hybrid", "electric", "diesel", "regular unleaded", "premium unleaded"],
                help="Type de carburant préféré (laissez vide si non pertinent)"
            )
        
        use_cases = st.multiselect(
            "🎯 Cas d'usage",
            options=["économique", "city", "family", "sport", "outdoor", "luxury", "commute"],
            help="Sélectionnez les cas d'usage qui vous intéressent (laissez vide si non pertinent)"
        )
        
        submitted = st.form_submit_button("🔍 Rechercher", use_container_width=True)
    
    # Process form submission
    if submitted:
        # Build criteria dictionary
        # Use default values if not changed, but ignore if user explicitly sets to 0
        criteria = {}
        
        # Add max_price if not 0 (0 means no constraint)
        if max_price > 0:
            criteria["max_price"] = float(max_price)
        
        # Add min_mpg if not 0 (0 means no constraint)
        if min_mpg > 0:
            criteria["min_mpg"] = float(min_mpg)
        
        # Add min_horsepower if not 0 (0 means no constraint)
        if min_horsepower > 0:
            criteria["min_horsepower"] = float(min_horsepower)
        
        # Add category if user selected one (not empty)
        if category:
            criteria["category"] = category
        
        # Add min_seats if not 0 (0 means no constraint)
        if min_seats > 0:
            criteria["min_seats"] = int(min_seats)
        
        # Add fuel_type if user selected one (not empty)
        if fuel_type:
            criteria["fuel_type"] = fuel_type
        
        # Add use_cases if user selected at least one
        if use_cases:
            criteria["use_cases"] = use_cases
        
        if not criteria:
            st.warning("⚠️ Veuillez remplir au moins un critère de recherche (ou laissez les valeurs par défaut).")
        else:
            # Show loading spinner
            with st.spinner("🔍 Recherche de voitures correspondant à vos critères..."):
                # Perform dynamic matching
                matches = engine.match_cars_by_criteria(criteria, limit=20)
            
            if matches:
                st.success(f"✅ {len(matches)} voiture(s) trouvée(s) correspondant à vos critères")
                
                # Display results
                st.markdown("---")
                st.markdown("### 🏆 Résultats (triés par pertinence)")
                
                # Create tabs for different views
                tab1, tab2 = st.tabs(["📊 Vue détaillée", "📋 Vue compacte"])
                
                with tab1:
                    # Detailed view with cards
                    for i, match in enumerate(matches, 1):
                        medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"#{i}"
                        
                        with st.container():
                            col1, col2, col3 = st.columns([3, 2, 1])
                            
                            with col1:
                                st.markdown(f"### {medal} {match['brand']} {match['model']}")
                                
                                # Key specifications
                                specs_cols = st.columns(3)
                                with specs_cols[0]:
                                    if match.get("price"):
                                        # Format price as integer without decimal points
                                        price_int = int(match['price'])
                                        st.metric("💰 Prix", f"{price_int}€")
                                with specs_cols[1]:
                                    if match.get("mpg"):
                                        st.metric("⛽ MPG", f"{match['mpg']}")
                                with specs_cols[2]:
                                    if match.get("horsepower"):
                                        st.metric("⚡ Puissance", f"{match['horsepower']} CV")
                                
                                # Additional details
                                details = []
                                if match.get("year"):
                                    details.append(f"Année: {match['year']}")
                                if match.get("category"):
                                    details.append(f"Catégorie: {match['category']}")
                                if match.get("seats"):
                                    details.append(f"Places: {match['seats']}")
                                if match.get("fuel_type"):
                                    details.append(f"Carburant: {match['fuel_type']}")
                                
                                if details:
                                    st.caption(" • ".join(details))
                                
                                # Match details
                                if match.get("match_details"):
                                    with st.expander("📋 Détails de correspondance"):
                                        for key, value in match["match_details"].items():
                                            st.write(f"**{key.replace('_', ' ').title()}**: {value}")
                            
                            st.markdown("---")
                
                with tab2:
                    # Compact table view
                    import pandas as pd
                    
                    # Prepare data for table
                    table_data = []
                    for i, match in enumerate(matches, 1):
                        # Format price as integer without decimal points
                        price_display = "N/A"
                        if match.get("price"):
                            price_int = int(match['price'])
                            price_display = f"{price_int}"
                        
                        table_data.append({
                            "Rang": i,
                            "Marque": match["brand"],
                            "Modèle": match["model"],
                            "Prix (€)": price_display,
                            "MPG": match.get("mpg", "N/A"),
                            "Puissance (CV)": match.get("horsepower", "N/A"),
                            "Catégorie": match.get("category", "N/A"),
                            "Places": match.get("seats", "N/A")
                        })
                    
                    df = pd.DataFrame(table_data)
                    st.dataframe(df, use_container_width=True, hide_index=True)
                
                # Summary statistics
                st.markdown("---")
                st.markdown("### 📊 Statistiques des résultats")
                
                stat_cols = st.columns(3)
                with stat_cols[0]:
                    prices = [m.get("price") for m in matches if m.get("price")]
                    if prices:
                        avg_price = sum(prices) / len(prices)
                        # Format as integer without decimal points
                        avg_price_int = int(avg_price)
                        st.metric("Prix moyen", f"{avg_price_int}€")
                    else:
                        st.metric("Prix moyen", "N/A")
                with stat_cols[1]:
                    mpgs = [m.get("mpg") for m in matches if m.get("mpg")]
                    if mpgs:
                        avg_mpg = sum(mpgs) / len(mpgs)
                        st.metric("MPG moyen", f"{avg_mpg:.1f}")
                    else:
                        st.metric("MPG moyen", "N/A")
                with stat_cols[2]:
                    st.metric("Nombre de résultats", len(matches))
            else:
                st.warning("⚠️ Aucune voiture trouvée correspondant à vos critères. Essayez d'élargir vos critères de recherche.")
                
                # Suggest adjustments
                st.info("💡 Suggestions :\n"
                       "- Augmentez votre budget maximum\n"
                       "- Réduisez la consommation minimale\n"
                       "- Essayez une autre catégorie\n"
                       "- Réduisez le nombre de places minimum")
    
    # Show help section
    with st.expander("ℹ️ Comment utiliser cette page"):
        st.markdown("""
        **Cette page vous permet de rechercher des voitures selon vos critères précis :**
        
        1. **Budget maximum** : Le prix maximum que vous souhaitez payer
        2. **Consommation minimale** : La consommation minimale souhaitée (en MPG)
        3. **Puissance minimale** : La puissance minimale souhaitée (en CV)
        4. **Catégorie** : Le type de voiture (hatchback, sedan, SUV, etc.)
        5. **Nombre de places** : Le nombre minimum de places nécessaires
        6. **Type de carburant** : Le type de carburant préféré
        7. **Cas d'usage** : Les situations d'utilisation (économique, familiale, sport, etc.)
        
        **Le système calcule la pertinence de chaque voiture** basé sur vos critères.
        Les résultats sont triés par pertinence décroissante (les meilleures correspondances en premier).
        
        💡 **Astuce** : Vous pouvez aussi utiliser le chatbot pour des recommandations en langage naturel !
        """)



