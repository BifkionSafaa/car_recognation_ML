"""
Gestion des utilisateurs - Administration
"""
import streamlit as st
import pandas as pd
from datetime import datetime
from app.database import DatabaseManager
from app.admin.Adashboard import check_admin_access


def show_user_management():
    """Interface de gestion des utilisateurs"""
    
    # Vérifier l'accès admin
    if not check_admin_access():
        st.error("⛔ Accès refusé. Vous devez être administrateur pour accéder à cette page.")
        st.stop()
    
    st.title("👥 Gestion des utilisateurs")
    st.markdown("---")
    
    db = DatabaseManager()
    
    # Onglets
    tab1, tab2, tab3 = st.tabs(["📋 Liste des utilisateurs", "➕ Créer un utilisateur", "📊 Statistiques"])
    
    with tab1:
        # Liste des utilisateurs
        try:
            conn = db._get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT 
                    id,
                    username,
                    email,
                    first_name,
                    last_name,
                    is_admin,
                    is_active,
                    created_at,
                    last_login
                FROM users
                ORDER BY created_at DESC
            """)
            
            users = cursor.fetchall()
            conn.close()
            
            if users:
                df_users = pd.DataFrame(
                    users,
                    columns=['ID', 'Username', 'Email', 'Prénom', 'Nom', 'Admin', 'Actif', 'Créé le', 'Dernière connexion']
                )
                
                # Formater les booléens
                df_users['Admin'] = df_users['Admin'].map({True: '✅', False: '❌'})
                df_users['Actif'] = df_users['Actif'].map({True: '✅', False: '❌'})
                
                # Afficher avec filtres
                st.subheader(f"Total : {len(df_users)} utilisateurs")
                
                # Filtres
                col1, col2, col3 = st.columns(3)
                with col1:
                    show_admins = st.checkbox("Afficher seulement les admins")
                with col2:
                    show_active = st.checkbox("Afficher seulement les actifs")
                with col3:
                    search_term = st.text_input("Rechercher (nom/email)")
                
                # Appliquer les filtres
                filtered_df = df_users.copy()
                
                if show_admins:
                    filtered_df = filtered_df[filtered_df['Admin'] == '✅']
                
                if show_active:
                    filtered_df = filtered_df[filtered_df['Actif'] == '✅']
                
                if search_term:
                    mask = (
                        filtered_df['Username'].str.contains(search_term, case=False, na=False) |
                        filtered_df['Email'].str.contains(search_term, case=False, na=False) |
                        filtered_df['Prénom'].str.contains(search_term, case=False, na=False) |
                        filtered_df['Nom'].str.contains(search_term, case=False, na=False)
                    )
                    filtered_df = filtered_df[mask]
                
                # Afficher le tableau
                st.dataframe(
                    filtered_df,
                    use_container_width=True,
                    hide_index=True
                )
                
                # Actions sur les utilisateurs
                st.subheader("Actions")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    user_id = st.number_input("ID utilisateur", min_value=1, step=1)
                
                with col2:
                    action = st.selectbox(
                        "Action",
                        ["Changer rôle", "Activer/Désactiver", "Réinitialiser mot de passe"]
                    )
                
                with col3:
                    if st.button("Appliquer", use_container_width=True):
                        if action == "Changer rôle":
                            conn = db._get_connection()
                            cursor = conn.cursor()
                            cursor.execute("""
                                UPDATE users 
                                SET is_admin = NOT is_admin 
                                WHERE id = %s
                                RETURNING is_admin
                            """, (user_id,))
                            
                            result = cursor.fetchone()
                            conn.commit()
                            conn.close()
                            
                            if result:
                                new_role = "administrateur" if result[0] else "utilisateur"
                                st.success(f"✅ Rôle changé avec succès. Nouveau rôle : {new_role}")
                                st.rerun()
                        
                        elif action == "Activer/Désactiver":
                            conn = db._get_connection()
                            cursor = conn.cursor()
                            cursor.execute("""
                                UPDATE users 
                                SET is_active = NOT is_active 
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
                            st.warning("⚠️ Cette fonctionnalité nécessite une implémentation sécurisée")
            else:
                st.info("Aucun utilisateur trouvé")
                
        except Exception as e:
            st.error(f"Erreur : {e}")
    
    with tab2:
        # Création manuelle d'utilisateur
        st.subheader("Créer un nouvel utilisateur")
        
        with st.form("create_user_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                username = st.text_input("Nom d'utilisateur *")
                email = st.text_input("Email *")
                password = st.text_input("Mot de passe *", type="password")
            
            with col2:
                first_name = st.text_input("Prénom")
                last_name = st.text_input("Nom")
                is_admin = st.checkbox("Administrateur")
                is_active = st.checkbox("Actif", value=True)
            
            submitted = st.form_submit_button("Créer l'utilisateur")
            
            if submitted:
                # Validation
                if not username or not email or not password:
                    st.error("Les champs marqués d'un * sont obligatoires")
                else:
                    try:
                        # Vérifier si l'email existe déjà
                        if db.email_exists(email):
                            st.error("❌ Cet email est déjà utilisé")
                        else:
                            # Créer l'utilisateur
                            conn = db._get_connection()
                            cursor = conn.cursor()
                            
                            # Hacher le mot de passe (simplifié)
                            import hashlib
                            import secrets
                            salt = secrets.token_hex(16)
                            pwd_hash = hashlib.sha256((salt + password).encode()).hexdigest()
                            password_hash = f"{salt}|{pwd_hash}"
                            
                            cursor.execute("""
                                INSERT INTO users (
                                    username, email, password_hash, 
                                    first_name, last_name, is_admin, is_active
                                ) VALUES (%s, %s, %s, %s, %s, %s, %s)
                                RETURNING id, username, email
                            """, (username, email, password_hash, first_name, last_name, is_admin, is_active))
                            
                            user = cursor.fetchone()
                            conn.commit()
                            conn.close()
                            
                            st.success(f"✅ Utilisateur {username} créé avec succès !")
                            st.rerun()
                    
                    except Exception as e:
                        st.error(f"Erreur lors de la création : {e}")
    
    with tab3:
        # Statistiques utilisateurs
        st.subheader("Statistiques des utilisateurs")
        
        try:
            conn = db._get_connection()
            cursor = conn.cursor()
            
            # Statistiques de base
            cursor.execute("""
                SELECT 
                    COUNT(*) as total,
                    SUM(CASE WHEN is_admin THEN 1 ELSE 0 END) as admins,
                    SUM(CASE WHEN is_active THEN 1 ELSE 0 END) as actifs,
                    SUM(CASE WHEN last_login IS NULL THEN 1 ELSE 0 END) as jamais_connectes
                FROM users
            """)
            
            stats = cursor.fetchone()
            
            # Activité par jour
            cursor.execute("""
                SELECT 
                    DATE(created_at) as date,
                    COUNT(*) as nouveaux_utilisateurs
                FROM users
                WHERE created_at >= NOW() - INTERVAL '30 days'
                GROUP BY DATE(created_at)
                ORDER BY date
            """)
            
            activity = cursor.fetchall()
            
            conn.close()
            
            # Afficher les KPIs
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total", stats[0])
            
            with col2:
                st.metric("Administrateurs", stats[1])
            
            with col3:
                st.metric("Actifs", stats[2])
            
            with col4:
                st.metric("Jamais connectés", stats[3])
            
            # Graphique d'activité
            if activity:
                df_activity = pd.DataFrame(activity, columns=['Date', 'Nouveaux utilisateurs'])
                
                import plotly.express as px
                fig = px.bar(
                    df_activity,
                    x='Date',
                    y='Nouveaux utilisateurs',
                    title="Nouveaux utilisateurs (30 derniers jours)"
                )
                
                st.plotly_chart(fig, use_container_width=True)
        
        except Exception as e:
            st.error(f"Erreur : {e}")


if __name__ == "__main__":
    show_user_management()