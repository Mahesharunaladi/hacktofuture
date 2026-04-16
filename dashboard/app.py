import streamlit as st
import pandas as pd
import numpy as np
import time

st.set_page_config(page_title="Aegis-DID Dashboard", layout="wide")

st.title("🛡️ Aegis-DID: Zero Trust Dashboard")
st.markdown("Live Trust Score monitoring for hybrid human-AI environments.")

# Mock data initialization
if 'trust_scores' not in st.session_state:
    st.session_state.trust_scores = []
if 'human_speeds' not in st.session_state:
    st.session_state.human_speeds = []
if 'alerts' not in st.session_state:
    st.session_state.alerts = []

# Mock functions to simulate backend data stream
def get_latest_data():
    # In a real app, this would poll the analytics service or a DB like Neo4j/VictoriaMetrics
    score = np.random.normal(0.85, 0.05) if np.random.rand() > 0.1 else np.random.uniform(0.2, 0.4)
    human_speed = np.random.normal(300, 20) # CPM
    
    # Randomly inject an anomaly
    agent_action = "normal"
    if score < 0.4:
        agent_action = "intent drift detected"
    
    return min(max(score, 0), 1), human_speed, agent_action

st.sidebar.header("Controls")
auto_refresh = st.sidebar.checkbox("Auto-refresh", value=True)

col1, col2 = st.columns(2)

with col1:
    st.subheader("Live Trust Score")
    chart_placeholder = st.empty()

with col2:
    st.subheader("Human Behavior (Typing Speed)")
    speed_placeholder = st.empty()


st.subheader("Agent Actions & Alerts")
alert_placeholder = st.empty()

# Mock stream loop
if auto_refresh:
    # Update data
    score, speed, agent_action = get_latest_data()
    
    st.session_state.trust_scores.append(score)
    st.session_state.human_speeds.append(speed)
    
    if len(st.session_state.trust_scores) > 50:
        st.session_state.trust_scores.pop(0)
        st.session_state.human_speeds.pop(0)
        
    if score < 0.4:
        st.session_state.alerts.append(f"🔴 ANOMALY DETECTED -> Session Isolated (Trust Score: {score:.2f}, Reason: {agent_action})")
        if len(st.session_state.alerts) > 5:
            st.session_state.alerts.pop(0)
            
    # Draw charts
    chart_placeholder.line_chart(st.session_state.trust_scores)
    speed_placeholder.line_chart(st.session_state.human_speeds)
    
    # Draw alerts
    if st.session_state.alerts:
        for alert in reversed(st.session_state.alerts):
            st.error(alert)
    else:
        st.success("🟢 System behavior normal.")
        
    # Auto refresh delay
    time.sleep(1)
    st.rerun()
