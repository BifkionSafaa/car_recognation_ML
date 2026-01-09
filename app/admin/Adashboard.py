"""
Dashboard Administrateur - Système de Reconnaissance de Voitures
Vue d'ensemble complète avec KPIs et analytics avancées
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from app.database import DatabaseManager, AnalyticsManager


def apply_custom_styles():
    """Styles CSS professionnels pour le dashboard"""
    st.markdown("""
        <style>
        /* Variables de couleurs */
        :root {
            --primary: #667eea;
            --success: #05CD99;
            --warning: #FFA94D;
            --danger: #FF6565;
            --info: #00B4D8;
        }
        
        /* Cartes métriques */
        .metric-card {
            background: linear-gradient(135deg, var(--primary) 0%, #764ba2 100%);
            padding: 1.2rem;
            border-radius: 10px;
            color: white;
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
            transition: transform 0.2s;
            height: 140px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }
        
        .metric-card:hover {
            transform: translateY(-3px);
            box-shadow: 0 6px 12px rgba(0,0,0,0.15);
        }
        
        .metric-icon {
            font-size: 2rem;
            margin-bottom: 0.3rem;
        }
        
        .metric-label {
            font-size: 0.85rem;
            opacity: 0.95;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            font-weight: 500;
        }
        
        .metric-value {
            font-size: 2rem;
            font-weight: bold;
            margin: 0.3rem 0;
        }
        
        .metric-change {
            font-size: 0.8rem;
            opacity: 0.9;
        }
        
        /* Cartes graphiques */
        .chart-container {
            background: white;
            padding: 1.2rem;
            border-radius: 10px;
            box-shadow: 0 2px 6px rgba(0,0,0,0.08);
            margin-bottom: 1rem;
        }
        
        .chart-header {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            margin-bottom: 1rem;
            padding-bottom: 0.8rem;
            border-bottom: 2px solid #f0f0f0;
        }
        
        .chart-title {
            font-size: 1.1rem;
            font-weight: 600;
            color: #2D3748;
        }
        
        /* Header principal */
        .dashboard-header {
            border-radius: 12px;
            color: black;
            margin-bottom: 1.5rem;
        }
        
        .dashboard-title {
            font-size: 1.8rem;
            font-weight: bold;
            margin-bottom: 0.3rem;
        }
        
        .dashboard-subtitle {
            font-size: 0.95rem;
            opacity: 0.95;
        }
        
        /* Statistiques en ligne */
        .inline-stat {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0.8rem;
            background: #f8f9fa;
            border-radius: 8px;
            margin-bottom: 0.5rem;
        }
        
        .stat-label {
            font-size: 0.9rem;
            color: #6c757d;
        }
        
        .stat-value {
            font-size: 1.1rem;
            font-weight: bold;
            color: #2D3748;
        }
        
        /* Badges */
        .badge {
            padding: 0.25rem 0.6rem;
            border-radius: 12px;
            font-size: 0.8rem;
            font-weight: 600;
            display: inline-block;
        }
        
        .badge-success { background: #D4F4DD; color: #05CD99; }
        .badge-warning { background: #FFF4E5; color: #FFA94D; }
        .badge-info { background: #E5F6FD; color: #00B4D8; }
        .badge-danger { background: #FFE5E5; color: #FF6565; }
        
        /* Animation */
        @keyframes slideIn {
            from { opacity: 0; transform: translateY(15px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .animate-in {
            animation: slideIn 0.4s ease-out;
        }
        
        /* Responsive */
        @media (max-width: 768px) {
            .metric-card { height: auto; }
            .chart-container { padding: 1rem; }
        }
        </style>
    """, unsafe_allow_html=True)


def check_admin_access():
    """Vérifie les droits administrateur"""
    if not st.session_state.get('user_connected', False):
        return False
    
    current_user = st.session_state.get('current_user')
    if not current_user:
        return False
    
    db = DatabaseManager()
    try:
        conn = db._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT is_admin FROM users WHERE id = %s", (current_user['id'],))
        result = cursor.fetchone()
        conn.close()
        return result and result[0]
    except:
        return False


def render_kpi_card(icon, label, value, change, gradient="primary"):
    """Rendu d'une carte KPI"""
    gradients = {
        "primary": "linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
        "success": "linear-gradient(135deg, #05CD99 0%, #00B4D8 100%)",
        "warning": "linear-gradient(135deg, #FFA94D 0%, #FF6B6B 100%)",
        "info": "linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)"
    }
    
    st.markdown(f"""
        <div class="metric-card animate-in" style="background: {gradients[gradient]}">
            <div class="metric-icon">{icon}</div>
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-change">{change}</div>
        </div>
    """, unsafe_allow_html=True)


def show_admin_dashboard():
    """Dashboard administrateur principal"""
    
    # Vérification des droits
    if not check_admin_access():
        st.error("⛔ **Accès Refusé** • Vous devez être administrateur")
        st.stop()
    
    # Application des styles
    apply_custom_styles()
    
    # Header principal
    st.markdown("""
        <div class="dashboard-header animate-in">
            <div class="dashboard-title">🏠 Dashboard Administrateur</div>
            
        </div>
    """, unsafe_allow_html=True)
    
    # Initialisation
    db = DatabaseManager()
    analytics = AnalyticsManager(db._get_connection)
    
    # ======================
    # SECTION 1: KPIs PRINCIPAUX
    # ======================
    
    col1, col2, col3, col4 = st.columns(4)
    
    # KPI 1: Total Utilisateurs
    with col1:
        try:
            # Utiliser la nouvelle méthode
            total_users = db.get_all_users_count()
            active_users_30d = db.get_active_users_last_30_days()
            
            # Calculer nouveaux utilisateurs (7 derniers jours)
            conn = db._get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT COUNT(*) FROM users 
                WHERE created_at >= NOW() - INTERVAL '7 days'
            """)
            new_users = cursor.fetchone()[0] or 0
            conn.close()
            
            render_kpi_card(
                icon="👥",
                label="Total Utilisateurs",
                value=f"{total_users:,}",
                change=f"{active_users_30d} actifs (30j) | +{new_users} cette semaine",
                gradient="primary"
            )
        except Exception as e:
            render_kpi_card("👥", "Utilisateurs", "N/A", "", "primary")
    
    # KPI 2: Détections Totales
    with col2:
        kpi = analytics.get_kpi_metrics()
        total_detections = kpi.get('total_detections', 0)
        
        render_kpi_card(
            icon="🚗",
            label="Détections Totales",
            value=f"{total_detections:,}",
            change=f"{total_detections // 7} par jour (moy.)",
            gradient="success"
        )
    
    # KPI 3: Messages Chatbot
    with col3:
        # Utiliser la nouvelle méthode pour le total
        total_messages = db.get_total_messages_count()
        chat_stats = analytics.get_chat_stats()
        
        render_kpi_card(
            icon="💬",
            label="Messages Chat",
            value=f"{total_messages:,}",
            change=f"{chat_stats.get('total_sessions', 0)} conversations",
            gradient="warning"
        )
    
    # KPI 4: Taux de Réussite
    with col4:
        avg_conf = kpi.get('avg_confidence', 0) or 0
        success_rate = round(avg_conf * 100, 1)
        
        render_kpi_card(
            icon="🎯",
            label="Précision Moyenne",
            value=f"{success_rate}%",
            change="Confiance détection",
            gradient="info"
        )
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # ======================
    # SECTION 2: GRAPHIQUES D'ANALYSE
    # ======================
    st.markdown("### 📈 Analyse des Performances")
    
    # Graphique 1: Activité quotidienne (Largeur complète)
    st.markdown('<div class="chart-container animate-in">', unsafe_allow_html=True)
    st.markdown('<div class="chart-header"><span class="chart-title">📊 Activité Quotidienne (30 derniers jours)</span></div>', unsafe_allow_html=True)
    
    daily_stats = analytics.get_daily_stats(days=30)
    if daily_stats:
        df_daily = pd.DataFrame(daily_stats)
        df_daily['date'] = pd.to_datetime(df_daily['date'])
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=df_daily['date'],
            y=df_daily['detections'],
            name='Détections',
            mode='lines+markers',
            line=dict(color='#667eea', width=3),
            fill='tozeroy',
            fillcolor='rgba(102, 126, 234, 0.15)',
            marker=dict(size=6)
        ))
        
        fig.add_trace(go.Scatter(
            x=df_daily['date'],
            y=df_daily['chats'],
            name='Messages',
            mode='lines+markers',
            line=dict(color='#FFA94D', width=3),
            fill='tozeroy',
            fillcolor='rgba(255, 169, 77, 0.15)',
            marker=dict(size=6)
        ))
        
        fig.update_layout(
            height=320,
            hovermode="x unified",
            template="plotly_white",
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            margin=dict(l=20, r=20, t=10, b=20),
            xaxis=dict(showgrid=True, gridwidth=1, gridcolor='#f0f0f0'),
            yaxis=dict(showgrid=True, gridwidth=1, gridcolor='#f0f0f0')
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Graphiques 2 et 3: Distribution (2 colonnes)
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<div class="chart-container animate-in">', unsafe_allow_html=True)
        st.markdown('<div class="chart-header"><span class="chart-title">🚗 Top 10 Marques Détectées</span></div>', unsafe_allow_html=True)
        
        brands = analytics.get_brand_distribution(limit=10)
        if brands:
            df_brands = pd.DataFrame(brands)
            
            fig = px.bar(
                df_brands,
                x='detection_count',
                y='brand_name',
                orientation='h',
                color='avg_confidence',
                color_continuous_scale=['#FFE5E5', '#FFA94D', '#05CD99'],
                labels={'detection_count': 'Détections', 'brand_name': '', 'avg_confidence': 'Confiance'}
            )
            
            fig.update_layout(
                height=320,
                margin=dict(l=10, r=10, t=10, b=10),
                showlegend=False,
                xaxis=dict(showgrid=True, gridwidth=1, gridcolor='#f0f0f0'),
                yaxis=dict(showgrid=False)
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="chart-container animate-in">', unsafe_allow_html=True)
        st.markdown('<div class="chart-header"><span class="chart-title">📊 Distribution des Scores de Confiance</span></div>', unsafe_allow_html=True)
        
        conf_dist = analytics.get_confidence_distribution()
        if conf_dist:
            df_conf = pd.DataFrame(conf_dist)
            
            fig = go.Figure(data=[go.Pie(
                labels=df_conf['confidence_range'],
                values=df_conf['count'],
                hole=0.4,
                marker=dict(colors=['#FF6565', '#FFA94D', '#FFD93D', '#6BCF7F', '#05CD99']),
                textposition='inside',
                textinfo='label+percent',
                hovertemplate='<b>%{label}</b><br>Détections: %{value}<br>Pourcentage: %{percent}<extra></extra>'
            )])
            
            fig.update_layout(
                height=320,
                margin=dict(l=10, r=10, t=10, b=10),
                showlegend=False,
                annotations=[dict(
                    text=f'<b>{sum(df_conf["count"])}</b><br>Total',
                    x=0.5, y=0.5,
                    font_size=16,
                    showarrow=False
                )]
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # ======================
    # SECTION 3: STATISTIQUES DÉTAILLÉES
    # ======================
    st.markdown("### 📋 Statistiques Détaillées")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<div class="chart-container animate-in">', unsafe_allow_html=True)
        st.markdown('<div class="chart-header"><span class="chart-title">🎯 Performance Système</span></div>', unsafe_allow_html=True)
        
        # Stats système
        st.markdown(f"""
            <div class="inline-stat">
                <span class="stat-label">Précision moyenne</span>
                <span class="stat-value">{success_rate}%</span>
            </div>
        """, unsafe_allow_html=True)
        
        proc_time = kpi.get('avg_processing_time', 0) or 0
        st.markdown(f"""
            <div class="inline-stat">
                <span class="stat-label">Temps de traitement moyen</span>
                <span class="stat-value">{proc_time:.2f}s</span>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
            <div class="inline-stat">
                <span class="stat-label">Marques uniques détectées</span>
                <span class="stat-value">{kpi.get('unique_brands', 0)}</span>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
            <div class="inline-stat">
                <span class="stat-label">Modèles uniques détectés</span>
                <span class="stat-value">{kpi.get('unique_models', 0)}</span>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="chart-container animate-in">', unsafe_allow_html=True)
        st.markdown('<div class="chart-header"><span class="chart-title">💬 Statistiques Chatbot</span></div>', unsafe_allow_html=True)
        
        # Stats chatbot
        st.markdown(f"""
            <div class="inline-stat">
                <span class="stat-label">Messages totaux</span>
                <span class="stat-value">{chat_stats.get('total_messages', 0):,}</span>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
            <div class="inline-stat">
                <span class="stat-label">Sessions de conversation</span>
                <span class="stat-value">{chat_stats.get('total_sessions', 0)}</span>
            </div>
        """, unsafe_allow_html=True)
        
        resp_time = chat_stats.get('avg_response_time', 0) or 0
        st.markdown(f"""
            <div class="inline-stat">
                <span class="stat-label">Temps de réponse moyen</span>
                <span class="stat-value">{resp_time:.2f}s</span>
            </div>
        """, unsafe_allow_html=True)
        
        intent_conf = chat_stats.get('avg_intent_confidence', 0) or 0
        st.markdown(f"""
            <div class="inline-stat">
                <span class="stat-label">Confiance intention moyenne</span>
                <span class="stat-value">{(intent_conf * 100):.1f}%</span>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # ======================
    # SECTION 4: TABLEAUX D'ACTIVITÉ
    # ======================
    st.markdown("### 📑 Activités Récentes")
    
    tab1, tab2, tab3 = st.tabs(["👥 Top Utilisateurs", "🚗 Détections Récentes", "💬 Messages Récents"])
    
    with tab1:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        
        top_users = analytics.get_top_users(limit=10)
        if top_users:
            df_users = pd.DataFrame(top_users)
            df_users['last_activity'] = pd.to_datetime(df_users['last_activity'])
            df_users = df_users.sort_values('detections', ascending=False)
            
            df_display = df_users[['username', 'email', 'detections', 'messages', 'last_activity']].copy()
            df_display['last_activity'] = df_display['last_activity'].dt.strftime('%Y-%m-%d %H:%M')
            df_display.columns = ['👤 Utilisateur', '📧 Email', '🚗 Détections', '💬 Messages', '🕐 Dernière activité']
            
            st.dataframe(df_display, use_container_width=True, hide_index=True, height=350)
        else:
            st.info("Aucune donnée disponible")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    with tab2:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        
        recent_det = analytics.get_recent_detections(limit=15)
        if recent_det:
            df_det = pd.DataFrame(recent_det)
            df_det['created_at'] = pd.to_datetime(df_det['created_at'])
            df_det['confidence'] = (df_det['confidence'] * 100).round(1)
            df_det['processing_time'] = df_det['processing_time'].round(2)
            
            df_display = df_det[['username', 'brand', 'model', 'confidence', 'processing_time', 'created_at']].copy()
            df_display['created_at'] = df_display['created_at'].dt.strftime('%Y-%m-%d %H:%M')
            df_display.columns = ['👤 Utilisateur', '🏷️ Marque', '🚗 Modèle', '🎯 Confiance (%)', '⏱️ Temps (s)', '📅 Date']
            
            st.dataframe(df_display, use_container_width=True, hide_index=True, height=350)
        else:
            st.info("Aucune détection récente")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    with tab3:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        
        recent_chats = analytics.get_recent_chats(limit=15)
        if recent_chats:
            df_chats = pd.DataFrame(recent_chats)
            df_chats['created_at'] = pd.to_datetime(df_chats['created_at'])
            
            df_display = df_chats[['username', 'user_message', 'detected_intent', 'created_at']].copy()
            df_display['created_at'] = df_display['created_at'].dt.strftime('%Y-%m-%d %H:%M')
            df_display.columns = ['👤 Utilisateur', '💬 Message', '🎯 Intention', '📅 Date']
            
            st.dataframe(df_display, use_container_width=True, hide_index=True, height=350)
        else:
            st.info("Aucun message récent")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Footer
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f"""
        <div style="text-align: center; color: #A0AEC0; padding: 1.5rem 0; font-size: 0.85rem;">
            Dashboard v2.0 • Dernière mise à jour: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")} • 
            <span style="color: #05CD99;">●</span> Système Opérationnel
        </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    show_admin_dashboard()