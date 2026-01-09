""" Gestion des comptes utilisateurs - Admin """
import streamlit as st
import pandas as pd
from datetime import datetime
from app.database import DatabaseManager

def show_user_manager():
    """Interface de gestion des utilisateurs"""
    
    # En-tête professionnel
    st.markdown("""
        <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 2rem; border-radius: 10px; margin-bottom: 2rem;'>
            <h1 style='color: white; margin: 0; font-size: 2.5rem;'>
                👥 Gestion des Utilisateurs
            </h1>
            <p style='color: rgba(255,255,255,0.9); margin: 0.5rem 0 0 0; font-size: 1.1rem;'>
                Administration centralisée des comptes et permissions
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    db = DatabaseManager()
    
    # Onglets avec icônes
    tab1, tab2, tab3 = st.tabs([
        "📋 Liste des utilisateurs", 
        "➕ Créer un compte", 
        "📊 Statistiques & Analyse"
    ])
    
    with tab1:
        show_users_list(db)
    
    with tab2:
        show_create_user(db)
    
    with tab3:
        show_statistics(db)


def show_users_list(db):
    """Affichage de la liste des utilisateurs"""
    try:
        users = db.get_all_users()
        
        if users:
            df_users = pd.DataFrame(users)
            
            # Formater les dates
            if 'created_at' in df_users.columns:
                df_users['created_at'] = pd.to_datetime(df_users['created_at']).dt.strftime('%d/%m/%Y %H:%M')
            if 'last_login' in df_users.columns:
                df_users['last_login'] = pd.to_datetime(df_users['last_login']).dt.strftime('%d/%m/%Y %H:%M')
            
            # En-tête avec compteur
            st.markdown(f"""
                <div style='background-color: #f8f9fa; padding: 1rem; border-radius: 8px; 
                            border-left: 4px solid #667eea; margin-bottom: 1.5rem;'>
                    <h3 style='margin: 0; color: #2c3e50;'>
                        👤 {len(df_users)} utilisateur(s) enregistré(s)
                    </h3>
                </div>
            """, unsafe_allow_html=True)
            
            # Filtres dans un container stylisé
            with st.container():
                st.markdown("**🔍 Filtres de recherche**")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    filter_role = st.selectbox(
                        "Rôle",
                        ["Tous", "Administrateurs", "Utilisateurs"],
                        key="filter_role"
                    )
                
                with col2:
                    filter_status = st.selectbox(
                        "Statut",
                        ["Tous", "Actifs", "Inactifs"],
                        key="filter_status"
                    )
                
                with col3:
                    search_term = st.text_input(
                        "🔎 Rechercher", 
                        placeholder="Nom, email...",
                        key="search_user"
                    )
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Appliquer filtres
            filtered_df = df_users.copy()
            
            if filter_role == "Administrateurs":
                filtered_df = filtered_df[filtered_df['is_admin'] == True]
            elif filter_role == "Utilisateurs":
                filtered_df = filtered_df[filtered_df['is_admin'] == False]
            
            if filter_status == "Actifs":
                filtered_df = filtered_df[filtered_df['is_active'] == True]
            elif filter_status == "Inactifs":
                filtered_df = filtered_df[filtered_df['is_active'] == False]
            
            if search_term:
                mask = (
                    filtered_df['username'].str.contains(search_term, case=False, na=False) |
                    filtered_df['email'].str.contains(search_term, case=False, na=False) |
                    filtered_df['first_name'].str.contains(search_term, case=False, na=False) |
                    filtered_df['last_name'].str.contains(search_term, case=False, na=False)
                )
                filtered_df = filtered_df[mask]
            
            # Afficher résultats de filtrage
            if len(filtered_df) != len(df_users):
                st.info(f"📌 {len(filtered_df)} résultat(s) trouvé(s)")
            
            # Tableau des utilisateurs
            st.dataframe(
                filtered_df,
                use_container_width=True,
                column_config={
                    "id": st.column_config.NumberColumn("ID", width="small"),
                    "username": st.column_config.TextColumn("Username", width="medium"),
                    "email": st.column_config.TextColumn("Email", width="medium"),
                    "first_name": st.column_config.TextColumn("Prénom", width="small"),
                    "last_name": st.column_config.TextColumn("Nom", width="small"),
                    "is_admin": st.column_config.CheckboxColumn("Admin", width="small"),
                    "is_active": st.column_config.CheckboxColumn("Actif", width="small"),
                    "created_at": st.column_config.TextColumn("Créé le", width="medium"),
                    "last_login": st.column_config.TextColumn("Dernière connexion", width="medium")
                },
                hide_index=True,
                height=400
            )
            
            # Section Actions
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("""
                <div style='background-color: #fff3cd; padding: 1rem; border-radius: 8px; 
                            border-left: 4px solid #ffc107; margin: 1.5rem 0;'>
                    <h4 style='margin: 0; color: #856404;'>🔧 Actions sur utilisateur</h4>
                </div>
            """, unsafe_allow_html=True)
            
            with st.container():
                col1, col2, col3 = st.columns([1, 2, 1])
                
                with col1:
                    user_id = st.number_input(
                        "ID utilisateur", 
                        min_value=1, 
                        step=1,
                        key="action_user_id"
                    )
                
                with col2:
                    action = st.selectbox(
                        "Action à effectuer",
                        [
                            "Changer rôle admin/user",
                            "Activer/Désactiver compte",
                            "Réinitialiser mot de passe",
                            "Voir l'activité"
                        ],
                        key="user_action"
                    )
                
                with col3:
                    st.markdown("<br>", unsafe_allow_html=True)
                    apply_action = st.button(
                        "▶️ Appliquer", 
                        use_container_width=True,
                        type="primary"
                    )
            
            if apply_action and user_id:
                handle_user_action(db, user_id, action)
        
        else:
            st.info("ℹ️ Aucun utilisateur dans la base de données")
    
    except Exception as e:
        st.error(f"❌ Erreur: {str(e)}")


def handle_user_action(db, user_id, action):
    """Gestion des actions sur utilisateur"""
    try:
        if action == "Changer rôle admin/user":
            conn = db._get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE users 
                SET is_admin = NOT is_admin, 
                    updated_at = CURRENT_TIMESTAMP 
                WHERE id = %s 
                RETURNING is_admin
            """, (user_id,))
            result = cursor.fetchone()
            conn.commit()
            conn.close()
            
            if result:
                new_role = "administrateur" if result[0] else "utilisateur"
                st.success(f"✅ Rôle changé avec succès : **{new_role}**")
                st.rerun()
        
        elif action == "Activer/Désactiver compte":
            conn = db._get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE users 
                SET is_active = NOT is_active, 
                    updated_at = CURRENT_TIMESTAMP 
                WHERE id = %s 
                RETURNING is_active
            """, (user_id,))
            result = cursor.fetchone()
            conn.commit()
            conn.close()
            
            if result:
                status = "activé" if result[0] else "désactivé"
                st.success(f"✅ Compte {status} avec succès")
                st.rerun()
        
        elif action == "Réinitialiser mot de passe":
            st.warning("⚠️ Cette fonctionnalité nécessite un système d'email configuré")
            st.info("💡 Recommandation : Mettre en place un système d'envoi d'email sécurisé")
        
        elif action == "Voir l'activité":
            show_user_activity(db, user_id)
    
    except Exception as e:
        st.error(f"❌ Erreur lors de l'action : {str(e)}")


def show_user_activity(db, user_id):
    """Affichage de l'activité d'un utilisateur"""
    try:
        conn = db._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                COUNT(DISTINCT d.id) as detections,
                COUNT(DISTINCT ch.id) as chats,
                MAX(d.created_at) as last_detection,
                MAX(ch.created_at) as last_chat
            FROM users u
            LEFT JOIN detections d ON u.id = d.user_id
            LEFT JOIN chat_history ch ON u.id = ch.user_id
            WHERE u.id = %s
            GROUP BY u.id
        """, (user_id,))
        activity = cursor.fetchone()
        conn.close()
        
        if activity:
            user_id_str = str(user_id) if user_id is not None else "N/A"
            st.markdown(f"""
                <div style='background-color: #d1ecf1; padding: 1rem; border-radius: 8px; 
                            border-left: 4px solid #17a2b8; margin-top: 1rem;'>
                    <h5 style='color: #0c5460; margin: 0;'>📊 Activité de l'utilisateur #{user_id_str}</h5>
                </div>
            """, unsafe_allow_html=True)
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("🔍 Détections", activity[0] or 0)
            with col2:
                st.metric("💬 Messages", activity[1] or 0)
            with col3:
                st.metric("📅 Dernière détection", 
                         activity[2].strftime('%d/%m/%Y') if activity[2] else 'Jamais')
            with col4:
                st.metric("📅 Dernier message", 
                         activity[3].strftime('%d/%m/%Y') if activity[3] else 'Jamais')
        else:
            st.warning("⚠️ Aucune activité trouvée pour cet utilisateur")
    
    except Exception as e:
        st.error(f"❌ Erreur: {str(e)}")


def show_create_user(db):
    """Formulaire de création d'utilisateur"""
    st.markdown("""
        <div style='background-color: #d4edda; padding: 1rem; border-radius: 8px; 
                    border-left: 4px solid #28a745; margin-bottom: 1.5rem;'>
            <h4 style='margin: 0; color: #155724;'>➕ Créer un nouveau compte utilisateur</h4>
        </div>
    """, unsafe_allow_html=True)
    
    with st.form("create_user_admin", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Informations de connexion**")
            username = st.text_input("Nom d'utilisateur *", key="new_username")
            email = st.text_input("Email *", key="new_email")
            temp_password = st.text_input("Mot de passe temporaire *", type="password", key="new_password")
        
        with col2:
            st.markdown("**Informations personnelles**")
            first_name = st.text_input("Prénom", key="new_firstname")
            last_name = st.text_input("Nom", key="new_lastname")
            
            st.markdown("**Permissions**")
            col_a, col_b = st.columns(2)
            with col_a:
                is_admin = st.checkbox("🔑 Administrateur", key="new_is_admin")
            with col_b:
                is_active = st.checkbox("✅ Compte actif", value=True, key="new_is_active")
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        col_submit1, col_submit2, col_submit3 = st.columns([1, 1, 2])
        with col_submit2:
            submitted = st.form_submit_button("✅ Créer le compte", type="primary", use_container_width=True)
    
    if submitted:
        if not username or not email or not temp_password:
            st.error("❌ Les champs marqués d'un astérisque (*) sont obligatoires")
        else:
            try:
                if db.email_exists(email):
                    st.error("❌ Cet email est déjà utilisé")
                else:
                    user = db.create_user_with_role(
                        f"{first_name} {last_name}".strip() or username,
                        email,
                        temp_password,
                        "admin" if is_admin else "user"
                    )
                    
                    if user:
                        if not is_active:
                            conn = db._get_connection()
                            cursor = conn.cursor()
                            cursor.execute("""
                                UPDATE users 
                                SET is_active = %s 
                                WHERE id = %s
                            """, (is_active, user['id']))
                            conn.commit()
                            conn.close()
                        
                        st.success(f"✅ Compte **{username}** créé avec succès !")
                        st.balloons()
                        st.rerun()
                    else:
                        st.error("❌ Erreur lors de la création du compte")
            
            except Exception as e:
                st.error(f"❌ Erreur: {str(e)}")


def show_statistics(db):
    """Affichage des statistiques"""
    st.markdown("""
        <div style='background-color: #cce5ff; padding: 1rem; border-radius: 8px; 
                    border-left: 4px solid #004085; margin-bottom: 1.5rem;'>
            <h4 style='margin: 0; color: #004085;'>📊 Statistiques et analyse des utilisateurs</h4>
        </div>
    """, unsafe_allow_html=True)
    
    try:
        conn = db._get_connection()
        cursor = conn.cursor()
        
        # Statistiques globales
        cursor.execute("""
            SELECT 
                COUNT(*) as total_users,
                SUM(CASE WHEN is_admin THEN 1 ELSE 0 END) as admins,
                SUM(CASE WHEN is_active THEN 1 ELSE 0 END) as active_users,
                SUM(CASE WHEN last_login IS NULL THEN 1 ELSE 0 END) as never_logged_in,
                SUM(CASE WHEN created_at >= CURRENT_DATE - INTERVAL '7 days' THEN 1 ELSE 0 END) as new_last_week
            FROM users
        """)
        stats = cursor.fetchone()
        
        if stats:
            st.markdown("### 📈 Vue d'ensemble")
            col1, col2, col3, col4, col5 = st.columns(5)
            
            with col1:
                st.metric(
                    "👥 Total", 
                    stats[0],
                    help="Nombre total d'utilisateurs"
                )
            
            with col2:
                st.metric(
                    "🔑 Admins", 
                    stats[1],
                    help="Nombre d'administrateurs"
                )
            
            with col3:
                st.metric(
                    "✅ Actifs", 
                    stats[2],
                    delta=f"{(stats[2]/stats[0]*100):.1f}%" if stats[0] > 0 else "0%",
                    help="Comptes actifs"
                )
            
            with col4:
                st.metric(
                    "⏸️ Inactifs", 
                    stats[3],
                    help="Utilisateurs jamais connectés"
                )
            
            with col5:
                st.metric(
                    "🆕 Nouveaux (7j)", 
                    stats[4],
                    help="Inscriptions derniers 7 jours"
                )
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Graphique d'inscription
        cursor.execute("""
            SELECT 
                DATE(created_at) as date, 
                COUNT(*) as new_users
            FROM users
            WHERE created_at >= CURRENT_DATE - INTERVAL '30 days'
            GROUP BY DATE(created_at)
            ORDER BY date
        """)
        registrations = cursor.fetchall()
        conn.close()
        
        if registrations:
            st.markdown("### 📅 Évolution des inscriptions (30 derniers jours)")
            df_reg = pd.DataFrame(registrations, columns=['Date', 'Nouveaux utilisateurs'])
            
            import plotly.express as px
            fig = px.bar(
                df_reg,
                x='Date',
                y='Nouveaux utilisateurs',
                title="",
                color='Nouveaux utilisateurs',
                color_continuous_scale='Viridis'
            )
            
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(size=12),
                xaxis_title="Date",
                yaxis_title="Nombre d'inscriptions",
                showlegend=False,
                height=400
            )
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("📊 Aucune inscription dans les 30 derniers jours")
    
    except Exception as e:
        st.error(f"❌ Erreur lors du chargement des statistiques : {str(e)}")


if __name__ == "__main__":
    show_user_manager()