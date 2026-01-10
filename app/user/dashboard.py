"""
Analytics dashboard page - Thème bleu professionnel
"""
import streamlit as st
import sys
from pathlib import Path
from collections import Counter
from datetime import datetime, timedelta
import pandas as pd

# Try to import plotly (optional for Task 15)
try:
    import plotly.express as px
    import plotly.graph_objects as go
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False
    px = None
    go = None

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.database import DatabaseManager
from app.core.state_manager import StateManager
from src.analytics import PredictiveAnalytics, PatternDetector, InsightsGenerator

# Styles professionnels pour le dashboard
st.markdown("""
<style>
.dashboard-header {
    background: linear-gradient(135deg, #162447 0%, #2563EB 50%, #162447 100%);
    padding: 30px;
    border-radius: 12px;
    color: #E5E7EB;
    text-align: center;
    margin-bottom: 30px;
    box-shadow: 0 4px 16px rgba(14, 22, 40, 0.4);
    border: 1px solid rgba(37, 99, 235, 0.3);
}

.dashboard-header h1 {
    color: #E5E7EB;
    font-size: 2.2rem;
    font-weight: 700;
    margin: 0;
}

.metric-card {
    background: #162447;
    border: 1px solid rgba(37, 99, 235, 0.2);
    border-radius: 12px;
    padding: 20px;
    text-align: center;
    transition: all 0.3s ease;
}

.metric-card:hover {
    border-color: #2563EB;
    box-shadow: 0 4px 16px rgba(37, 99, 235, 0.3);
}

.metric-value {
    color: #E5E7EB;
    font-size: 2rem;
    font-weight: 700;
    margin: 10px 0;
}

.metric-label {
    color: #9CA3AF;
    font-size: 0.9rem;
    font-weight: 500;
}
</style>
""", unsafe_allow_html=True)


def compute_analytics_data(detections):
    """
    Compute analytics data structure from detections
    Returns a dictionary with all analytics metrics
    """
    if not detections:
        return None
    
    # Extract data
    brands = [d[2] for d in detections if d[2]]
    models = [d[3] for d in detections if d[3]]
    confidences = [d[4] for d in detections if d[4] is not None]
    timestamps = [d[5] for d in detections if len(d) > 5 and d[5]]
    
    # Basic counts
    total_detections = len(detections)
    unique_brands = len(set(brands))
    unique_models = len(set(models))
    
    # Confidence metrics
    avg_confidence = sum(confidences) / len(confidences) if confidences else 0
    max_confidence = max(confidences) if confidences else 0
    min_confidence = min(confidences) if confidences else 0
    
    # Brand distribution
    brand_counts = Counter(brands)
    # Get top brands (even if less than 10)
    top_brands_list = brand_counts.most_common(10)
    top_brands = dict(top_brands_list) if top_brands_list else {}
    
    # Model distribution
    model_counts = Counter(models)
    # Get top models (even if less than 10)
    top_models_list = model_counts.most_common(10)
    top_models = dict(top_models_list) if top_models_list else {}
    
    # Confidence by brand
    brand_confidence = {}
    for detection in detections:
        if len(detection) > 4 and detection[2] and detection[4] is not None:
            brand = detection[2]
            if brand not in brand_confidence:
                brand_confidence[brand] = []
            brand_confidence[brand].append(detection[4])
    
    avg_confidence_by_brand = {
        brand: sum(confs) / len(confs) 
        for brand, confs in brand_confidence.items()
    }
    
    # Time-based analytics (if timestamps available)
    daily_counts = {}
    if timestamps:
        for ts in timestamps:
            if isinstance(ts, str):
                try:
                    date = datetime.fromisoformat(ts.replace('Z', '+00:00')).date()
                except:
                    try:
                        date = datetime.strptime(ts.split()[0], '%Y-%m-%d').date()
                    except:
                        continue
            elif isinstance(ts, datetime):
                date = ts.date()
            else:
                continue
            
            daily_counts[date] = daily_counts.get(date, 0) + 1
    
    return {
        "total_detections": total_detections,
        "unique_brands": unique_brands,
        "unique_models": unique_models,
        "avg_confidence": avg_confidence,
        "max_confidence": max_confidence,
        "min_confidence": min_confidence,
        "brand_counts": brand_counts,
        "top_brands": top_brands,
        "model_counts": model_counts,
        "top_models": top_models,
        "avg_confidence_by_brand": avg_confidence_by_brand,
        "daily_counts": daily_counts,
        "raw_data": detections
    }


def show_dashboard():
    """Display dashboard page with basic metrics and charts"""
    st.title("📊 Dashboard Analytics")
    st.markdown("Visualisation des statistiques et métriques du système de reconnaissance")
    
    # Initialize database using StateManager (handles None case)
    try:
        db_manager = StateManager.get_db_manager()
    except Exception as e:
        st.error(f"❌ Erreur lors de l'initialisation de la base de données: {e}")
        st.info("💡 Vérifiez votre configuration de base de données dans `.env` ou `src/config.py`")
        import traceback
        with st.expander("🔍 Détails de l'erreur"):
            st.code(traceback.format_exc())
        return
    
    # Verify db_manager is not None
    if db_manager is None:
        st.error("❌ Impossible d'initialiser la connexion à la base de données.")
        st.info("💡 Vérifiez votre configuration de base de données.")
        return
    
    # Get detection history
    try:
        detections = db_manager.get_detection_history(limit=1000)
    except Exception as e:
        st.error(f"❌ Erreur lors de la récupération des données: {e}")
        st.info("💡 Vérifiez que la base de données est correctement configurée et accessible.")
        return
    
    if not detections:
        st.info("ℹ️ Aucune détection pour le moment. Commencez par uploader une image dans la page Detection.")
        return
    
    # Compute analytics data
    analytics = compute_analytics_data(detections)
    
    if not analytics:
        st.warning("⚠️ Impossible de calculer les statistiques.")
        return
    
    # ========== SECTION 1: KEY METRICS (Compteurs) ==========
    st.markdown("### 📈 Métriques Principales")
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric(
            label="Total Détections",
            value=analytics["total_detections"],
            delta=None
        )
    
    with col2:
        st.metric(
            label="Marques Uniques",
            value=analytics["unique_brands"]
        )
    
    with col3:
        st.metric(
            label="Modèles Uniques",
            value=analytics["unique_models"]
        )
    
    with col4:
        st.metric(
            label="Confiance Moyenne",
            value=f"{analytics['avg_confidence']:.1%}"
        )
    
    with col5:
        st.metric(
            label="Confiance Max",
            value=f"{analytics['max_confidence']:.1%}"
        )
    
    st.markdown("---")
    
    # ========== SECTION 2: BRAND DISTRIBUTION (Graphiques basiques) ==========
    st.markdown("### 🏷️ Distribution par Marque")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Bar chart - Distribution des marques
        if analytics["top_brands"]:
            st.bar_chart(analytics["top_brands"])
        elif analytics["brand_counts"]:
            # If we have brand counts but top_brands is empty, show all brands
            all_brands = dict(analytics["brand_counts"])
            if all_brands:
                st.bar_chart(all_brands)
            else:
                st.info("📊 Pas assez de données pour afficher le graphique. Effectuez plus de détections pour voir la distribution.")
        else:
            st.info("📊 Pas assez de données pour afficher le graphique. Effectuez plus de détections pour voir la distribution.")
    
    with col2:
        st.markdown("**Top 10 Marques:**")
        if analytics["brand_counts"]:
            for i, (brand, count) in enumerate(analytics["brand_counts"].most_common(10), 1):
                percentage = (count / analytics["total_detections"]) * 100
                st.markdown(f"{i}. **{brand}**: {count} ({percentage:.1f}%)")
        else:
            st.info("Aucune marque détectée pour le moment.")
    
    st.markdown("---")
    
    # ========== SECTION 3: MODEL DISTRIBUTION ==========
    st.markdown("### 🚗 Distribution par Modèle")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Bar chart - Top modèles
        if analytics["top_models"]:
            st.bar_chart(analytics["top_models"])
        elif analytics["model_counts"]:
            # If we have model counts but top_models is empty, show all models
            all_models = dict(analytics["model_counts"])
            if all_models:
                st.bar_chart(all_models)
            else:
                st.info("📊 Pas assez de données pour afficher le graphique. Effectuez plus de détections pour voir la distribution.")
        else:
            st.info("📊 Pas assez de données pour afficher le graphique. Effectuez plus de détections pour voir la distribution.")
    
    with col2:
        st.markdown("**Top 10 Modèles:**")
        if analytics["model_counts"]:
            for i, (model, count) in enumerate(analytics["model_counts"].most_common(10), 1):
                percentage = (count / analytics["total_detections"]) * 100
                st.markdown(f"{i}. **{model}**: {count} ({percentage:.1f}%)")
        else:
            st.info("Aucun modèle détecté pour le moment.")
    
    st.markdown("---")
    
    # ========== SECTION 4: CONFIDENCE ANALYSIS ==========
    st.markdown("### 📊 Analyse de Confiance")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Confidence by brand
        if analytics["avg_confidence_by_brand"]:
            # Sort by confidence
            sorted_brands = dict(sorted(
                analytics["avg_confidence_by_brand"].items(),
                key=lambda x: x[1],
                reverse=True
            )[:10])
            st.bar_chart(sorted_brands)
            st.caption("Confiance moyenne par marque (Top 10)")
    
    with col2:
        # Confidence distribution info
        st.markdown("**Statistiques de Confiance:**")
        st.metric("Moyenne", f"{analytics['avg_confidence']:.1%}")
        st.metric("Maximum", f"{analytics['max_confidence']:.1%}")
        st.metric("Minimum", f"{analytics['min_confidence']:.1%}")
        
        # Confidence ranges
        high_conf = sum(1 for c in [d[4] for d in detections if len(d) > 4 and d[4]] if c >= 0.8)
        medium_conf = sum(1 for c in [d[4] for d in detections if len(d) > 4 and d[4]] if 0.5 <= c < 0.8)
        low_conf = sum(1 for c in [d[4] for d in detections if len(d) > 4 and d[4]] if c < 0.5)
        
        st.markdown("**Répartition:**")
        st.markdown(f"- 🔴 Haute (≥80%): {high_conf}")
        st.markdown(f"- 🟡 Moyenne (50-80%): {medium_conf}")
        st.markdown(f"- 🟢 Basse (<50%): {low_conf}")
    
    st.markdown("---")
    
    # ========== SECTION 5: TIME-BASED ANALYTICS (Line chart) ==========
    if analytics["daily_counts"]:
        st.markdown("### 📅 Évolution Temporelle")
        
        # Prepare data for line chart
        dates = sorted(analytics["daily_counts"].keys())
        counts = [analytics["daily_counts"][date] for date in dates]
        
        # Create DataFrame for line chart
        df_timeline = pd.DataFrame({
            "Date": dates,
            "Détections": counts
        })
        df_timeline = df_timeline.set_index("Date")
        
        st.line_chart(df_timeline)
        st.caption(f"Détections par jour (sur {len(dates)} jours)")
    
    st.markdown("---")
    
    # ========== SECTION 6: RECENT DETECTIONS TABLE ==========
    st.markdown("### 📋 Détections Récentes")
    
    # Create DataFrame
    df = pd.DataFrame(
        detections[:50],  # Show last 50
        columns=["ID", "Image", "Brand", "Model", "Confidence", "Timestamp"]
    )
    
    # Format confidence as percentage
    if "Confidence" in df.columns:
        df["Confidence"] = df["Confidence"].apply(lambda x: f"{x:.1%}" if isinstance(x, (int, float)) else str(x))
    
    # Format timestamp
    if "Timestamp" in df.columns:
        df["Timestamp"] = df["Timestamp"].apply(lambda x: str(x)[:19] if x else "")
    
    st.dataframe(df, use_container_width=True, hide_index=True)
    
    st.markdown("---")
    
    # ========== SECTION 7: PREDICTIVE ANALYTICS (Task 15) ==========
    st.markdown("### 🔮 Analytics Prédictives")
    st.markdown("Prédictions et tendances basées sur les données historiques")
    
    try:
        predictive = PredictiveAnalytics()
        pattern_detector = PatternDetector()
        insights_gen = InsightsGenerator()
        
        # Sous-sections avec onglets
        tab1, tab2, tab3, tab4 = st.tabs(["💡 Insights", "📈 Prédictions", "🔍 Patterns", "📊 Visualisations"])
        
        with tab1:
            # Header with refresh button
            col_title, col_refresh = st.columns([3, 1])
            with col_title:
                st.markdown("#### 💡 Insights Automatiques")
            with col_refresh:
                if st.button("🔄 Rafraîchir", key="refresh_insights", use_container_width=True):
                    # Force rerun to reload data and recalculate insights
                    st.rerun()
            
            # Generate insights
            insights = insights_gen.generate_insights(detections)
            
            if insights:
                # Show count of insights
                st.caption(f"📊 {len(insights)} insight(s) généré(s)")
                
                for insight in insights:
                    priority_color = {
                        "high": "🔴",
                        "medium": "🟡",
                        "low": "🟢"
                    }
                    icon = priority_color.get(insight.get("priority", "low"), "ℹ️")
                    
                    st.info(f"{insight.get('icon', '💡')} {insight['message']}")
            else:
                st.info("Pas encore assez de données pour générer des insights.")
        
        with tab2:
            st.markdown("#### 📈 Prédictions de Tendances")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Prédiction de Volume**")
                volume_pred = predictive.predict_detection_volume(detections, days_ahead=7)
                if volume_pred:
                    st.metric(
                        "Détections prévues (7 jours)",
                        f"{volume_pred['predicted_total']:.0f}",
                        delta=f"{volume_pred['trend']}"
                    )
                    st.caption(f"Confiance: {volume_pred['confidence']:.0%}")
                else:
                    st.info("Pas assez de données pour prédire le volume.")
            
            with col2:
                st.markdown("**Prédiction de Confiance**")
                conf_pred = predictive.predict_confidence_trend(detections, days_ahead=7)
                if conf_pred:
                    st.metric(
                        "Confiance moyenne prévue",
                        f"{conf_pred['predicted_avg']:.1%}",
                        delta=f"{conf_pred['trend']}"
                    )
                    st.caption(f"Confiance: {conf_pred['confidence']:.0%}")
                else:
                    st.info("Pas assez de données pour prédire la confiance.")
            
            st.markdown("---")
            st.markdown("**Prédictions par Marque (Top 5)**")
            brand_preds = predictive.predict_brand_trends(detections, days_ahead=7)
            if brand_preds:
                top_5_preds = list(brand_preds.items())[:5]
                for brand, data in top_5_preds:
                    with st.expander(f"{brand} - Tendance: {data['trend']}"):
                        st.write(f"**Prédictions pour les 7 prochains jours:**")
                        st.write(f"- Total prévu: {data['predicted_total']:.0f} détections")
                        st.write(f"- Moyenne actuelle: {data['current_avg']:.1f} détections/jour")
                        st.write(f"- Confiance: {data['confidence']:.0%}")
            else:
                st.info("Pas assez de données pour prédire les tendances de marques.")
        
        with tab3:
            st.markdown("#### 🔍 Patterns Détectés")
            
            # Saisonnalité
            seasonality = pattern_detector.detect_seasonality(detections)
            if seasonality:
                col1, col2 = st.columns(2)
                
                with col1:
                    if "most_active_day" in seasonality:
                        day_data = seasonality["most_active_day"]
                        st.markdown("**Jour le plus actif**")
                        st.write(f"📅 {day_data['day']}: {day_data['count']} détections ({day_data['percentage']:.1f}%)")
                        
                        # Graphique des jours
                        days_df = pd.DataFrame(list(day_data['all_days'].items()), columns=['Jour', 'Détections'])
                        if PLOTLY_AVAILABLE:
                            fig = px.bar(days_df, x='Jour', y='Détections', title="Détections par jour de la semaine")
                            st.plotly_chart(fig, use_container_width=True)
                        else:
                            st.bar_chart(days_df.set_index('Jour'))
                
                with col2:
                    if "most_active_hour" in seasonality:
                        hour_data = seasonality["most_active_hour"]
                        st.markdown("**Heure la plus active**")
                        st.write(f"🕐 {hour_data['hour']}h: {hour_data['count']} détections ({hour_data['percentage']:.1f}%)")
                        
                        # Graphique des heures
                        hours_df = pd.DataFrame(list(hour_data['all_hours'].items()), columns=['Heure', 'Détections'])
                        hours_df = hours_df.sort_values('Heure')
                        if PLOTLY_AVAILABLE:
                            fig = px.line(hours_df, x='Heure', y='Détections', title="Détections par heure", markers=True)
                            st.plotly_chart(fig, use_container_width=True)
                        else:
                            st.line_chart(hours_df.set_index('Heure'))
            
            # Patterns de croissance
            st.markdown("---")
            st.markdown("**Patterns de Croissance**")
            growth_patterns = pattern_detector.detect_growth_patterns(detections)
            if growth_patterns:
                growth_list = []
                for brand, data in list(growth_patterns.items())[:10]:
                    growth_list.append({
                        'Marque': brand,
                        'Période 1': data['first_period'],
                        'Période 2': data['second_period'],
                        'Taux de croissance': f"{data['growth_rate']:.1f}%",
                        'Tendance': data['trend']
                    })
                growth_df = pd.DataFrame(growth_list)
                st.dataframe(growth_df, use_container_width=True, hide_index=True)
            else:
                st.info("Pas assez de données pour détecter des patterns de croissance.")
        
        with tab4:
            st.markdown("#### 📊 Visualisations Avancées")
            
            # Heatmap de corrélations
            if len(detections) >= 10:
                st.markdown("**Heatmap des Marques les Plus Détectées**")
                brand_counts = Counter([d[2] for d in detections if len(d) > 2 and d[2]])
                top_brands = [brand for brand, _ in brand_counts.most_common(10)]
                
                if top_brands:
                    # Créer une matrice de co-occurrences
                    co_occurrence = {}
                    daily_brands = {}
                    for detection in detections:
                        if len(detection) > 5 and detection[2] and detection[5]:
                            brand = detection[2]
                            if brand in top_brands:
                                ts = detection[5]
                                try:
                                    if isinstance(ts, str):
                                        date = datetime.fromisoformat(ts.replace('Z', '+00:00')).date()
                                    elif isinstance(ts, datetime):
                                        date = ts.date()
                                    else:
                                        continue
                                    if date not in daily_brands:
                                        daily_brands[date] = []
                                    daily_brands[date].append(brand)
                                except:
                                    continue
                    
                    # Construire la matrice
                    matrix_data = []
                    for brand1 in top_brands:
                        row = []
                        for brand2 in top_brands:
                            if brand1 == brand2:
                                row.append(brand_counts.get(brand1, 0))
                            else:
                                co_occ = sum(1 for brands in daily_brands.values() 
                                            if brand1 in brands and brand2 in brands)
                                row.append(co_occ)
                        matrix_data.append(row)
                    
                    # Créer le heatmap
                    if PLOTLY_AVAILABLE:
                        fig = go.Figure(data=go.Heatmap(
                            z=matrix_data,
                            x=top_brands,
                            y=top_brands,
                            colorscale='Viridis',
                            text=matrix_data,
                            texttemplate='%{text}',
                            textfont={"size": 10}
                        ))
                        fig.update_layout(
                            title="Matrice de Co-occurrences des Marques",
                            xaxis_title="Marque",
                            yaxis_title="Marque",
                            width=700,
                            height=600
                        )
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.info("💡 Installez plotly pour voir le heatmap interactif: pip install plotly")
                        # Afficher une version simple
                        st.dataframe(pd.DataFrame(matrix_data, index=top_brands, columns=top_brands))
            
            # Graphique de tendances avec intervalles de confiance
            if analytics["daily_counts"] and len(analytics["daily_counts"]) >= 7:
                st.markdown("---")
                st.markdown("**Tendances avec Prédictions**")
                
                dates = sorted(analytics["daily_counts"].keys())
                counts = [analytics["daily_counts"][date] for date in dates]
                
                # Prédictions
                volume_pred = predictive.predict_detection_volume(detections, days_ahead=7)
                if volume_pred:
                    last_date = dates[-1]
                    future_dates = [last_date + timedelta(days=i+1) for i in range(7)]
                    future_counts = volume_pred.get("predicted_daily", [])
                    
                    # Créer le graphique
                    if PLOTLY_AVAILABLE:
                        fig = go.Figure()
                        
                        # Données historiques
                        fig.add_trace(go.Scatter(
                            x=dates,
                            y=counts,
                            mode='lines+markers',
                            name='Données historiques',
                            line=dict(color='blue', width=2)
                        ))
                        
                        # Prédictions
                        if future_counts:
                            fig.add_trace(go.Scatter(
                                x=future_dates,
                                y=future_counts,
                                mode='lines+markers',
                                name='Prédictions',
                                line=dict(color='red', width=2, dash='dash')
                            ))
                        
                        fig.update_layout(
                            title="Évolution des Détections avec Prédictions (7 jours)",
                            xaxis_title="Date",
                            yaxis_title="Nombre de détections",
                            hovermode='x unified'
                        )
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.info("💡 Installez plotly pour voir les graphiques interactifs: pip install plotly")
                        # Afficher une version simple
                        all_dates = dates + future_dates
                        all_counts = counts + future_counts
                        df_pred = pd.DataFrame({
                            "Date": all_dates,
                            "Détections": all_counts
                        }).set_index("Date")
                        st.line_chart(df_pred)
    
    except ImportError as e:
        if not PLOTLY_AVAILABLE:
            st.warning("⚠️ Plotly n'est pas installé. Les visualisations avancées ne sont pas disponibles.")
            st.info("💡 Installez plotly avec: pip install plotly")
        else:
            st.warning(f"⚠️ Erreur d'import: {e}")
    except Exception as e:
        st.error(f"❌ Erreur lors du calcul des analytics prédictives: {e}")
        import traceback
        with st.expander("🔍 Détails de l'erreur"):
            st.code(traceback.format_exc())
    
    st.markdown("---")
    
    # ========== SECTION 8: SUMMARY STATS ==========
    with st.expander("📊 Résumé Statistique Complet"):
        st.markdown(f"""
        **Statistiques Globales:**
        - Total des détections: **{analytics['total_detections']}**
        - Marques uniques détectées: **{analytics['unique_brands']}**
        - Modèles uniques détectés: **{analytics['unique_models']}**
        - Confiance moyenne: **{analytics['avg_confidence']:.2%}**
        - Confiance maximale: **{analytics['max_confidence']:.2%}**
        - Confiance minimale: **{analytics['min_confidence']:.2%}**
        
        **Marque la plus détectée:** {analytics['brand_counts'].most_common(1)[0][0] if analytics['brand_counts'] else 'N/A'} 
        ({analytics['brand_counts'].most_common(1)[0][1] if analytics['brand_counts'] else 0} détections)
        
        **Modèle le plus détecté:** {analytics['model_counts'].most_common(1)[0][0] if analytics['model_counts'] else 'N/A'}
        ({analytics['model_counts'].most_common(1)[0][1] if analytics['model_counts'] else 0} détections)
        """)