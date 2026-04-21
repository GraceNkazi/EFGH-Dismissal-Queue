import streamlit as st
import pandas as pd
from datetime import datetime
import os
import qrcode
from io import BytesIO
from streamlit_autorefresh import st_autorefresh

# --- CONFIGURATION ---
DB_FILE = "student_db.csv"
QUEUE_FILE = "active_queue.csv"

# Auto-refresh every 5 seconds
st_autorefresh(interval=5000, key="datarefresh")

# Page Config
st.set_page_config(page_title="School Dismissal", page_icon="🏫", layout="wide")

# --- CUSTOM CSS FOR FANCY VIBES ---
st.markdown("""
    <style>
    .main {
        background-color: #f5f7f9;
    }
    .stTable {
        background-color: white;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .big-title {
        font-size: 50px !important;
        font-weight: 700 !important;
        color: #1E3A8A; /* Dark Blue */
        text-align: center;
        margin-bottom: 0px;
    }
    .sub-title {
        font-size: 20px !important;
        text-align: center;
        color: #64748b;
        margin-bottom: 30px;
    }
    .status-card {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 15px;
        border-left: 5px solid #1E3A8A;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    </style>
    """, unsafe_allow_html=True)

# --- DATABASE LOGIC ---
if not os.path.exists(QUEUE_FILE):
    pd.DataFrame(columns=['family_id', 'student_name', 'time']).to_csv(QUEUE_FILE, index=False)

# --- SIDEBAR: GATE CHECK-IN ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/3429/3429151.png", width=100)
    st.header("Gate Attendant")
    st.write("Enter the Family ID below to alert the classroom.")
    
    family_id_input = st.text_input("🚗 Family ID / Scan Tag")
    
    if st.button("✅ Check-In Student", use_container_width=True):
        if family_id_input:
            students_db = pd.read_csv(DB_FILE)
            matched_students = students_db[students_db['family_id'].astype(str) == family_id_input]
            
            if not matched_students.empty:
                queue_df = pd.read_csv(QUEUE_FILE)
                for _, row in matched_students.iterrows():
                    new_entry = {
                        'family_id': family_id_input,
                        'student_name': row['student_name'],
                        'time': datetime.now().strftime("%I:%M %p")
                    }
                    queue_df = pd.concat([queue_df, pd.DataFrame([new_entry])], ignore_index=True)
                
                queue_df.to_csv(QUEUE_FILE, index=False)
                st.toast(f"Success! {len(matched_students)} students added.")
            else:
                st.error("ID not found in database.")

# --- MAIN DASHBOARD ---
st.markdown('<p class="big-title">🏫 EFGH Dismissal Queue</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">Live Student Pickup List</p>', unsafe_allow_html=True)

queue_display = pd.read_csv(QUEUE_FILE)

# Metrics Row
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Students Waiting", len(queue_display))
with col2:
    st.metric("Last Check-In", queue_display['time'].iloc[-1] if not queue_display.empty else "--:--")
with col3:
    st.metric("Status", "Active" if len(queue_display) > 0 else "Ready")

st.divider()

# Queue Table
if not queue_display.empty:
    # Sort by newest first
    queue_display = queue_display.iloc[::-1] 
    
    # Using a dataframe display with styling
    st.dataframe(
        queue_display[['time', 'student_name', 'family_id']],
        use_container_width=True,
        hide_index=True,
        column_config={
            "time": "Arrival Time",
            "student_name": "Student Name",
            "family_id": "Car ID"
        }
    )
    
    if st.button("🧹 Clear All for Tomorrow", type="secondary"):
        pd.DataFrame(columns=['family_id', 'student_name', 'time']).to_csv(QUEUE_FILE, index=False)
        st.rerun()
else:
    st.info("✨ Everything is quiet! No students in the queue currently.")


    # --- SIDEBAR: APP ACCESS QR ---
with st.sidebar:
    st.divider()
    st.subheader("Connect Other Devices")
    st.write("Scan to open this queue on your phone:")
    
    # Replace '192.168.1.XX' with your Network URL from the terminal
    app_url = "http://192.168.1.50:8501" 
    
    qr = qrcode.make(app_url)
    buf = BytesIO()
    qr.save(buf)
    st.image(buf, caption="Scan to Join Queue")