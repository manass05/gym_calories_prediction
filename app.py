import streamlit as st
import requests
import pandas as pd
import json
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

# Set Page Config
st.set_page_config(
    page_title="Gym Calories Insights",
    page_icon="💪",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Premium CSS
st.markdown("""
    <style>
        .main {
            background-color: #0E1117;
            font-family: 'Inter', sans-serif;
        }
        h1, h2, h3 {
            color: #E2E8F0;
        }
        .stButton>button {
            background: linear-gradient(135deg, #FF416C 0%, #FF4B2B 100%);
            color: white;
            border-radius: 8px;
            border: none;
            padding: 10px 24px;
            font-weight: 600;
            transition: all 0.3s ease;
            width: 100%;
        }
        .stButton>button:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(255, 65, 108, 0.4);
        }
        div[data-testid="stMetricValue"] {
            font-size: 2.5rem;
            color: #FF4B2B;
            font-weight: 700;
        }
        .css-1d391kg {
            padding: 2rem 1rem;
        }
        .header-title {
            text-align: center;
            background: -webkit-linear-gradient(#FF416C, #FF4B2B);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-size: 3rem;
            font-weight: 800;
            margin-bottom: 0px;
            padding-bottom: 0px;
        }
        .header-sub {
            text-align: center;
            color: #A0AEC0;
            font-size: 1.2rem;
            margin-top: 0px;
            margin-bottom: 2rem;
        }
        div.stTabs [data-baseweb="tab-list"] {
            gap: 24px;
        }
        div.stTabs [data-baseweb="tab"] {
            height: 50px;
            white-space: pre-wrap;
            background-color: transparent;
            border-radius: 4px 4px 0px 0px;
            padding-top: 10px;
            padding-bottom: 10px;
            font-weight: 600;
            font-size: 1.1rem;
            color: #A0AEC0;
        }
        div.stTabs [aria-selected="true"] {
            color: #FF4B2B;
            border-bottom: 2px solid #FF4B2B;
        }
    </style>
""", unsafe_allow_html=True)

# Application Header
st.markdown("<h1 class='header-title'>Gym Performance & Calories Predictor</h1>", unsafe_allow_html=True)
st.markdown("<p class='header-sub'>Advanced Analytics Powered by Machine Learning</p>", unsafe_allow_html=True)

# Initialize Session State for History
if 'history' not in st.session_state:
    st.session_state.history = []

# Tabs
tab1, tab2 = st.tabs(["🚀 Predict Calories", "📊 Prediction History Analysis"])

with tab1:
    st.markdown("### Athlete Profile & Workout Details")
    
    with st.form("prediction_form"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("**Personal Attributes**")
            age = st.number_input("Age", min_value=15, max_value=100, value=25)
            gender = st.selectbox("Gender", ["Male", "Female"])
            weight = st.number_input("Weight (kg)", min_value=30.0, max_value=200.0, value=70.0)
            height = st.number_input("Height (m)", min_value=1.0, max_value=2.5, value=1.75)
            fat_pct = st.number_input("Body Fat Percentage (%)", min_value=3.0, max_value=50.0, value=15.0)
            
        with col2:
            st.markdown("**Heart Rate Metrics**")
            resting_bpm = st.number_input("Resting BPM", min_value=40, max_value=120, value=65)
            avg_bpm = st.number_input("Average BPM", min_value=60, max_value=200, value=120)
            max_bpm = st.number_input("Maximum BPM", min_value=80, max_value=220, value=160)
            
        with col3:
            st.markdown("**Workout Parameters**")
            workout_type = st.selectbox("Workout Type", ["Cardio", "Strength", "Yoga", "HIIT"])
            session_duration = st.number_input("Session Duration (hours)", min_value=0.1, max_value=5.0, value=1.0, step=0.1)
            water_intake = st.number_input("Water Intake (liters)", min_value=0.1, max_value=5.0, value=1.5, step=0.1)
            freq = st.number_input("Workout Frequency (days/week)", min_value=1, max_value=7, value=3)
            exp_level = st.selectbox("Experience Level", [1, 2, 3], format_func=lambda x: {1: "1 - Beginner", 2: "2 - Intermediate", 3: "3 - Expert"}[x])
            
        submit_btn = st.form_submit_button("🔥 Predict Calories Burned")
        
    if submit_btn:
        bmi = weight / (height ** 2)
        
        payload = {
            "Age": age,
            "Gender": gender,
            "Weight": weight,
            "Height": height,
            "Max_BPM": max_bpm,
            "Avg_BPM": avg_bpm,
            "Resting_BPM": resting_bpm,
            "Session_Duration": session_duration,
            "Workout_Type": workout_type,
            "Fat_Percentage": fat_pct,
            "Water_Intake": water_intake,
            "Workout_Frequency": freq,
            "Experience_Level": exp_level,
            "BMI": bmi
        }
        
        try:
            with st.spinner("Analyzing biometric data..."):
                res = requests.post("http://localhost:8002/predict", json=payload)
            
            if res.status_code == 200:
                prediction = res.json().get("predicted_calories_burned", 0)
                st.success("Prediction generated successfully!")
                
                # Save to history
                record = payload.copy()
                record["Predicted_Calories"] = prediction
                record["Timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                st.session_state.history.append(record)
                
                # Display Results
                st.markdown("### 🏆 Result")
                res_col1, res_col2, res_col3 = st.columns(3)
                with res_col1:
                    st.metric("Estimated Calories Burned", f"{prediction:.1f} kcal", delta="🔥")
                with res_col2:
                    st.metric("Computed BMI", f"{bmi:.1f}", delta="normal" if 18.5 <= bmi <= 24.9 else "check status", delta_color="off")
                with res_col3:
                    st.metric("Workout Intensity", f"{avg_bpm} BPM avg")
                    
            else:
                st.error(f"Error from backend: {res.text}")
        except Exception as e:
            st.error(f"Could not connect to backend API: {e}")

with tab2:
    st.markdown("### 📈 Comprehensive Prediction History")
    
    if len(st.session_state.history) > 0:
        history_df = pd.DataFrame(st.session_state.history)
        
        col_metrics1, col_metrics2, col_metrics3 = st.columns(3)
        with col_metrics1:
            st.metric("Total Sessions Simulated", len(history_df))
        with col_metrics2:
            st.metric("Average Calories Burned", f"{history_df['Predicted_Calories'].mean():.1f} kcal")
        with col_metrics3:
            st.metric("Highest Calorie Burn", f"{history_df['Predicted_Calories'].max():.1f} kcal")
        
        st.markdown("#### Trends & Distribution")
        chart_col1, chart_col2 = st.columns(2)
        
        with chart_col1:
            st.markdown("**Calories vs Session Duration**")
            fig, ax = plt.subplots(figsize=(6, 4))
            sns.scatterplot(data=history_df, x='Session_Duration', y='Predicted_Calories', hue='Workout_Type', palette='YlOrRd', ax=ax, s=100)
            ax.set_facecolor('#0E1117')
            fig.patch.set_facecolor('#0E1117')
            ax.tick_params(colors='white')
            ax.xaxis.label.set_color('white')
            ax.yaxis.label.set_color('white')
            st.pyplot(fig)
            
        with chart_col2:
            st.markdown("**Calorie Burn Distribution**")
            fig2, ax2 = plt.subplots(figsize=(6, 4))
            sns.histplot(data=history_df, x='Predicted_Calories', bins=10, kde=True, color='#FF4B2B', ax=ax2)
            ax2.set_facecolor('#0E1117')
            fig2.patch.set_facecolor('#0E1117')
            ax2.tick_params(colors='white')
            ax2.xaxis.label.set_color('white')
            ax2.yaxis.label.set_color('white')
            st.pyplot(fig2)
            
        st.markdown("#### Detailed Log")
        st.dataframe(history_df[['Timestamp', 'Workout_Type', 'Session_Duration', 'Avg_BPM', 'BMI', 'Predicted_Calories']].style.format({'Predicted_Calories': '{:.1f}', 'BMI': '{:.1f}'}), use_container_width=True)
        
        if st.button("Clear History"):
            st.session_state.history = []
            st.rerun()
    else:
        st.info("No prediction history available yet. Go to the 'Predict Calories' tab to run some simulations!")
