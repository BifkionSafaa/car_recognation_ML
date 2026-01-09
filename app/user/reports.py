"""
PDF Reports History Page - Display and manage generated PDF reports
"""
import streamlit as st
from pathlib import Path
import base64
from datetime import datetime
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.database import DatabaseManager
from src.logger import setup_logger

logger = setup_logger(__name__)

def show_reports():
    """Display PDF reports history page"""
    
    st.title("📄 Historique des Rapports PDF")
    st.markdown("---")
    
    # Initialize database manager
    try:
        db_manager = DatabaseManager()
    except Exception as e:
        st.error(f"❌ Erreur de connexion à la base de données: {e}")
        st.info("💡 Assurez-vous que PostgreSQL est configuré correctement.")
        return
    
    # Get reports from database
    reports = db_manager.get_pdf_reports_by_user(user_id=None, limit=100)
    
    if not reports:
        st.info("📭 Aucun rapport PDF généré pour le moment.")
        st.markdown("""
        **💡 Comment générer un rapport ?**
        1. Allez sur la page **🔍 Detection**
        2. Uploadez une image
        3. Cliquez sur **📥 Générer le rapport PDF**
        4. Le rapport sera sauvegardé ici automatiquement
        """)
        return
    
    st.success(f"📊 {len(reports)} rapport(s) trouvé(s)")
    st.markdown("---")
    
    # Display reports in a table
    for i, report in enumerate(reports):
        if not report or not isinstance(report, dict):
            continue
        with st.container():
            # Report card
            col1, col2, col3 = st.columns([3, 2, 1])
            
            with col1:
                report_filename_display = report.get('report_filename') if report else None
                report_filename_display = report_filename_display or 'Rapport inconnu'
                st.markdown(f"### 📄 {report_filename_display}")
                report_summary = report.get('report_summary') if report else None
                if report_summary:
                    st.caption(report_summary)
            
            with col2:
                # Report metadata
                created_at = report.get('created_at')
                if created_at:
                    if isinstance(created_at, str):
                        try:
                            created_at = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                        except:
                            pass
                    if isinstance(created_at, datetime):
                        st.caption(f"📅 {created_at.strftime('%d/%m/%Y %H:%M')}")
                
                file_size = report.get('file_size', 0)
                if file_size:
                    size_mb = file_size / (1024 * 1024)
                    st.caption(f"💾 {size_mb:.2f} MB")
                
                num_cars = report.get('num_cars_detected', 0)
                if num_cars:
                    st.caption(f"🚗 {num_cars} voiture(s)")
            
            with col3:
                report_id = report.get('id')
                report_path = report.get('report_path')
                
                # Ensure report_id is not None
                if report_id is None:
                    st.warning("⚠️ ID de rapport manquant")
                    continue
                
                # View and download buttons
                if report_path and Path(report_path).exists():
                    try:
                        # Read PDF file
                        with open(report_path, "rb") as pdf_file:
                            pdf_bytes = pdf_file.read()
                        
                        # Use session state to track which report is being viewed
                        report_id_str = str(report_id)
                        view_key = f"view_report_{report_id_str}"
                        if view_key not in st.session_state:
                            st.session_state[view_key] = False
                        
                        # View button (shows PDF in full size below)
                        if st.button("👁️ Voir", key=f"view_btn_{report_id_str}_{i}", width='stretch'):
                            st.session_state[view_key] = not st.session_state[view_key]
                        
                        # Download button
                        report_filename = report.get('report_filename') or 'rapport.pdf'
                        st.download_button(
                            label="⬇️ Télécharger",
                            data=pdf_bytes,
                            file_name=report_filename,
                            mime="application/pdf",
                            key=f"download_{report_id_str}_{i}",
                            width='stretch'
                        )
                        
                        # Show PDF viewer in full size when "Voir" is clicked (below the list)
                        if st.session_state[view_key]:
                            # This will be rendered after the loop
                            pass
                    except Exception as e:
                        st.error(f"❌ Erreur: {str(e)}")
                        logger.error(f"Error reading PDF report {report_id_str}: {e}")
                else:
                    st.warning("⚠️ Fichier introuvable")
            
            st.markdown("---")
            
            # Display full-size PDF viewers for reports that are being viewed
            for report_view in reports:
                if not report_view or not isinstance(report_view, dict):
                    continue
                    
                report_id = report_view.get('id')
                if report_id is None:
                    continue
                    
                report_id_str = str(report_id)
                report_path = report_view.get('report_path')
                report_filename = report_view.get('report_filename') or 'rapport.pdf'
                view_key = f"view_report_{report_id_str}"
                
                if st.session_state.get(view_key, False) and report_path and Path(report_path).exists():
                    try:
                        with open(report_path, "rb") as pdf_file:
                            pdf_bytes = pdf_file.read()
                        
                        pdf_base64 = base64.b64encode(pdf_bytes).decode('utf-8')
                        
                        st.markdown("---")
                        st.markdown(f"### 📄 Rapport: {report_filename}")
                        
                        # Full-size PDF viewer using all available space
                        pdf_display = f"""
                        <div style="width: 100%; height: 1200px; border: 3px solid #667eea; border-radius: 10px; overflow: hidden; margin: 20px 0;">
                            <iframe src="data:application/pdf;base64,{pdf_base64}#toolbar=1&navpanes=1&scrollbar=1&zoom=page-width" 
                                    width="100%" 
                                    height="100%" 
                                    style="border: none;">
                                <p>Votre navigateur ne supporte pas l'affichage de PDF. 
                                <a href="data:application/pdf;base64,{pdf_base64}" download="{report_filename}">Téléchargez le PDF</a>.</p>
                            </iframe>
                        </div>
                        """
                        st.markdown(pdf_display, unsafe_allow_html=True)
                        
                        # Close button
                        if st.button(f"❌ Fermer la vue", key=f"close_view_{report_id_str}"):
                            st.session_state[view_key] = False
                            st.rerun()
                        
                        st.markdown("---")
                    except Exception as e:
                        logger.error(f"Error displaying PDF {report_id_str}: {e}")
    
    # Summary statistics
    if reports:
        st.markdown("### 📊 Statistiques")
        col1, col2, col3, col4 = st.columns(4)
        
        total_reports = len(reports)
        total_size = sum(r.get('file_size', 0) for r in reports)
        total_cars = sum(r.get('num_cars_detected', 0) for r in reports)
        
        with col1:
            st.metric("📄 Rapports", total_reports)
        with col2:
            st.metric("💾 Taille totale", f"{total_size / (1024*1024):.2f} MB")
        with col3:
            st.metric("🚗 Voitures détectées", total_cars)
        with col4:
            avg_cars = total_cars / total_reports if total_reports > 0 else 0
            st.metric("📊 Moyenne", f"{avg_cars:.1f} voitures/rapport")


