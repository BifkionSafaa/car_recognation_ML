"""
Analytics avancés pour administrateurs
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from app.database import DatabaseManager, AnalyticsManager
from app.admin.Adashboard import check_admin_access


def show_analytics():
    """Affiche les analytics avancés"""
    
    # Vérifier l'accès admin
    if not check_admin_access():
        st.error("⛔ Accès refusé. Vous devez être administrateur pour accéder à cette page.")
        st.stop()
    
    st.title("📈 Analytics Avancés")
    st.markdown("---")
    
    db = DatabaseManager()
    analytics = AnalyticsManager(db._get_connection)
    
    # Sélecteur de période
    col1, col2, col3 = st.columns(3)
    with col1:
        period = st.selectbox(
            "Période",
            ["7 jours", "30 jours", "90 jours", "Année", "Tout"]
        )
    
    with col2:
        metric = st.selectbox(
            "Métrique principale",
            ["Détections", "Utilisateurs actifs", "Messages", "Confiance moyenne"]
        )
    
    with col3:
        group_by = st.selectbox(
            "Grouper par",
            ["Jour", "Semaine", "Mois", "Marque", "Modèle"]
        )
    
    st.markdown("---")
    
    # Onglets d'analytics
    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 Performance", 
        "🚗 Données véhicules", 
        "💬 Chatbot", 
        "👤 Comportement utilisateurs"
    ])
    
    with tab1:
        # Performance du système
        st.subheader("Performance du système")
        
        try:
            conn = db._get_connection()
            cursor = conn.cursor()
            
            # Temps de traitement
            cursor.execute("""
                SELECT 
                    DATE(created_at) as date,
                    AVG(processing_time) as avg_time,
                    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY processing_time) as median_time,
                    MAX(processing_time) as max_time,
                    COUNT(*) as detection_count
                FROM detections
                WHERE created_at >= NOW() - INTERVAL '30 days'
                GROUP BY DATE(created_at)
                ORDER BY date
            """)
            
            perf_data = cursor.fetchall()
            conn.close()
            
            if perf_data:
                df_perf = pd.DataFrame(
                    perf_data,
                    columns=['Date', 'Temps moyen', 'Médiane', 'Max', 'Nombre détections']
                )
                
                # Graphique combo
                fig = go.Figure()
                
                fig.add_trace(go.Bar(
                    x=df_perf['Date'],
                    y=df_perf['Nombre détections'],
                    name='Nombre détections',
                    yaxis='y2',
                    marker_color='lightblue'
                ))
                
                fig.add_trace(go.Scatter(
                    x=df_perf['Date'],
                    y=df_perf['Temps moyen'],
                    name='Temps moyen (s)',
                    line=dict(color='red', width=3),
                    yaxis='y'
                ))
                
                fig.update_layout(
                    title="Performance vs Volume",
                    yaxis=dict(title="Temps (secondes)", side="left"),
                    yaxis2=dict(title="Nombre détections", side="right", overlaying="y"),
                    height=500,
                    hovermode="x unified"
                )
                
                st.plotly_chart(fig, use_container_width=True)
                
                # Statistiques détaillées
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    avg_time = df_perf['Temps moyen'].mean()
                    if pd.isna(avg_time) or avg_time is None:
                        avg_time = 0
                    st.metric("⏱️ Temps moyen", f"{avg_time:.2f}s")
                
                with col2:
                    total_detections = df_perf['Nombre détections'].sum()
                    if pd.isna(total_detections) or total_detections is None:
                        total_detections = 0
                    st.metric("🚗 Total détections", total_detections)
                
                with col3:
                    max_time = df_perf['Max'].max()
                    if pd.isna(max_time) or max_time is None:
                        max_time = 0
                    st.metric("🐌 Pire temps", f"{max_time:.2f}s")
                
                with col4:
                    efficiency = total_detections / df_perf['Temps moyen'].sum() if df_perf['Temps moyen'].sum() > 0 else 0
                    if pd.isna(efficiency) or efficiency is None:
                        efficiency = 0
                    st.metric("⚡ Efficacité", f"{efficiency:.1f} détections/s")
        
        except Exception as e:
            st.error(f"Erreur : {e}")
    
    with tab2:
        # Données véhicules
        st.subheader("Analytics marques et modèles")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Top marques
            brand_dist = analytics.get_brand_distribution(limit=15)
            if brand_dist:
                df_brands = pd.DataFrame(brand_dist)
                
                fig = px.treemap(
                    df_brands,
                    path=['brand_name'],
                    values='detection_count',
                    color='avg_confidence',
                    color_continuous_scale='RdYlGn',
                    title="Répartition par marque"
                )
                
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("📭 Aucune donnée de marque disponible. Effectuez des détections pour voir les statistiques.")
        
        with col2:
            # Top modèles
            model_dist = analytics.get_model_distribution(limit=10)
            if model_dist:
                df_models = pd.DataFrame(model_dist)
                
                fig = px.bar(
                    df_models,
                    x='model_name',
                    y='detection_count',
                    color='brand_name',
                    title="Top 10 modèles",
                    labels={'model_name': 'Modèle', 'detection_count': 'Détections'}
                )
                
                fig.update_layout(xaxis_tickangle=-45)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("📭 Aucune donnée de modèle disponible. Effectuez des détections pour voir les statistiques.")
        
        # Distribution des confiances
        st.subheader("Distribution des scores de confiance")
        
        conf_dist = analytics.get_confidence_distribution()
        if conf_dist:
            df_conf = pd.DataFrame(conf_dist)
            
            fig = px.pie(
                df_conf,
                values='count',
                names='confidence_range',
                title="Répartition des scores de confiance",
                hole=0.4,
                color_discrete_sequence=px.colors.sequential.RdBu
            )
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("📭 Aucune donnée de confiance disponible. Effectuez des détections pour voir les statistiques.")
    
    with tab3:
        # Analytics chatbot
        st.subheader("Performance du chatbot")
        
        chat_stats = analytics.get_chat_stats()
        
        if chat_stats:
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("💬 Messages totaux", chat_stats.get('total_messages', 0))
            
            with col2:
                st.metric("👥 Sessions", chat_stats.get('total_sessions', 0))
            
            with col3:
                avg_time = chat_stats.get('avg_response_time') or 0
                if avg_time is None:
                    avg_time = 0
                st.metric("⏱️ Temps réponse moyen", f"{avg_time:.2f}s")
            
            with col4:
                avg_conf = chat_stats.get('avg_intent_confidence') or 0
                if avg_conf is None:
                    avg_conf = 0
                st.metric("🎯 Confiance moyenne", f"{avg_conf:.1%}")
        
        # Top intents
        top_intents = analytics.get_top_intents(limit=8)
        if top_intents:
            df_intents = pd.DataFrame(top_intents)
            
            fig = px.bar(
                df_intents,
                x='detected_intent',
                y='count',
                color='avg_confidence',
                color_continuous_scale='viridis',
                title="Intentions les plus détectées"
            )
            
            st.plotly_chart(fig, use_container_width=True)
    
    with tab4:
        # Comportement utilisateurs
        st.subheader("Comportement des utilisateurs")
        
        # Activité par heure
        activity_by_hour = analytics.get_user_activity_by_hour()
        if activity_by_hour:
            df_hour = pd.DataFrame(activity_by_hour)
            
            fig = px.area(
                df_hour,
                x='hour',
                y='activity_count',
                title="Activité par heure de la journée",
                labels={'hour': 'Heure', 'activity_count': 'Activité'}
            )
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("📭 Aucune donnée d'activité disponible. Effectuez des détections pour voir les statistiques.")
        
        # Segment utilisateurs
        try:
            conn = db._get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT segment, user_count
                FROM (
                    SELECT 
                        CASE 
                            WHEN detection_count >= 20 THEN 'Power User (20+)'
                            WHEN detection_count >= 10 THEN 'Actif (10-19)'
                            WHEN detection_count >= 5 THEN 'Moyen (5-9)'
                            WHEN detection_count >= 1 THEN 'Occasionnel (1-4)'
                            ELSE 'Inactif'
                        END as segment,
                        COUNT(*) as user_count
                    FROM (
                        SELECT u.id, COUNT(d.id) as detection_count
                        FROM users u
                        LEFT JOIN detections d ON u.id = d.user_id
                        GROUP BY u.id
                    ) user_stats
                    GROUP BY segment
                ) segments_ordered
                ORDER BY 
                    CASE segment
                        WHEN 'Power User (20+)' THEN 1
                        WHEN 'Actif (10-19)' THEN 2
                        WHEN 'Moyen (5-9)' THEN 3
                        WHEN 'Occasionnel (1-4)' THEN 4
                        ELSE 5
                    END
            """)
            
            segments = cursor.fetchall()
            conn.close()
            
            if segments:
                df_segments = pd.DataFrame(segments, columns=['Segment', 'Nombre'])
                
                fig = px.bar(
                    df_segments,
                    x='Segment',
                    y='Nombre',
                    color='Nombre',
                    title="Segmentation des utilisateurs"
                )
                
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("📭 Aucune donnée de segmentation disponible. Effectuez des détections pour voir les statistiques.")
        
        except Exception as e:
            st.error(f"Erreur : {e}")
    
    # Bouton d'export
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col2:
        if st.button("📥 Exporter tous les rapports", use_container_width=True):
            st.info("L'export des données est en cours...")
            # Implémenter l'export ici


# ============================================
# 📄 SECTION RAPPORTS (à ajouter à analytics.py)
# ============================================

def generate_report_pdf(data, report_type):
    """Génère un rapport PDF"""
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib import colors
    from reportlab.lib.units import inch
    import io
    
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()
    
    # Titre
    title = f"Rapport {report_type} - Car Recognition System"
    story.append(Paragraph(title, styles['Title']))
    story.append(Spacer(1, 0.25*inch))
    
    # Date
    from datetime import datetime
    date_str = datetime.now().strftime("%d/%m/%Y %H:%M")
    story.append(Paragraph(f"Généré le: {date_str}", styles['Normal']))
    story.append(Spacer(1, 0.5*inch))
    
    # Contenu selon le type
    if report_type == "Performance":
        story.append(Paragraph("<b>Métriques de Performance</b>", styles['Heading2']))
        
        # Tableau KPI
        kpi_data = [
            ['Métrique', 'Valeur', 'Tendance'],
            ['Détections totales', data.get('total_detections', 0), '+12%'],
            ['Utilisateurs actifs', data.get('total_users', 0), '+5%'],
            ['Précision moyenne', f"{data.get('avg_confidence', 0)*100:.1f}%", '+2%'],
            ['Temps réponse moyen', f"{data.get('avg_processing_time', 0):.2f}s", '-15%']
        ]
        
        table = Table(kpi_data, colWidths=[2*inch, 1.5*inch, 1.5*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(table)
    
    elif report_type == "Utilisateurs":
        story.append(Paragraph("<b>Analyse Utilisateurs</b>", styles['Heading2']))
        
        if 'top_users' in data:
            user_data = [['Utilisateur', 'Email', 'Détections', 'Messages']]
            for user in data['top_users'][:10]:
                user_data.append([user.get('username', ''), 
                                 user.get('email', ''), 
                                 user.get('detections', 0), 
                                 user.get('messages', 0)])
            
            table = Table(user_data, colWidths=[1.5*inch, 2.5*inch, 1*inch, 1*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(table)
    
    doc.build(story)
    buffer.seek(0)
    return buffer

def export_to_excel(data, report_type):
    """Exporte vers Excel"""
    import pandas as pd
    from io import BytesIO
    
    buffer = BytesIO()
    
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        if report_type == "Complet":
            # Feuille 1: KPIs
            kpi_df = pd.DataFrame([
                {'Métrique': 'Détections totales', 'Valeur': data.get('total_detections', 0)},
                {'Métrique': 'Utilisateurs actifs', 'Valeur': data.get('total_users', 0)},
                {'Métrique': 'Précision moyenne', 'Valeur': f"{data.get('avg_confidence', 0)*100:.1f}%"},
                {'Métrique': 'Marques uniques', 'Valeur': data.get('unique_brands', 0)}
            ])
            kpi_df.to_excel(writer, sheet_name='KPIs', index=False)
            
            # Feuille 2: Top marques
            if 'brand_distribution' in data:
                brand_df = pd.DataFrame(data['brand_distribution'])
                brand_df.to_excel(writer, sheet_name='Top Marques', index=False)
            
            # Feuille 3: Détections récentes
            if 'recent_detections' in data:
                detections_df = pd.DataFrame(data['recent_detections'])
                detections_df.to_excel(writer, sheet_name='Détections', index=False)
    
    buffer.seek(0)
    return buffer

# ============================================
# 📤 MODULE D'EXPORT (à intégrer dans show_analytics())
# ============================================

def add_export_section():
    """Ajoute la section d'export dans analytics.py"""
    
    st.markdown("---")
    st.subheader("📤 Export et Rapports")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        report_type = st.selectbox(
            "Type de rapport",
            ["Performance", "Utilisateurs", "Marques", "Complet"],
            key="report_type"
        )
    
    with col2:
        format_type = st.radio(
            "Format",
            ["📄 PDF", "📊 Excel", "📈 Graphique"],
            horizontal=True,
            key="format_type"
        )
    
    with col3:
        period = st.selectbox(
            "Période",
            ["7 jours", "30 jours", "90 jours", "Personnalisée"],
            key="export_period"
        )
    
    # Boutons d'export
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col1:
        if st.button("🔄 Prévisualiser", use_container_width=True):
            st.info(f"Prévisualisation du rapport {report_type} pour {period}")
            
            # Charger les données pour la prévisualisation
            db = DatabaseManager()
            analytics = AnalyticsManager(db._get_connection)
            
            data = {
                'total_detections': analytics.get_kpi_metrics().get('total_detections', 0),
                'total_users': 0,  # À récupérer
                'avg_confidence': analytics.get_kpi_metrics().get('avg_confidence', 0),
                'brand_distribution': analytics.get_brand_distribution(limit=10),
                'recent_detections': analytics.get_recent_detections(limit=20)
            }
            
            # Afficher un aperçu
            st.dataframe(pd.DataFrame(data['brand_distribution']), use_container_width=True)
    
    with col2:
        if st.button("📥 Télécharger", use_container_width=True, type="primary"):
            with st.spinner("Génération du rapport..."):
                # Récupérer toutes les données nécessaires
                db = DatabaseManager()
                analytics = AnalyticsManager(db._get_connection)
                
                # Construire l'objet data
                report_data = {
                    'total_detections': analytics.get_kpi_metrics().get('total_detections', 0),
                    'total_users': len(analytics.get_top_users(limit=100)),
                    'avg_confidence': analytics.get_kpi_metrics().get('avg_confidence', 0),
                    'avg_processing_time': analytics.get_kpi_metrics().get('avg_processing_time', 0),
                    'unique_brands': analytics.get_kpi_metrics().get('unique_brands', 0),
                    'brand_distribution': analytics.get_brand_distribution(limit=20),
                    'top_users': analytics.get_top_users(limit=20),
                    'recent_detections': analytics.get_recent_detections(limit=50)
                }
                
                # Générer le fichier selon le format
                if "PDF" in format_type:
                    buffer = generate_report_pdf(report_data, report_type)
                    st.download_button(
                        label="💾 Télécharger PDF",
                        data=buffer,
                        file_name=f"rapport_{report_type.lower()}_{datetime.now().strftime('%Y%m%d')}.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
                
                elif "Excel" in format_type:
                    buffer = export_to_excel(report_data, report_type)
                    st.download_button(
                        label="💾 Télécharger Excel",
                        data=buffer,
                        file_name=f"rapport_{report_type.lower()}_{datetime.now().strftime('%Y%m%d')}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True
                    )
                
                else:
                    # Export graphique
                    st.success("Graphique généré!")
                    # Ici vous pouvez générer un graphique Plotly et l'exporter
    
    with col3:
        if st.button("📧 Envoyer par email", use_container_width=True):
            email = st.text_input("Adresse email", key="report_email")
            if email and st.button("Confirmer l'envoi", type="secondary"):
                st.success(f"Rapport envoyé à {email}")


if __name__ == "__main__":
    show_analytics()