"""
Analytics avancés pour administrateurs - VERSION COMPLÈTE CORRIGÉE
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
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
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Performance", 
        "🚗 Données véhicules", 
        "💬 Chatbot", 
        "👤 Comportement utilisateurs",
        "📤 Export Rapports"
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
    
    with tab5:
        # Section export
        show_export_section(db, analytics)


def show_export_section(db, analytics):
    """Section d'export des rapports"""
    
    st.subheader("📤 Export et Rapports")
    st.markdown("---")
    
    # Configuration du rapport
    col1, col2, col3 = st.columns(3)
    
    with col1:
        report_type = st.selectbox(
            "Type de rapport",
            ["Performance", "Utilisateurs", "Marques", "Complet", "Chatbot"],
            key="export_report_type"
        )
    
    with col2:
        format_type = st.selectbox(
            "Format",
            ["PDF", "Excel (XLSX)", "CSV"],
            key="export_format_type"
        )
    
    with col3:
        period = st.selectbox(
            "Période",
            ["7 derniers jours", "30 derniers jours", "90 derniers jours", "Toutes données"],
            key="export_period"
        )
    
    # Options supplémentaires
    with st.expander("⚙️ Options avancées", expanded=False):
        col1, col2 = st.columns(2)
        with col1:
            include_charts = st.checkbox("Inclure les graphiques", value=True)
        with col2:
            include_details = st.checkbox("Inclure les détails", value=True)
    
    st.markdown("---")
    
    # Boutons d'action
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        if st.button("🚀 Générer et Télécharger le Rapport", 
                    type="primary", 
                    use_container_width=True,
                    key="generate_report_btn"):
            
            with st.spinner(f"📊 Collecte des données pour '{report_type}'..."):
                try:
                    # Collecte des données dynamiques
                    report_data = collect_report_data(db, analytics, report_type, period)
                    
                    if report_data:
                        with st.spinner(f"🔄 Génération du fichier {format_type}..."):
                            # Génération du fichier
                            if format_type == "PDF":
                                buffer = generate_report_pdf(report_data, report_type, include_charts)
                                file_ext = "pdf"
                                mime_type = "application/pdf"
                            elif format_type == "Excel (XLSX)":
                                buffer = export_to_excel(report_data, report_type)
                                file_ext = "xlsx"
                                mime_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                            else:  # CSV
                                buffer = export_to_csv(report_data, report_type)
                                file_ext = "csv"
                                mime_type = "text/csv"
                            
                            if buffer:
                                # Créer le nom de fichier
                                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                                filename = f"rapport_{report_type.lower()}_{timestamp}.{file_ext}"
                                
                                # Bouton de téléchargement
                                st.download_button(
                                    label=f"⬇️ Télécharger le {format_type}",
                                    data=buffer,
                                    file_name=filename,
                                    mime=mime_type,
                                    use_container_width=True,
                                    type="primary"
                                )
                                
                                st.success(f"✅ Rapport '{report_type}' généré avec succès!")
                                buffer_size = len(buffer.getvalue()) if hasattr(buffer, 'getvalue') else len(buffer.read()) if hasattr(buffer, 'read') else 0
                                if hasattr(buffer, 'seek'):
                                    buffer.seek(0)
                                st.info(f"📁 **Fichier:** {filename} | **Taille:** {buffer_size} octets")
                            else:
                                st.error("❌ Échec de la génération du fichier")
                    
                except Exception as e:
                    st.error(f"❌ Erreur lors de la génération du rapport: {str(e)}")
                    st.info("💡 Assurez-vous que les dépendances sont installées: `pip install reportlab openpyxl`")


def collect_report_data(db, analytics, report_type, period):
    """Collecte les données pour le rapport"""
    
    try:
        # Récupérer les métriques de base
        kpi_metrics = analytics.get_kpi_metrics()
        
        # Ajouter les statistiques utilisateurs et messages (nouvelles méthodes)
        kpi_metrics['total_users_count'] = db.get_all_users_count()
        kpi_metrics['total_messages_count'] = db.get_total_messages_count()
        kpi_metrics['active_users_30_days'] = db.get_active_users_last_30_days()
        
        # Initialiser les données du rapport
        report_data = {
            'report_type': report_type,
            'period': period,
            'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'kpi_metrics': kpi_metrics
        }
        
        # Données spécifiques selon le type de rapport
        if report_type == "Performance":
            report_data.update({
                'daily_stats': analytics.get_daily_stats(days=30),
                'recent_detections': analytics.get_recent_detections(limit=20),
                'processing_times': get_processing_times_stats(db)
            })
        
        elif report_type == "Utilisateurs":
            report_data.update({
                'top_users': analytics.get_top_users(limit=20),
                'user_activity': analytics.get_user_activity_by_hour(),
                'user_segments': get_user_segments(db),
                'total_users_count': db.get_all_users_count(),
                'active_users_30_days': db.get_active_users_last_30_days()
            })
        
        elif report_type == "Marques":
            report_data.update({
                'brand_distribution': analytics.get_brand_distribution(limit=20),
                'model_distribution': analytics.get_model_distribution(limit=15),
                'confidence_distribution': analytics.get_confidence_distribution()
            })
        
        elif report_type == "Chatbot":
            report_data.update({
                'chat_stats': analytics.get_chat_stats(),
                'top_intents': analytics.get_top_intents(limit=10),
                'recent_chats': analytics.get_recent_chats(limit=20),
                'total_messages_count': db.get_total_messages_count()
            })
        
        elif report_type == "Complet":
            # Toutes les données
            report_data.update({
                'daily_stats': analytics.get_daily_stats(days=30),
                'brand_distribution': analytics.get_brand_distribution(limit=20),
                'model_distribution': analytics.get_model_distribution(limit=15),
                'top_users': analytics.get_top_users(limit=20),
                'chat_stats': analytics.get_chat_stats(),
                'recent_detections': analytics.get_recent_detections(limit=20),
                'recent_chats': analytics.get_recent_chats(limit=20),
                'confidence_distribution': analytics.get_confidence_distribution(),
                'user_activity': analytics.get_user_activity_by_hour()
            })
        
        return report_data
    
    except Exception as e:
        st.error(f"Erreur collecte données: {e}")
        return None


def get_processing_times_stats(db):
    """Récupère les statistiques de temps de traitement"""
    try:
        conn = db._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT 
                AVG(processing_time) as avg_time,
                MIN(processing_time) as min_time,
                MAX(processing_time) as max_time,
                PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY processing_time) as median_time,
                PERCENTILE_CONT(0.9) WITHIN GROUP (ORDER BY processing_time) as p90_time,
                COUNT(*) as total_detections
            FROM detections
            WHERE processing_time > 0
        """)
        
        stats = cursor.fetchone()
        conn.close()
        
        if stats:
            return {
                'avg_time': stats[0] or 0,
                'min_time': stats[1] or 0,
                'max_time': stats[2] or 0,
                'median_time': stats[3] or 0,
                'p90_time': stats[4] or 0,
                'total_detections': stats[5] or 0
            }
    
    except Exception as e:
        print(f"Erreur stats temps traitement: {e}")
    
    return {}


def get_user_segments(db):
    """Récupère la segmentation des utilisateurs"""
    try:
        conn = db._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT 
                CASE 
                    WHEN detection_count >= 20 THEN 'Power User (20+)'
                    WHEN detection_count >= 10 THEN 'Actif (10-19)'
                    WHEN detection_count >= 5 THEN 'Moyen (5-9)'
                    WHEN detection_count >= 1 THEN 'Occasionnel (1-4)'
                    ELSE 'Inactif'
                END as segment,
                COUNT(*) as user_count,
                ROUND(AVG(detection_count), 1) as avg_detections
            FROM (
                SELECT u.id, COUNT(d.id) as detection_count
                FROM users u
                LEFT JOIN detections d ON u.id = d.user_id
                GROUP BY u.id
            ) user_stats
            GROUP BY segment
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
        
        return [{
            'segment': seg[0],
            'user_count': seg[1],
            'avg_detections': seg[2] or 0
        } for seg in segments]
    
    except Exception as e:
        print(f"Erreur segmentation utilisateurs: {e}")
    
    return []


def generate_report_pdf(data, report_type, include_charts=False):
    """Génère un rapport PDF"""
    try:
        from reportlab.lib.pagesizes import letter, A4
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib import colors
        from reportlab.lib.units import inch, cm
        from reportlab.pdfgen import canvas
        from reportlab.graphics.shapes import Drawing
        from reportlab.graphics.charts.barcharts import VerticalBarChart
        from reportlab.graphics.charts.piecharts import Pie
        from reportlab.graphics import renderPDF
        import io
        import matplotlib.pyplot as plt
        import tempfile
        import os
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, 
                               rightMargin=72, leftMargin=72,
                               topMargin=72, bottomMargin=72)
        story = []
        styles = getSampleStyleSheet()
        
        # Styles personnalisés
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Title'],
            fontSize=24,
            spaceAfter=30,
            textColor=colors.HexColor('#2C3E50')
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            spaceBefore=12,
            spaceAfter=6,
            textColor=colors.HexColor('#3498DB')
        )
        
        # Titre principal
        title = f"Rapport {report_type} - Car Recognition AI"
        story.append(Paragraph(title, title_style))
        
        # Informations du rapport
        info_table_data = [
            ['Date de génération', data.get('generated_at', 'N/A')],
            ['Période', data.get('period', 'N/A')],
            ['Type de rapport', report_type],
            ['Système', 'Car Recognition AI v2.0']
        ]
        
        info_table = Table(info_table_data, colWidths=[3*cm, 8*cm])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2C3E50')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.lightgrey)
        ]))
        story.append(info_table)
        story.append(Spacer(1, 0.5*inch))
        
        # Section KPIs
        story.append(Paragraph("📊 Métriques Principales", heading_style))
        
        kpi_metrics = data.get('kpi_metrics', {})
        kpi_data = [
            ['Métrique', 'Valeur'],
            ['Détections totales', str(kpi_metrics.get('total_detections', 0))],
            ['Utilisateurs uniques', str(kpi_metrics.get('total_users', 0))],
            ['Marques détectées', str(kpi_metrics.get('unique_brands', 0))],
            ['Modèles détectés', str(kpi_metrics.get('unique_models', 0))],
            ['Confiance moyenne', f"{kpi_metrics.get('avg_confidence', 0)*100:.1f}%"],
            ['Temps traitement moyen', f"{kpi_metrics.get('avg_processing_time', 0):.2f}s"]
        ]
        
        kpi_table = Table(kpi_data, colWidths=[6*cm, 4*cm])
        kpi_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498DB')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.lightgrey])
        ]))
        story.append(kpi_table)
        story.append(Spacer(1, 0.5*inch))
        
        # Données spécifiques selon le type de rapport
        if report_type == "Performance" and 'daily_stats' in data:
            story.append(Paragraph("📈 Statistiques Journalières", heading_style))
            
            daily_stats = data['daily_stats'][:10]  # 10 derniers jours
            if daily_stats:
                daily_data = [['Date', 'Détections', 'Messages']]
                for stat in daily_stats:
                    date_str = stat.get('date', 'N/A')
                    if hasattr(date_str, 'strftime'):
                        date_str = date_str.strftime('%d/%m')
                    elif isinstance(date_str, str):
                        try:
                            date_obj = datetime.strptime(date_str, '%Y-%m-%d')
                            date_str = date_obj.strftime('%d/%m')
                        except:
                            pass
                    daily_data.append([
                        str(date_str),
                        str(stat.get('detections', 0)),
                        str(stat.get('chats', 0))
                    ])
                
                daily_table = Table(daily_data, colWidths=[3*cm, 3*cm, 3*cm])
                daily_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#27AE60')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('GRID', (0, 0), (-1, -1), 1, colors.lightgrey)
                ]))
                story.append(daily_table)
        
        elif report_type == "Utilisateurs" and 'top_users' in data:
            story.append(Paragraph("👥 Top Utilisateurs", heading_style))
            
            top_users = data['top_users'][:10]
            if top_users:
                users_data = [['Utilisateur', 'Email', 'Détections', 'Messages']]
                for user in top_users:
                    users_data.append([
                        user.get('username', 'N/A'),
                        user.get('email', 'N/A'),
                        str(user.get('detections', 0)),
                        str(user.get('messages', 0))
                    ])
                
                users_table = Table(users_data, colWidths=[3*cm, 5*cm, 2*cm, 2*cm])
                users_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#E74C3C')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('GRID', (0, 0), (-1, -1), 1, colors.lightgrey),
                    ('FONTSIZE', (0, 0), (-1, -1), 9)
                ]))
                story.append(users_table)
        
        elif report_type == "Marques" and 'brand_distribution' in data:
            story.append(Paragraph("🚗 Top Marques", heading_style))
            
            brands = data['brand_distribution'][:10]
            if brands:
                brands_data = [['Marque', 'Détections', 'Confiance moyenne']]
                for brand in brands:
                    avg_conf = brand.get('avg_confidence', 0)
                    if isinstance(avg_conf, (int, float)):
                        conf_str = f"{avg_conf*100:.1f}%" if avg_conf <= 1 else f"{avg_conf:.1f}%"
                    else:
                        conf_str = "0%"
                    brands_data.append([
                        brand.get('brand_name', 'N/A'),
                        str(brand.get('detection_count', 0)),
                        conf_str
                    ])
                
                brands_table = Table(brands_data, colWidths=[4*cm, 3*cm, 4*cm])
                brands_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#9B59B6')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('GRID', (0, 0), (-1, -1), 1, colors.lightgrey)
                ]))
                story.append(brands_table)
        
        # Pied de page
        story.append(Spacer(1, inch))
        story.append(Paragraph("---", styles['Normal']))
        footer_text = "Rapport généré automatiquement par Car Recognition AI System | Système de reconnaissance automobile intelligent"
        story.append(Paragraph(footer_text, ParagraphStyle(
            'Footer',
            parent=styles['Italic'],
            fontSize=9,
            textColor=colors.grey,
            alignment=1  # Centré
        )))
        
        # Générer le PDF
        doc.build(story)
        buffer.seek(0)
        return buffer
    
    except ImportError as e:
        st.error(f"❌ Module manquant: {e}")
        st.info("💡 Installez: `pip install reportlab matplotlib`")
        return None
    except Exception as e:
        st.error(f"❌ Erreur génération PDF: {e}")
        return None


def export_to_excel(data, report_type):
    """Exporte vers Excel"""
    try:
        import pandas as pd
        from io import BytesIO
        
        buffer = BytesIO()
        
        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
            # Feuille 1: Résumé
            summary_data = [
                ['Rapport', report_type],
                ['Date de génération', data.get('generated_at', 'N/A')],
                ['Période', data.get('period', 'N/A')],
                ['', ''],
                ['Métrique', 'Valeur']
            ]
            
            kpi_metrics = data.get('kpi_metrics', {})
            summary_data.extend([
                ['Détections totales', kpi_metrics.get('total_detections', 0)],
                ['Utilisateurs uniques', kpi_metrics.get('total_users', 0)],
                ['Marques uniques', kpi_metrics.get('unique_brands', 0)],
                ['Modèles uniques', kpi_metrics.get('unique_models', 0)],
                ['Confiance moyenne', f"{kpi_metrics.get('avg_confidence', 0)*100:.1f}%"],
                ['Temps traitement moyen', f"{kpi_metrics.get('avg_processing_time', 0):.2f}s"],
                ['Temps traitement max', f"{kpi_metrics.get('max_processing_time', 0):.2f}s"]
            ])
            
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='Résumé', index=False, header=False)
            
            # Feuille 2: Données selon le type
            if report_type == "Performance" and 'daily_stats' in data:
                daily_df = pd.DataFrame(data['daily_stats'])
                daily_df.to_excel(writer, sheet_name='Statistiques Journalières', index=False)
            
            if report_type == "Utilisateurs" and 'top_users' in data:
                users_df = pd.DataFrame(data['top_users'])
                users_df.to_excel(writer, sheet_name='Top Utilisateurs', index=False)
            
            if report_type == "Marques" and 'brand_distribution' in data:
                brands_df = pd.DataFrame(data['brand_distribution'])
                brands_df.to_excel(writer, sheet_name='Top Marques', index=False)
            
            if report_type == "Chatbot" and 'chat_stats' in data:
                chat_stats = data['chat_stats']
                if isinstance(chat_stats, dict):
                    chat_df = pd.DataFrame([chat_stats])
                    chat_df.to_excel(writer, sheet_name='Statistiques Chatbot', index=False)
            
            # Feuille 3: Détections récentes
            if 'recent_detections' in data and data['recent_detections']:
                recent_df = pd.DataFrame(data['recent_detections'])
                recent_df.to_excel(writer, sheet_name='Détections Récentes', index=False)
        
        buffer.seek(0)
        return buffer
    
    except ImportError as e:
        st.error(f"❌ Module manquant: {e}")
        st.info("💡 Installez: `pip install openpyxl pandas`")
        return None
    except Exception as e:
        st.error(f"❌ Erreur génération Excel: {e}")
        return None


def export_to_csv(data, report_type):
    """Exporte vers CSV"""
    try:
        import pandas as pd
        from io import StringIO, BytesIO
        
        buffer = BytesIO()
        
        # Créer un DataFrame selon le type de rapport
        if report_type == "Performance" and 'daily_stats' in data:
            df = pd.DataFrame(data['daily_stats'])
        elif report_type == "Utilisateurs" and 'top_users' in data:
            df = pd.DataFrame(data['top_users'])
        elif report_type == "Marques" and 'brand_distribution' in data:
            df = pd.DataFrame(data['brand_distribution'])
        else:
            # Par défaut, exporter les KPIs
            kpi_metrics = data.get('kpi_metrics', {})
            df = pd.DataFrame([{
                'metric': 'Détections totales',
                'value': kpi_metrics.get('total_detections', 0)
            }, {
                'metric': 'Utilisateurs uniques',
                'value': kpi_metrics.get('total_users', 0)
            }])
        
        # Convertir en CSV
        csv_buffer = StringIO()
        df.to_csv(csv_buffer, index=False)
        
        # Convertir en bytes
        buffer.write(csv_buffer.getvalue().encode('utf-8'))
        buffer.seek(0)
        return buffer
    
    except Exception as e:
        st.error(f"❌ Erreur génération CSV: {e}")
        return None


if __name__ == "__main__":
    show_analytics()
