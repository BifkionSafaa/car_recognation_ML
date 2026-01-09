"""
Configuration et monitoring système
"""
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
from app.database import DatabaseManager
from app.admin.Adashboard import check_admin_access


def show_system_config():
    """Configuration et monitoring système"""
    
    # Vérifier l'accès admin
    if not check_admin_access():
        st.error("⛔ Accès refusé. Vous devez être administrateur pour accéder à cette page.")
        st.stop()
    
    st.title("🛠️ Configuration système")
    st.markdown("---")
    
    db = DatabaseManager()
    
    # Onglets
    tab1, tab2, tab3, tab4 = st.tabs([
        "📋 Logs système", 
        "⚙️ Configuration", 
        "🔄 Maintenance", 
        "🔧 Base de données"
    ])
    
    with tab1:
        # Logs système
        st.subheader("Logs système")
        
        # Filtres
        col1, col2, col3 = st.columns(3)
        with col1:
            log_level = st.multiselect(
                "Niveau de log",
                ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
                default=["ERROR", "WARNING"]
            )
        
        with col2:
            days_back = st.slider("Nombre de jours", 1, 30, 7)
        
        with col3:
            limit_logs = st.slider("Nombre max de logs", 10, 1000, 100)
        
        # Bouton de rafraîchissement
        if st.button("🔄 Rafraîchir les logs", use_container_width=True):
            st.rerun()
        
        # Récupérer les logs
        try:
            conn = db._get_connection()
            cursor = conn.cursor()
            
            if log_level:
                placeholders = ','.join(['%s'] * len(log_level))
                query = f"""
                    SELECT 
                        id,
                        log_level,
                        logger_name,
                        message,
                        user_id,
                        ip_address,
                        created_at
                    FROM system_logs 
                    WHERE log_level IN ({placeholders})
                        AND created_at >= NOW() - INTERVAL '%s days'
                    ORDER BY created_at DESC 
                    LIMIT %s
                """
                params = (*log_level, days_back, limit_logs)
            else:
                query = """
                    SELECT 
                        id,
                        log_level,
                        logger_name,
                        message,
                        user_id,
                        ip_address,
                        created_at
                    FROM system_logs 
                    WHERE created_at >= NOW() - INTERVAL %s days
                    ORDER BY created_at DESC 
                    LIMIT %s
                """
                params = (days_back, limit_logs)
            
            cursor.execute(query, params)
            logs = cursor.fetchall()
            conn.close()
            
            if logs:
                df_logs = pd.DataFrame(
                    logs,
                    columns=['ID', 'Niveau', 'Module', 'Message', 'User ID', 'IP', 'Date']
                )
                
                # Colorer les lignes selon le niveau
                def color_row(row):
                    if row['Niveau'] == 'ERROR':
                        return ['background-color: #ffcccc'] * len(row)
                    elif row['Niveau'] == 'WARNING':
                        return ['background-color: #fff3cd'] * len(row)
                    elif row['Niveau'] == 'INFO':
                        return ['background-color: #d1ecf1'] * len(row)
                    else:
                        return [''] * len(row)
                
                styled_df = df_logs.style.apply(color_row, axis=1)
                st.dataframe(styled_df, use_container_width=True, hide_index=True)
                
                # Statistiques des logs
                st.subheader("Statistiques des logs")
                log_stats = df_logs['Niveau'].value_counts()
                
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("ERROR", log_stats.get('ERROR', 0))
                with col2:
                    st.metric("WARNING", log_stats.get('WARNING', 0))
                with col3:
                    st.metric("INFO", log_stats.get('INFO', 0))
                with col4:
                    st.metric("TOTAL", len(df_logs))
                
                # Graphique
                if not log_stats.empty:
                    fig = px.pie(
                        values=log_stats.values,
                        names=log_stats.index,
                        title="Distribution des niveaux de log"
                    )
                    st.plotly_chart(fig, use_container_width=True)
            else:
                st.success("✅ Aucun log trouvé pour les critères sélectionnés")
        
        except Exception as e:
            st.error(f"Erreur lors de la récupération des logs : {e}")
    
    with tab2:
        # Configuration
        st.subheader("Paramètres système")
        
        with st.form("system_config_form"):
            st.write("### Paramètres généraux")
            
            col1, col2 = st.columns(2)
            
            with col1:
                max_file_size = st.number_input(
                    "Taille max fichier (MB)",
                    min_value=1,
                    max_value=100,
                    value=10,
                    help="Taille maximale des images uploadées"
                )
                
                enable_registration = st.checkbox(
                    "Activer les inscriptions",
                    value=True,
                    help="Autoriser les nouveaux utilisateurs à s'inscrire"
                )
            
            with col2:
                detection_threshold = st.slider(
                    "Seuil de détection (%)",
                    min_value=50,
                    max_value=99,
                    value=75,
                    help="Confiance minimum pour valider une détection"
                )
                
                auto_delete_days = st.number_input(
                    "Suppression auto après (jours)",
                    min_value=0,
                    max_value=365,
                    value=90,
                    help="0 = désactivé"
                )
            
            st.write("### Paramètres chatbot")
            
            chatbot_enabled = st.checkbox("Activer le chatbot", value=True)
            chatbot_model = st.selectbox(
                "Modèle NLP",
                ["small", "medium", "large"],
                index=1
            )
            
            max_response_time = st.slider(
                "Temps réponse max (secondes)",
                min_value=1,
                max_value=30,
                value=5
            )
            
            if st.form_submit_button("💾 Sauvegarder la configuration"):
                st.success("✅ Configuration sauvegardée (simulation)")
                # Ici, vous sauvegarderiez dans une table de configuration
            
            # Section des clés API
            st.write("### 🔑 Clés API")
            
            api_key = st.text_input(
                "Clé API actuelle",
                type="password",
                disabled=True,
                value="••••••••••••••••••••••••••••••"
            )
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("🔄 Régénérer la clé API"):
                    st.warning("⚠️ Cette action invalidera toutes les requêtes en cours")
            
            with col2:
                if st.button("📋 Copier la clé API"):
                    st.info("Clé copiée dans le presse-papier (simulation)")
    
    with tab3:
        # Maintenance
        st.subheader("Maintenance système")
        
        st.warning("⚠️ Ces opérations peuvent affecter le fonctionnement du système")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("### Nettoyage des données")
            
            if st.button("🧹 Nettoyer les images temporaires"):
                st.info("Nettoyage des images temporaires... (simulation)")
            
            if st.button("🗑️ Purger les logs anciens"):
                st.info("Purging old logs... (simulation)")
            
            if st.button("📊 Optimiser la base de données"):
                st.info("Optimisation de la base... (simulation)")
        
        with col2:
            st.write("### Sauvegarde")
            
            if st.button("💾 Sauvegarde complète"):
                st.info("Lancement de la sauvegarde... (simulation)")
                progress = st.progress(0)
                for i in range(100):
                    progress.progress(i + 1)
                st.success("✅ Sauvegarde terminée")
            
            if st.button("📤 Exporter toutes les données"):
                st.info("Export en cours... (simulation)")
        
        st.write("### Redémarrage des services")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🔄 Redémarrer le serveur", type="secondary"):
                st.warning("⚠️ Le serveur va redémarrer. Cette opération prendra quelques secondes.")
        
        with col2:
            if st.button("⚡ Recharger les modèles", type="secondary"):
                st.info("Rechargement des modèles ML... (simulation)")
    
    with tab4:
        # Base de données
        st.subheader("Informations base de données")
        
        try:
            conn = db._get_connection()
            cursor = conn.cursor()
            
            # Taille des tables
            cursor.execute("""
                SELECT 
                    schemaname,
                    tablename,
                    pg_size_pretty(pg_total_relation_size(schemaname || '.' || tablename)) as total_size,
                    pg_size_pretty(pg_relation_size(schemaname || '.' || tablename)) as table_size,
                    pg_size_pretty(pg_total_relation_size(schemaname || '.' || tablename) - pg_relation_size(schemaname || '.' || tablename)) as index_size
                FROM pg_tables
                WHERE schemaname NOT IN ('pg_catalog', 'information_schema')
                ORDER BY pg_total_relation_size(schemaname || '.' || tablename) DESC
            """)
            
            tables = cursor.fetchall()
            
            # Statistiques
            cursor.execute("""
                SELECT 
                    COUNT(DISTINCT table_schema || '.' || table_name) as table_count,
                    SUM(row_count) as total_rows
                FROM (
                    SELECT 
                        table_schema,
                        table_name,
                        (xpath('/row/cnt/text()', xml_count))[1]::text::int as row_count
                    FROM (
                        SELECT 
                            table_schema, 
                            table_name, 
                            query_to_xml(format('SELECT COUNT(*) as cnt FROM %I.%I', table_schema, table_name), false, true, '') as xml_count
                        FROM information_schema.tables
                        WHERE table_schema NOT IN ('pg_catalog', 'information_schema')
                        AND table_type = 'BASE TABLE'
                    ) t
                ) t2
            """)
            
            stats = cursor.fetchone()
            conn.close()
            
            # Afficher les statistiques
            if stats:
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("📊 Tables", stats[0])
                
                with col2:
                    st.metric("📈 Lignes totales", f"{stats[1]:,}")
                
                with col3:
                    if tables:
                        total_size = sum(int(size.split()[0]) for _, _, size, _, _ in tables if 'MB' in size)
                        st.metric("💾 Taille totale", f"{total_size} MB")
                
                with col4:
                    st.metric("🔗 Connexions actives", "N/A")
            
            # Table des tailles
            if tables:
                df_tables = pd.DataFrame(
                    tables,
                    columns=['Schéma', 'Table', 'Taille totale', 'Taille table', 'Taille index']
                )
                
                st.dataframe(
                    df_tables,
                    use_container_width=True,
                    hide_index=True
                )
            
            # Informations de connexion
            st.subheader("Informations de connexion")
            
            info_col1, info_col2 = st.columns(2)
            
            with info_col1:
                st.info(f"**Hôte:** `localhost`\n\n**Port:** `5432`\n\n**Base:** `car_recognition`")
            
            with info_col2:
                st.info(f"**Utilisateur:** `postgres`\n\n**Version:** `PostgreSQL 15`\n\n**Encodage:** `UTF8`")
            
            # Tester la connexion
            if st.button("🧪 Tester la connexion BD"):
                try:
                    conn = db._get_connection()
                    cursor = conn.cursor()
                    cursor.execute("SELECT version()")
                    version = cursor.fetchone()[0]
                    conn.close()
                    
                    st.success(f"✅ Connexion réussie\n\n`{version}`")
                except Exception as e:
                    st.error(f"❌ Échec de connexion: {e}")
        
        except Exception as e:
            st.error(f"Erreur: {e}")


if __name__ == "__main__":
    show_system_config()