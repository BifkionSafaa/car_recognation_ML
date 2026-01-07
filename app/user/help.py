"""
Page d'aide et guide utilisateur
Contient le guide utilisateur, tutoriels, FAQ et support
"""
import streamlit as st

def show_help():
    """Affiche la page d'aide avec guide utilisateur, tutoriels et FAQ"""
    
    st.title("📚 Guide Utilisateur & Aide")
    
    # Onglets pour organiser le contenu
    tab1, tab2, tab3, tab4 = st.tabs([
        "📖 Guide Utilisateur",
        "🎓 Tutoriels",
        "❓ FAQ",
        "🆘 Support"
    ])
    
    # ========== ONGLET 1: GUIDE UTILISATEUR ==========
    with tab1:
        st.header("📖 Guide Utilisateur")
        
        st.markdown("### 🏠 Page d'Accueil")
        st.markdown("""
        La page d'accueil vous donne une vue d'ensemble du système :
        - **Fonctionnalités principales** : Détection, Chatbot, Dashboard
        - **Guide de démarrage rapide** : Comment commencer à utiliser l'application
        - **Informations techniques** : Technologies utilisées
        """)
        
        st.markdown("### 🔍 Page Détection")
        st.markdown("""
        **Comment analyser une image de voiture :**
        
        1. **Uploader une image** :
           - Cliquez sur "Upload a car image"
           - Sélectionnez une image (JPG, PNG, BMP)
           - Taille max : 50 MB
        
        2. **Attendre l'analyse** :
           - Le système détecte automatiquement les voitures
           - Chaque voiture est identifiée (marque, modèle)
           - Un score de confiance est affiché
        
        3. **Voir les résultats** :
           - Image avec bounding boxes (cadres jaunes)
           - Liste des voitures détectées
           - Marque, modèle, confiance pour chaque voiture
        
        4. **Télécharger le rapport PDF** :
           - Cliquez sur "Télécharger le rapport PDF"
           - Un rapport professionnel est généré
        """)
        
        st.markdown("### 💬 Page Chatbot")
        st.markdown("""
        **Comment utiliser le chatbot :**
        
        1. **Poser une question** :
           - Tapez votre question dans le champ de texte
           - Exemples :
             - "Quelle est la consommation de Toyota Corolla ?"
             - "Je cherche une voiture de famille"
             - "Ma voiture fait un bruit étrange"
        
        2. **Types de questions supportées** :
           - **Spécifications** : Consommation, puissance, prix, etc.
           - **Recommandations** : Voitures selon vos critères
           - **Réparations** : Diagnostic de pannes
           - **Comparaisons** : Comparer deux modèles
        
        3. **Voir l'historique** :
           - Toutes vos conversations sont sauvegardées
           - Vous pouvez revoir vos questions précédentes
        """)
        
        st.markdown("### 📊 Page Dashboard")
        st.markdown("""
        **Visualiser vos statistiques :**
        
        - **Métriques générales** : Nombre de détections, précision moyenne
        - **Graphiques** : Évolution dans le temps, répartition par marque
        - **Analytics prédictives** : Prédictions de volume, tendances
        - **Insights automatiques** : Recommandations basées sur vos données
        """)
        
        st.markdown("### 📄 Page Rapports")
        st.markdown("""
        **Consulter vos rapports PDF :**
        
        - Voir tous les rapports générés
        - Télécharger les rapports précédents
        - Filtrer par date ou nombre de voitures détectées
        """)
    
    # ========== ONGLET 2: TUTORIELS ==========
    with tab2:
        st.header("🎓 Tutoriels")
        
        st.markdown("### Tutoriel 1 : Analyser une image")
        with st.expander("Voir les étapes", expanded=False):
            st.markdown("""
            **Étape 1** : Allez sur la page "Détection"
            
            **Étape 2** : Cliquez sur "Upload a car image"
            
            **Étape 3** : Sélectionnez votre image
            
            **Étape 4** : Attendez quelques secondes
            
            **Étape 5** : Voyez les résultats avec les voitures détectées
            
            **Étape 6** : Téléchargez le rapport PDF si vous le souhaitez
            """)
        
        st.markdown("### Tutoriel 2 : Obtenir des recommandations")
        with st.expander("Voir les étapes", expanded=False):
            st.markdown("""
            **Étape 1** : Allez sur la page "Chatbot"
            
            **Étape 2** : Posez une question comme :
            - "Je cherche une voiture de famille"
            - "Voitures avec prix moins de 30000€"
            - "Voitures économes en carburant"
            
            **Étape 3** : Le chatbot vous donnera des recommandations personnalisées
            
            **Étape 4** : Vous pouvez poser des questions de suivi pour plus de détails
            """)
        
        st.markdown("### Tutoriel 3 : Générer un rapport PDF")
        with st.expander("Voir les étapes", expanded=False):
            st.markdown("""
            **Étape 1** : Analysez une image (voir Tutoriel 1)
            
            **Étape 2** : Une fois les résultats affichés, cliquez sur "Télécharger le rapport PDF"
            
            **Étape 3** : Le rapport est généré automatiquement
            
            **Étape 4** : Le rapport est téléchargé sur votre ordinateur
            
            **Étape 5** : Vous pouvez aussi voir tous vos rapports dans la page "Rapports"
            """)
        
        st.markdown("### Tutoriel 4 : Consulter les statistiques")
        with st.expander("Voir les étapes", expanded=False):
            st.markdown("""
            **Étape 1** : Allez sur la page "Dashboard"
            
            **Étape 2** : Explorez les différentes sections :
            - Métriques générales
            - Graphiques d'évolution
            - Analytics prédictives
            - Insights automatiques
            
            **Étape 3** : Utilisez les filtres pour voir des périodes spécifiques
            """)
    
    # ========== ONGLET 3: FAQ ==========
    with tab3:
        st.header("❓ Questions Fréquentes (FAQ)")
        
        faq_items = [
            {
                "question": "Pourquoi mon image n'est pas détectée ?",
                "answer": """
                Plusieurs raisons possibles :
                - L'image ne contient pas de voiture visible
                - La voiture est trop petite ou floue
                - L'image est de mauvaise qualité
                - Essayez avec une image plus claire et nette
                """
            },
            {
                "question": "Comment améliorer la précision de détection ?",
                "answer": """
                - Utilisez des images de bonne qualité (haute résolution)
                - Assurez-vous que la voiture est bien visible
                - Évitez les images trop sombres ou floues
                - La voiture doit être au centre de l'image si possible
                """
            },
            {
                "question": "Le chatbot ne comprend pas ma question, que faire ?",
                "answer": """
                - Reformulez votre question différemment
                - Utilisez des mots-clés simples (marque, modèle, consommation, prix)
                - Essayez en français ou en anglais
                - Le chatbot peut poser des questions de clarification
                """
            },
            {
                "question": "Comment télécharger mes rapports PDF ?",
                "answer": """
                - Après une analyse, cliquez sur "Télécharger le rapport PDF"
                - Ou allez dans la page "Rapports" pour voir tous vos rapports
                - Cliquez sur "Télécharger" à côté du rapport souhaité
                """
            },
            {
                "question": "Quels formats d'image sont supportés ?",
                "answer": """
                Formats supportés :
                - JPG / JPEG
                - PNG
                - BMP
                - WEBP
                Taille maximum : 50 MB
                """
            },
            {
                "question": "Combien de temps prend l'analyse d'une image ?",
                "answer": """
                - En moyenne : 2-5 secondes par image
                - Dépend de la taille de l'image
                - Dépend du nombre de voitures détectées
                - Plus rapide si l'image a déjà été analysée (cache)
                """
            },
            {
                "question": "Puis-je analyser plusieurs images à la fois ?",
                "answer": """
                - Actuellement, une image à la fois
                - Vous pouvez analyser plusieurs images successivement
                - Toutes vos analyses sont sauvegardées dans l'historique
                """
            },
            {
                "question": "Comment voir mes analyses précédentes ?",
                "answer": """
                - Allez sur la page "Historique"
                - Vous verrez toutes vos détections précédentes
                - Vous pouvez filtrer par date ou marque
                """
            }
        ]
        
        for i, item in enumerate(faq_items, 1):
            with st.expander(f"Q{i}: {item['question']}", expanded=False):
                st.markdown(item['answer'])
    
    # ========== ONGLET 4: SUPPORT ==========
    with tab4:
        st.header("🆘 Support & Dépannage")
        
        st.markdown("### 🔧 Dépannage")
        
        st.markdown("#### Problème : L'image ne se charge pas")
        st.markdown("""
        **Solutions :**
        - Vérifiez que le format est supporté (JPG, PNG, BMP)
        - Vérifiez que la taille est < 50 MB
        - Essayez avec une autre image
        - Rafraîchissez la page
        """)
        
        st.markdown("#### Problème : L'analyse prend trop de temps")
        st.markdown("""
        **Solutions :**
        - C'est normal pour la première analyse (chargement des modèles)
        - Les analyses suivantes seront plus rapides
        - Vérifiez votre connexion internet
        - Réduisez la taille de l'image si elle est très grande
        """)
        
        st.markdown("#### Problème : Le chatbot ne répond pas")
        st.markdown("""
        **Solutions :**
        - Vérifiez votre connexion internet
        - Reformulez votre question
        - Essayez une question plus simple
        - Rafraîchissez la page
        """)
        
        st.markdown("### 📞 Obtenir de l'aide")
        st.markdown("""
        Si vous rencontrez un problème :
        
        1. **Consultez la FAQ** (onglet FAQ ci-dessus)
        2. **Vérifiez le dépannage** (section ci-dessus)
        3. **Contactez le support** :
           - Ouvrez une issue sur le repository
           - Décrivez votre problème en détail
           - Incluez des captures d'écran si possible
        """)
        
        st.markdown("### 💡 Conseils")
        st.info("""
        **Pour de meilleurs résultats :**
        - Utilisez des images de bonne qualité
        - Assurez-vous que la voiture est bien visible
        - Posez des questions claires au chatbot
        - Consultez régulièrement le dashboard pour voir vos statistiques
        """)



