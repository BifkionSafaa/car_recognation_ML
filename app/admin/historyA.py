"""
Historique complet - Administration
Affiche l'historique de tous les utilisateurs avec filtres avancés
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from app.database import DatabaseManager

def apply_history_styles():
    """Styles CSS pour la page historique"""
    st.markdown("""
    <style>
    .history-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 12px;
        color: white;
        margin-bottom: 1.5rem;
    }
    .stat-card {
        background: white;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #4F46E5;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin-bottom: 0.5rem;
    }
    .badge-user {
        background: #DBEAFE;
        color: #1E40AF;
        padding: 0.2rem 0.6rem;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: 500;
    }
    .badge-admin {
        background: #FEF3C7;
        color: #92400E;
        padding: 0.2rem 0.6rem;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: 500;
    }
    .filter-section {
        background: #F9FAFB;
        padding: 1rem;
        border-radius: 8px;
        margin-bottom: 1rem;
        border: 1px solid #E5E7EB;
    }
    .date-badge {
        background: #D1FAE5;
        color: #065F46;
        padding: 0.2rem 0.5rem;
        border-radius: 6px;
        font-size: 0.75rem;
    }
    </style>
    """, unsafe_allow_html=True)

def get_detection_stats(db, start_date=None, end_date=None, user_id=None):
    """Récupère les statistiques des détections avec filtres"""
    try:
        conn = db._get_connection()
        cursor = conn.cursor()
        
        query = """
            SELECT 
                d.id,
                d.original_filename,
                d.created_at,
                d.avg_confidence,
                d.processing_time,
                dd.predicted_brand,
                dd.predicted_model,
                dd.bbox_confidence,
                u.username,
                u.email,
                u.is_admin
            FROM detections d
            LEFT JOIN detection_details dd ON d.id = dd.detection_id
            LEFT JOIN users u ON d.user_id = u.id
            WHERE 1=1
        """
        params = []
        
        if start_date:
            query += " AND DATE(d.created_at) >= %s"
            params.append(start_date)
        
        if end_date:
            query += " AND DATE(d.created_at) <= %s"
            params.append(end_date)
        
        if user_id:
            query += " AND d.user_id = %s"
            params.append(user_id)
        
        query += " ORDER BY d.created_at DESC"
        
        cursor.execute(query, params)
        results = cursor.fetchall()
        conn.close()
        
        return results
        
    except Exception as e:
        st.error(f"Erreur détections: {e}")
        return []

def get_chat_stats(db, start_date=None, end_date=None, user_id=None, limit=100):
    """Récupère les statistiques des chats avec filtres"""
    try:
        conn = db._get_connection()
        cursor = conn.cursor()
        
        query = """
            SELECT 
                ch.id,
                ch.user_message,
                ch.bot_response,
                ch.detected_intent,
                ch.created_at,
                ch.response_time,
                u.username,
                u.email,
                u.is_admin,
                LENGTH(ch.user_message) as msg_length
            FROM chat_history ch
            LEFT JOIN users u ON ch.user_id = u.id
            WHERE 1=1
        """
        params = []
        
        if start_date:
            query += " AND DATE(ch.created_at) >= %s"
            params.append(start_date)
        
        if end_date:
            query += " AND DATE(ch.created_at) <= %s"
            params.append(end_date)
        
        if user_id:
            query += " AND ch.user_id = %s"
            params.append(user_id)
        
        query += " ORDER BY ch.created_at DESC LIMIT %s"
        params.append(limit)
        
        cursor.execute(query, params)
        results = cursor.fetchall()
        conn.close()
        
        return results
        
    except Exception as e:
        st.error(f"Erreur chats: {e}")
        return []

def show_history():
    """Page d'historique admin avec tous les utilisateurs"""
    
    # Appliquer les styles
    apply_history_styles()
    
    # Header
    st.markdown("""
        <div class="history-header">
            <h2 style="margin: 0;">📜 Historique Complet</h2>
            <p style="margin: 0; opacity: 0.9;">Administration de tous les historiques utilisateurs</p>
        </div>
    """, unsafe_allow_html=True)
    
    db = DatabaseManager()
    
    # ============================================
    # SECTION 1: FILTRES AVANCÉS
    # ============================================
    with st.expander("🔍 **Filtres avancés**", expanded=True):
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            # Sélection d'utilisateur
            users = db.get_all_users()
            user_options = ["Tous les utilisateurs"] + [
                f"{user['username']} ({'Admin' if user['is_admin'] else 'User'})" 
                for user in users
            ]
            
            selected_user = st.selectbox(
                "Utilisateur",
                user_options,
                help="Filtrer par utilisateur spécifique"
            )
            
            # Récupérer l'ID utilisateur si sélectionné
            user_id = None
            if selected_user != "Tous les utilisateurs":
                for user in users:
                    if f"{user['username']} ({'Admin' if user['is_admin'] else 'User'})" == selected_user:
                        user_id = user['id']
                        break
        
        with col2:
            # Type de contenu
            content_type = st.multiselect(
                "Type de contenu",
                ["Détections", "Chats", "PDF Reports"],
                default=["Détections", "Chats"],
                help="Sélectionner les types d'historique à afficher"
            )
        
        with col3:
            # Période
            period = st.selectbox(
                "Période",
                ["Aujourd'hui", "7 derniers jours", "30 derniers jours", "Personnalisée"],
                help="Période de l'historique"
            )
            
            # Dates personnalisées
            if period == "Personnalisée":
                col_date1, col_date2 = st.columns(2)
                with col_date1:
                    start_date = st.date_input("Début", datetime.now() - timedelta(days=30))
                with col_date2:
                    end_date = st.date_input("Fin", datetime.now())
            else:
                end_date = datetime.now().date()
                if period == "Aujourd'hui":
                    start_date = end_date
                elif period == "7 derniers jours":
                    start_date = end_date - timedelta(days=7)
                elif period == "30 derniers jours":
                    start_date = end_date - timedelta(days=30)
        
        with col4:
            # Limite de résultats
            limit_results = st.number_input(
                "Résultats max",
                min_value=10,
                max_value=1000,
                value=100,
                help="Nombre maximum de résultats à afficher"
            )
            
            # Tri
            sort_by = st.selectbox(
                "Trier par",
                ["Date (récent)", "Date (ancien)", "Confiance", "Utilisateur"],
                help="Ordre d'affichage"
            )
    
    # ============================================
    # SECTION 2: STATISTIQUES GLOBALES
    # ============================================
    st.subheader("📊 Statistiques globales")
    
    try:
        # Détections récentes
        detections = get_detection_stats(db, start_date, end_date, user_id)
        
        # Chats récents
        chats = get_chat_stats(db, start_date, end_date, user_id, limit_results)
        
        # Calculer les stats
        total_detections = len(detections)
        total_chats = len(chats)
        total_users = len(set([d[8] for d in detections if d[8]] + [c[6] for c in chats if c[6]]))
        
        avg_detection_confidence = sum([d[3] for d in detections if d[3]]) / total_detections if total_detections > 0 else 0
        avg_chat_response = sum([c[5] for c in chats if c[5]]) / total_chats if total_chats > 0 else 0
        
        # Afficher les métriques
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
                <div class="stat-card">
                    <div style="font-size: 0.8rem; color: #6B7280;">Détections</div>
                    <div style="font-size: 1.5rem; font-weight: bold;">{total_detections}</div>
                </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
                <div class="stat-card">
                    <div style="font-size: 0.8rem; color: #6B7280;">Messages chat</div>
                    <div style="font-size: 1.5rem; font-weight: bold;">{total_chats}</div>
                </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
                <div class="stat-card">
                    <div style="font-size: 0.8rem; color: #6B7280;">Utilisateurs actifs</div>
                    <div style="font-size: 1.5rem; font-weight: bold;">{total_users}</div>
                </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
                <div class="stat-card">
                    <div style="font-size: 0.8rem; color: #6B7280">Confiance moyenne</div>
                    <div style="font-size: 1.5rem; font-weight: bold;">{avg_detection_confidence:.1%}</div>
                </div>
            """, unsafe_allow_html=True)
    
    except Exception as e:
        st.error(f"Erreur statistiques: {e}")
    
    # ============================================
    # SECTION 3: ONGLETS D'HISTORIQUE
    # ============================================
    tab1, tab2, tab3 = st.tabs([
        "🚗 Détections", 
        "💬 Conversations", 
        "📈 Analytics"
    ])
    
    # Onglet 1: Détections
    with tab1:
        if "Détections" in content_type:
            st.subheader("Historique des détections")
            
            if detections:
                # Créer DataFrame
                df_detections = pd.DataFrame(detections, columns=[
                    'ID', 'Fichier', 'Date', 'Confiance moyenne', 'Temps traitement',
                    'Marque', 'Modèle', 'Confiance bbox', 'Utilisateur', 'Email', 'Admin'
                ])
                
                # Formater les colonnes
                df_detections['Date'] = pd.to_datetime(df_detections['Date']).dt.strftime('%d/%m/%Y %H:%M')
                df_detections['Confiance moyenne'] = (df_detections['Confiance moyenne'] * 100).round(1)
                df_detections['Confiance bbox'] = (df_detections['Confiance bbox'] * 100).round(1)
                df_detections['Temps traitement'] = df_detections['Temps traitement'].round(2)
                
                # Ajouter badge utilisateur
                df_detections['Role'] = df_detections['Admin'].apply(
                    lambda x: '<span class="badge-admin">Admin</span>' if x else '<span class="badge-user">User</span>'
                )
                
                # Filtres additionnels
                with st.expander("🔧 Filtres détections", expanded=False):
                    col_f1, col_f2 = st.columns(2)
                    
                    with col_f1:
                        min_confidence = st.slider(
                            "Confiance minimale (%)",
                            0, 100, 50
                        )
                        df_detections = df_detections[df_detections['Confiance moyenne'] >= min_confidence]
                    
                    with col_f2:
                        selected_brand = st.multiselect(
                            "Marques",
                            df_detections['Marque'].dropna().unique().tolist(),
                            help="Filtrer par marque"
                        )
                        if selected_brand:
                            df_detections = df_detections[df_detections['Marque'].isin(selected_brand)]
                
                # Afficher le tableau
                st.dataframe(
                    df_detections[['Date', 'Utilisateur', 'Role', 'Marque', 'Modèle', 
                                  'Confiance moyenne', 'Confiance bbox', 'Temps traitement', 'Fichier']],
                    use_container_width=True,
                    hide_index=True,
                    height=400
                )
                
                # Actions
                col_actions1, col_actions2 = st.columns(2)
                
                with col_actions1:
                    if st.button("📥 Exporter en CSV", use_container_width=True):
                        csv = df_detections.to_csv(index=False)
                        st.download_button(
                            label="💾 Télécharger CSV",
                            data=csv,
                            file_name=f"detections_{datetime.now().strftime('%Y%m%d')}.csv",
                            mime="text/csv"
                        )
                
                with col_actions2:
                    if st.button("📊 Graphique des marques", use_container_width=True):
                        # Graphique des marques
                        brand_counts = df_detections['Marque'].value_counts().head(10)
                        fig = px.bar(
                            x=brand_counts.index,
                            y=brand_counts.values,
                            title="Top 10 marques détectées",
                            labels={'x': 'Marque', 'y': 'Nombre de détections'}
                        )
                        st.plotly_chart(fig, use_container_width=True)
            
            else:
                st.info("Aucune détection trouvée pour les critères sélectionnés.")
    
    # Onglet 2: Conversations
    with tab2:
        if "Chats" in content_type:
            st.subheader("Historique des conversations")
            
            if chats:
                # Créer DataFrame
                df_chats = pd.DataFrame(chats, columns=[
                    'ID', 'Question', 'Réponse', 'Intention', 'Date', 
                    'Temps réponse', 'Utilisateur', 'Email', 'Admin', 'Longueur'
                ])
                
                # Formater les colonnes
                df_chats['Date'] = pd.to_datetime(df_chats['Date']).dt.strftime('%d/%m/%Y %H:%M')
                df_chats['Temps réponse'] = df_chats['Temps réponse'].round(2)
                
                # Tronquer les messages longs
                df_chats['Question'] = df_chats['Question'].apply(lambda x: str(x)[:100] + '...' if len(str(x)) > 100 else x)
                df_chats['Réponse'] = df_chats['Réponse'].apply(lambda x: str(x)[:100] + '...' if len(str(x)) > 100 else x)
                
                # Ajouter badge utilisateur
                df_chats['Role'] = df_chats['Admin'].apply(
                    lambda x: '<span class="badge-admin">Admin</span>' if x else '<span class="badge-user">User</span>'
                )
                
                # Filtres additionnels
                with st.expander("🔧 Filtres conversations", expanded=False):
                    search_term = st.text_input("Rechercher dans les messages")
                    if search_term:
                        mask = (df_chats['Question'].str.contains(search_term, case=False, na=False) |
                               df_chats['Réponse'].str.contains(search_term, case=False, na=False))
                        df_chats = df_chats[mask]
                
                # Afficher le tableau
                st.dataframe(
                    df_chats[['Date', 'Utilisateur', 'Role', 'Intention', 'Question', 'Réponse', 'Temps réponse']],
                    use_container_width=True,
                    hide_index=True,
                    height=400
                )
                
                # Détails d'une conversation sélectionnée
                if not df_chats.empty:
                    with st.expander("👁️ Afficher une conversation complète"):
                        selected_index = st.selectbox(
                            "Sélectionner une conversation",
                            range(len(df_chats)),
                            format_func=lambda x: f"{df_chats.iloc[x]['Utilisateur']} - {df_chats.iloc[x]['Date']}"
                        )
                        
                        if selected_index is not None:
                            conv = df_chats.iloc[selected_index]
                            st.markdown(f"**Utilisateur:** {conv['Utilisateur']}")
                            st.markdown(f"**Date:** {conv['Date']}")
                            st.markdown(f"**Intention:** {conv['Intention'] if pd.notnull(conv['Intention']) else 'Non détectée'}")
                            
                            col_msg1, col_msg2 = st.columns(2)
                            with col_msg1:
                                st.markdown("**💬 Question utilisateur:**")
                                st.info(conv['Question'])
                            
                            with col_msg2:
                                st.markdown("**🤖 Réponse du chatbot:**")
                                st.success(conv['Réponse'])
            
            else:
                st.info("Aucune conversation trouvée pour les critères sélectionnés.")
    
    # Onglet 3: Analytics
    with tab3:
        st.subheader("Analytics et tendances")
        
        if detections or chats:
            col_a1, col_a2 = st.columns(2)
            
            with col_a1:
                # Graphique activité par jour
                if detections:
                    df_det_daily = pd.DataFrame(detections, columns=['Date', 'Count'])
                    df_det_daily['Date'] = pd.to_datetime(df_det_daily['Date']).dt.date
                    daily_counts = df_det_daily.groupby('Date').size().reset_index(name='Détections')
                    
                    if chats:
                        df_chat_daily = pd.DataFrame(chats, columns=['Date', 'Count'])
                        df_chat_daily['Date'] = pd.to_datetime(df_chat_daily['Date']).dt.date
                        chat_counts = df_chat_daily.groupby('Date').size().reset_index(name='Chats')
                        
                        # Fusionner les deux
                        from functools import reduce
                        dfs = [daily_counts, chat_counts]
                        activity_df = reduce(lambda left, right: pd.merge(left, right, on='Date', how='outer'), dfs)
                        activity_df = activity_df.fillna(0)
                        
                        # Graphique
                        fig = go.Figure()
                        fig.add_trace(go.Scatter(
                            x=activity_df['Date'],
                            y=activity_df['Détections'],
                            name='Détections',
                            mode='lines+markers',
                            line=dict(color='#4F46E5')
                        ))
                        fig.add_trace(go.Scatter(
                            x=activity_df['Date'],
                            y=activity_df['Chats'],
                            name='Messages',
                            mode='lines+markers',
                            line=dict(color='#10B981')
                        ))
                        
                        fig.update_layout(
                            title="Activité quotidienne",
                            xaxis_title="Date",
                            yaxis_title="Nombre",
                            hovermode='x unified'
                        )
                        
                        st.plotly_chart(fig, use_container_width=True)
            
            with col_a2:
                # Graphique répartition par heure
                if detections:
                    df_detections_temp = pd.DataFrame(detections, columns=['Date'])
                    df_detections_temp['Date'] = pd.to_datetime(df_detections_temp['Date'])
                    df_detections_temp['Heure'] = df_detections_temp['Date'].dt.hour
                    
                    hourly_counts = df_detections_temp['Heure'].value_counts().sort_index()
                    
                    fig = px.bar(
                        x=hourly_counts.index,
                        y=hourly_counts.values,
                        title="Répartition par heure de la journée",
                        labels={'x': 'Heure', 'y': 'Nombre de détections'},
                        color=hourly_counts.values,
                        color_continuous_scale='viridis'
                    )
                    
                    st.plotly_chart(fig, use_container_width=True)
            
            # Top utilisateurs
            st.subheader("🎯 Top utilisateurs")
            
            if detections and chats:
                # Combiner les données
                user_stats = {}
                
                for detection in detections:
                    username = detection[8]
                    if username:
                        if username not in user_stats:
                            user_stats[username] = {'detections': 0, 'chats': 0}
                        user_stats[username]['detections'] += 1
                
                for chat in chats:
                    username = chat[6]
                    if username:
                        if username not in user_stats:
                            user_stats[username] = {'detections': 0, 'chats': 0}
                        user_stats[username]['chats'] += 1
                
                # Créer DataFrame
                df_user_stats = pd.DataFrame([
                    {'Utilisateur': user, 'Détections': stats['detections'], 'Chats': stats['chats']}
                    for user, stats in user_stats.items()
                ])
                
                df_user_stats['Total'] = df_user_stats['Détections'] + df_user_stats['Chats']
                df_user_stats = df_user_stats.sort_values('Total', ascending=False).head(10)
                
                col_t1, col_t2 = st.columns(2)
                
                with col_t1:
                    st.dataframe(
                        df_user_stats,
                        use_container_width=True,
                        hide_index=True
                    )
                
                with col_t2:
                    fig = px.bar(
                        df_user_stats,
                        x='Utilisateur',
                        y=['Détections', 'Chats'],
                        title="Top 10 utilisateurs actifs",
                        barmode='stack'
                    )
                    st.plotly_chart(fig, use_container_width=True)
        
        else:
            st.info("Aucune donnée disponible pour l'analyse.")
    
    # ============================================
    # SECTION 4: ACTIONS ADMIN
    # ============================================
    st.markdown("---")
    st.subheader("🔧 Actions d'administration")
    
    col_act1, col_act2, col_act3 = st.columns(3)
    
    with col_act1:
        if st.button("🗑️ Supprimer anciennes données", use_container_width=True, type="secondary"):
            days = st.number_input("Supprimer données > X jours", 30, 365, 90)
            if st.button("Confirmer suppression", type="primary"):
                try:
                    conn = db._get_connection()
                    cursor = conn.cursor()
                    
                    # Supprimer détections anciennes
                    cursor.execute("""
                        DELETE FROM detections 
                        WHERE created_at < NOW() - INTERVAL %s days
                    """, (days,))
                    
                    # Supprimer chats anciens
                    cursor.execute("""
                        DELETE FROM chat_history 
                        WHERE created_at < NOW() - INTERVAL %s days
                    """, (days,))
                    
                    conn.commit()
                    conn.close()
                    
                    st.success(f"Données de plus de {days} jours supprimées")
                    st.rerun()
                except Exception as e:
                    st.error(f"Erreur: {e}")
    
    with col_act2:
        if st.button("📊 Exporter rapport complet", use_container_width=True, type="primary"):
            st.info("Génération du rapport en cours...")
            
            # Créer un rapport combiné
            report_data = []
            
            if detections:
                for d in detections[:50]:  # Limiter à 50 pour le rapport
                    report_data.append({
                        'Type': 'Détection',
                        'Date': d[2],
                        'Utilisateur': d[8],
                        'Marque': d[5],
                        'Modèle': d[6],
                        'Confiance': f"{d[3]*100:.1f}%",
                        'Fichier': d[1]
                    })
            
            if chats:
                for c in chats[:50]:
                    report_data.append({
                        'Type': 'Chat',
                        'Date': c[4],
                        'Utilisateur': c[6],
                        'Intention': c[3],
                        'Question': c[1][:50] + '...',
                        'Temps réponse': f"{c[5]:.2f}s"
                    })
            
            if report_data:
                df_report = pd.DataFrame(report_data)
                csv = df_report.to_csv(index=False)
                
                st.download_button(
                    label="📥 Télécharger rapport complet",
                    data=csv,
                    file_name=f"rapport_historique_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                    mime="text/csv"
                )
    
    with col_act3:
        if st.button("🔄 Rafraîchir les données", use_container_width=True):
            st.rerun()


if __name__ == "__main__":
    show_history()