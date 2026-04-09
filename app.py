import streamlit as st
import time
from database import get_latest_data, insert_records, register_user, verify_login
from engine import fetch_processed_data
from apscheduler.schedulers.background import BackgroundScheduler

st.set_page_config(page_title="Real-Time Stock Market Dashboard", layout="wide")

# --- SESSION STATE INITIALIZATION ---
# This keeps track of whether the user is logged in
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = ""

# ==========================================
# PAGE 1: LOGIN & REGISTRATION
# ==========================================
if not st.session_state.logged_in:
    st.title("🔒 Stock Market Terminal Login")
    
    # Create tabs for Login and Sign Up
    tab_login, tab_signup = st.tabs(["Login", "Create Account"])
    
    with tab_login:
        st.subheader("Welcome Back")
        login_user = st.text_input("Username", key="log_user")
        login_pass = st.text_input("Password", type="password", key="log_pass")
        
        if st.button("Login", type="primary"):
            if verify_login(login_user, login_pass):
                st.session_state.logged_in = True
                st.session_state.username = login_user
                st.success("Login successful! Redirecting...")
                time.sleep(1)
                st.rerun() # Refresh the page to show the dashboard
            else:
                st.error("Invalid username or password.")
                
    with tab_signup:
        st.subheader("Register New Account")
        with st.form("signup_form"):
            new_name = st.text_input("Full Name")
            new_phone = st.text_input("Phone Number")
            new_user = st.text_input("Choose a Username")
            new_pass = st.text_input("Choose a Password", type="password")
            submitted = st.form_submit_button("Sign Up")
            
            if submitted:
                if new_name and new_phone and new_user and new_pass:
                    # Attempt to save user to DB
                    success = register_user(new_name, new_phone, new_user, new_pass)
                    if success:
                        st.success("Account created successfully! You can now log in.")
                    else:
                        st.error("Username already exists. Please choose another.")
                else:
                    st.warning("Please fill out all fields.")

# ==========================================
# PAGE 2: MAIN DASHBOARD (Protected)
# ==========================================
else:
    # --- DASHBOARD UI ---
    col_title, col_logout = st.columns([8, 1])
    with col_title:
        st.title("Real-Time Stock Market Data Visualization")
        st.caption(f"Welcome, {st.session_state.username}! | PBL Project")
    with col_logout:
        # Give users a way to log out
        if st.button("Log Out"):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.rerun()

    st.sidebar.header("Configuration")
    tickers_input = st.sidebar.text_input("Stock Tickers", "AAPL,GOOGL,TSLA,MSFT")
    tickers = [t.strip().upper() for t in tickers_input.split(",") if t.strip()]

    update_interval = st.sidebar.slider("Auto Update Interval (seconds)", 30, 300, 60)

    if "scheduler" not in st.session_state:
        st.session_state.scheduler = None

    def fetch_and_save():
        current_time = time.strftime("%Y-%m-%d %H:%M:%S")
        for ticker in tickers:
            try:
                records = fetch_processed_data(ticker)
                if records:
                    for r in records:
                        r["timestamp"] = current_time
                    insert_records(records)
            except Exception:
                pass 

    def start_scheduler():
        if st.session_state.scheduler is None:
            scheduler = BackgroundScheduler()
            scheduler.add_job(fetch_and_save, 'interval', seconds=update_interval, id='stock_job')
            scheduler.start()
            st.session_state.scheduler = scheduler
            st.success(f"Live Connection Active (Updates every {update_interval} seconds)")
        else:
            st.warning("Already running")

    # Auto Start Scheduler
    if st.session_state.scheduler is None:
        start_scheduler()

    # Control Buttons
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Restart Live Connection", use_container_width=True):
            start_scheduler()
    with col2:
        if st.button("Stop Live Connection", use_container_width=True):
            if st.session_state.scheduler:
                st.session_state.scheduler.shutdown()
                st.session_state.scheduler = None
                st.info("Live Connection Stopped")

    # Export Section
    st.header("Export for Tableau")
    if st.button("Download CSV for Tableau Public"):
        df = get_latest_data(limit=10000)
        if not df.empty:
            csv = df.to_csv(index=False)
            st.download_button("Download stock_data.csv", csv, "stock_data.csv", "text/csv")
            st.success("CSV Downloaded Successfully")
        else:
            st.warning("No data available yet. Please wait.")

    # Live Data Dashboard
    st.header("Live Market Data & Trends")
    if st.button("Refresh Dashboard"):
        st.rerun()

    df = get_latest_data(limit=500)

    if not df.empty:
        colA, colB = st.columns(2)
        
        with colA:
            st.subheader("Price Trend")
            chart_data = df.pivot_table(index='timestamp', columns='ticker', values='price', aggfunc='mean')
            st.line_chart(chart_data)
            
        with colB:
            st.subheader("Average Sentiment")
            sentiment_data = df.groupby('ticker')['sentiment_score'].mean()
            st.bar_chart(sentiment_data)
            
        st.subheader("Raw Data Table")
        st.dataframe(
            df.style.format({"price": "${:.2f}", "sentiment_score": "{:.3f}"}),
            use_container_width=True,
            hide_index=True
        )
        st.success(f"Total Records Displayed: {len(df)}")
    else:
        st.info("Waiting for data to be collected... Click 'Refresh Dashboard' after 30 seconds.")