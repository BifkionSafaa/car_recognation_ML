"""
Professional Analytics Dashboard
Run with: streamlit run app/app.py and navigate to Dashboard
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

def show_dashboard():
    """Display professional analytics dashboard"""
    
    # Get analytics from session state (already initialized in app.py)
    if "analytics" not in st.session_state:
        st.error("Analytics manager not initialized. Please refresh the page.")
        st.stop()
    
    analytics = st.session_state.analytics
    
    # Page title
    st.markdown("""
        <div style='text-align: center; margin-bottom: 30px;'>
            <h1 style='color: #1f77b4; font-size: 2.5em;'>📊 Analytics Dashboard</h1>
            <p style='color: #666; font-size: 1.1em;'>Real-time insights and statistics</p>
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # ===== KPI CARDS SECTION =====
    st.markdown("### Key Performance Indicators")
    
    kpi_data = analytics.get_kpi_metrics()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Detections",
            kpi_data.get('total_detections', 0),
            delta=None,
            help="Total number of image analyses"
        )
    
    with col2:
        st.metric(
            "Active Users",
            kpi_data.get('total_users', 0),
            help="Total registered and active users"
        )
    
    with col3:
        confidence = kpi_data.get('avg_confidence', 0)
        st.metric(
            "Avg Confidence",
            f"{confidence:.1%}",
            help="Average detection confidence score"
        )
    
    with col4:
        proc_time = kpi_data.get('avg_processing_time', 0)
        st.metric(
            "Avg Processing Time",
            f"{proc_time:.2f}s",
            help="Average image processing time"
        )
    
    st.markdown("---")
    
    # ===== DETECTION STATISTICS =====
    st.markdown("### Detection Analytics")
    
    col_det1, col_det2 = st.columns(2)
    
    with col_det1:
        st.markdown("#### Brands Distribution")
        brand_data = analytics.get_brand_distribution(limit=10)
        
        if brand_data:
            df_brands = pd.DataFrame(brand_data)
            fig_brands = px.bar(
                df_brands,
                x='brand_name',
                y='detection_count',
                color='avg_confidence',
                color_continuous_scale='Viridis',
                title='Top Detected Car Brands',
                labels={'brand_name': 'Brand', 'detection_count': 'Detections'},
                height=400
            )
            fig_brands.update_layout(showlegend=False, hovermode='x unified')
            st.plotly_chart(fig_brands, use_container_width=True)
        else:
            st.info("No brand data available yet")
    
    with col_det2:
        st.markdown("#### Models Distribution")
        model_data = analytics.get_model_distribution(limit=10)
        
        if model_data:
            df_models = pd.DataFrame(model_data)
            fig_models = px.bar(
                df_models,
                x='model_name',
                y='detection_count',
                color='avg_confidence',
                color_continuous_scale='Plasma',
                title='Top Detected Car Models',
                labels={'model_name': 'Model', 'detection_count': 'Detections'},
                height=400
            )
            fig_models.update_layout(showlegend=False, hovermode='x unified')
            st.plotly_chart(fig_models, use_container_width=True)
        else:
            st.info("No model data available yet")
    
    st.markdown("---")
    
    # ===== CONFIDENCE & ACTIVITY CHARTS =====
    col_conf1, col_conf2 = st.columns(2)
    
    with col_conf1:
        st.markdown("#### Confidence Score Distribution")
        conf_data = analytics.get_confidence_distribution()
        
        if conf_data:
            df_conf = pd.DataFrame(conf_data)
            fig_conf = px.pie(
                df_conf,
                labels='confidence_range',
                values='count',
                color_discrete_sequence=px.colors.sequential.Blues,
                title='Detection Confidence Ranges',
                height=400
            )
            st.plotly_chart(fig_conf, use_container_width=True)
        else:
            st.info("No confidence data available yet")
    
    with col_conf2:
        st.markdown("#### Activity by Hour")
        activity_data = analytics.get_user_activity_by_hour()
        
        if activity_data:
            df_activity = pd.DataFrame(activity_data)
            fig_activity = go.Figure()
            fig_activity.add_trace(go.Scatter(
                x=df_activity['hour'],
                y=df_activity['activity_count'],
                mode='lines+markers',
                fill='tozeroy',
                name='Activity',
                line=dict(color='#1f77b4', width=3),
                marker=dict(size=8)
            ))
            fig_activity.update_layout(
                title='Activity Distribution by Hour',
                xaxis_title='Hour of Day',
                yaxis_title='Number of Detections',
                height=400,
                hovermode='x unified'
            )
            st.plotly_chart(fig_activity, use_container_width=True)
        else:
            st.info("No activity data available yet")
    
    st.markdown("---")
    
    # ===== CHAT ANALYTICS =====
    st.markdown("### Chat Analytics")
    
    chat_stats = analytics.get_chat_stats()
    
    col_chat1, col_chat2, col_chat3, col_chat4 = st.columns(4)
    
    with col_chat1:
        st.metric(
            "Total Messages",
            chat_stats.get('total_messages', 0),
            help="Total chat messages processed"
        )
    
    with col_chat2:
        st.metric(
            "Sessions",
            chat_stats.get('total_sessions', 0),
            help="Number of chat sessions"
        )
    
    with col_chat3:
        st.metric(
            "Users Chatted",
            chat_stats.get('users_who_chatted', 0),
            help="Users who used chat feature"
        )
    
    with col_chat4:
        resp_time = chat_stats.get('avg_response_time', 0)
        st.metric(
            "Avg Response Time",
            f"{resp_time:.2f}s",
            help="Average chatbot response time"
        )
    
    st.markdown("---")
    
    col_intent1, col_intent2 = st.columns([1, 1])
    
    with col_intent1:
        st.markdown("#### Top Chat Intents")
        intents_data = analytics.get_top_intents(limit=7)
        
        if intents_data:
            df_intents = pd.DataFrame(intents_data)
            fig_intents = px.bar(
                df_intents,
                x='count',
                y='detected_intent',
                orientation='h',
                color='avg_confidence',
                color_continuous_scale='RdYlGn',
                title='Most Common Chat Intents',
                height=400
            )
            fig_intents.update_yaxes(categoryorder='total ascending')
            st.plotly_chart(fig_intents, use_container_width=True)
        else:
            st.info("No chat intent data available yet")
    
    with col_intent2:
        st.markdown("#### Daily Activity Trend")
        daily_stats = analytics.get_daily_stats(days=30)
        
        if daily_stats:
            df_daily = pd.DataFrame(daily_stats)
            fig_daily = go.Figure()
            fig_daily.add_trace(go.Scatter(
                x=df_daily['date'],
                y=df_daily['detections'],
                name='Detections',
                mode='lines+markers',
                line=dict(color='#1f77b4', width=2)
            ))
            fig_daily.add_trace(go.Scatter(
                x=df_daily['date'],
                y=df_daily['chats'],
                name='Chat Messages',
                mode='lines+markers',
                line=dict(color='#ff7f0e', width=2),
                yaxis='y2'
            ))
            fig_daily.update_layout(
                title='Activity Trend (Last 30 Days)',
                xaxis_title='Date',
                yaxis_title='Detections',
                yaxis2=dict(title='Chat Messages', overlaying='y', side='right'),
                hovermode='x unified',
                height=400
            )
            st.plotly_chart(fig_daily, use_container_width=True)
        else:
            st.info("No daily activity data available yet")
    
    st.markdown("---")
    
    # ===== TOP USERS =====
    st.markdown("### Top Users Activity")
    users_data = analytics.get_top_users(limit=10)
    
    if users_data:
        df_users = pd.DataFrame(users_data)
        df_users['Total Activity'] = df_users['detections'] + df_users['messages']
        df_users = df_users.sort_values('Total Activity', ascending=False)
        
        # Format dataframe for display
        display_cols = ['username', 'email', 'detections', 'messages', 'last_activity']
        df_display = df_users[display_cols].copy()
        df_display.columns = ['Username', 'Email', 'Detections', 'Messages', 'Last Activity']
        
        st.dataframe(df_display, use_container_width=True, hide_index=True)
    else:
        st.info("No user data available yet")
    
    st.markdown("---")
    
    # ===== RECENT ACTIVITY =====
    col_recent1, col_recent2 = st.columns(2)
    
    with col_recent1:
        st.markdown("#### Recent Detections")
        recent_detections = analytics.get_recent_detections(limit=5)
        
        if recent_detections:
            df_recent_det = pd.DataFrame(recent_detections)
            df_recent_det['confidence'] = df_recent_det['confidence'].apply(lambda x: f"{x:.1%}" if x else "N/A")
            df_recent_det['processing_time'] = df_recent_det['processing_time'].apply(lambda x: f"{x:.2f}s" if x else "N/A")
            
            display_cols = ['username', 'brand', 'model', 'confidence', 'created_at']
            df_display = df_recent_det[display_cols].copy()
            df_display.columns = ['User', 'Brand', 'Model', 'Confidence', 'Time']
            
            st.dataframe(df_display, use_container_width=True, hide_index=True)
        else:
            st.info("No recent detections")
    
    with col_recent2:
        st.markdown("#### Recent Chats")
        recent_chats = analytics.get_recent_chats(limit=5)
        
        if recent_chats:
            df_recent_chat = pd.DataFrame(recent_chats)
            
            display_cols = ['username', 'user_message', 'detected_intent', 'created_at']
            df_display = df_recent_chat[display_cols].copy()
            df_display.columns = ['User', 'Message', 'Intent', 'Time']
            df_display['Message'] = df_display['Message'].str[:30] + '...'
            
            st.dataframe(df_display, use_container_width=True, hide_index=True)
        else:
            st.info("No recent chats")
    
    st.markdown("---")
    
    # Footer
    st.markdown("""
        <div style='text-align: center; margin-top: 30px; color: #999; font-size: 0.9em;'>
            Dashboard updated at {0}
        </div>
    """.format(datetime.now().strftime("%Y-%m-%d %H:%M:%S")), unsafe_allow_html=True)