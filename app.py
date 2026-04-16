import streamlit as st
import pickle
import pandas as pd
import os

teams = [
    'Sunrisers Hyderabad',
    'Mumbai Indians',
    'Royal Challengers Bangalore',
    'Kolkata Knight Riders',
    'Kings XI Punjab',
    'Chennai Super Kings',
    'Rajasthan Royals',
    'Delhi Capitals'
]

cities = [
    'Hyderabad', 'Bangalore', 'Mumbai', 'Indore', 'Kolkata', 'Delhi',
    'Chandigarh', 'Jaipur', 'Chennai', 'Cape Town', 'Port Elizabeth',
    'Durban', 'Centurion', 'East London', 'Johannesburg', 'Kimberley',
    'Bloemfontein', 'Ahmedabad', 'Cuttack', 'Nagpur', 'Dharamsala',
    'Visakhapatnam', 'Pune', 'Raipur', 'Ranchi', 'Abu Dhabi',
    'Sharjah', 'Mohali', 'Bengaluru'
]

# Load model
model_path = os.path.join(os.path.dirname(__file__), 'pipe.pkl')
pipe = pickle.load(open(model_path, 'rb'))

# Page config
st.set_page_config(
    page_title="IPL Win Predictor",
    page_icon="🏏",
    layout="centered"
)

st.title('🏏 IPL Win Predictor')
st.markdown("Predict the **win probability** of the chasing team in real-time.")
st.divider()

col1, col2 = st.columns(2)

with col1:
    batting_team = st.selectbox('🏏 Batting Team', sorted(teams))
with col2:
    bowling_team = st.selectbox('⚾ Bowling Team', sorted(teams))

if batting_team == bowling_team:
    st.warning("⚠️ Batting and bowling teams cannot be the same!")
    st.stop()

selected_city = st.selectbox('🏟️ Host City', sorted(cities))

target = st.number_input('🎯 Target Score', min_value=1, step=1)

st.markdown("#### Match Progress")
col3, col4, col5 = st.columns(3)

with col3:
    score = st.number_input('📊 Current Score', min_value=0, step=1)
with col4:
    overs = st.number_input('🕐 Overs Completed', min_value=0.1, max_value=19.5, step=0.1, format="%.1f")
with col5:
    wickets = st.number_input('❌ Wickets Fallen', min_value=0, max_value=9, step=1)

if st.button('🔮 Predict Win Probability', use_container_width=True):
    # Input validation
    if score >= target:
        st.error("Score cannot be equal to or greater than the target.")
    elif overs <= 0:
        st.error("Overs completed must be greater than 0.")
    else:
        runs_left = target - score
        balls_left = 120 - (overs * 6)
        wickets_left = 10 - wickets
        crr = score / overs
        rrr = (runs_left * 6) / balls_left if balls_left > 0 else 99.0

        input_df = pd.DataFrame({
            'batting_team': [batting_team],
            'bowling_team': [bowling_team],
            'city': [selected_city],
            'runs_left': [runs_left],
            'balls_left': [balls_left],
            'wickets': [wickets_left],
            'total_runs_x': [target],
            'crr': [crr],
            'rrr': [rrr]
        })

        result = pipe.predict_proba(input_df)
        loss = result[0][0]
        win = result[0][1]

        st.divider()
        st.markdown("### 🏆 Win Probability")
        col_a, col_b = st.columns(2)
        with col_a:
            st.metric(label=f"✅ {batting_team}", value=f"{round(win * 100)}%")
        with col_b:
            st.metric(label=f"🔴 {bowling_team}", value=f"{round(loss * 100)}%")

        st.progress(win, text="Batting team win probability")
