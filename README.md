Real-Time Stock Market Data & Sentiment Dashboard

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-Framework-FF4B4B.svg)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57.svg)

Project Overview
This project is a full-stack data engineering pipeline and interactive web application designed to monitor real-time stock prices alongside financial news sentiment. Built as a Project-Based Learning (PBL) assignment, it demonstrates a complete ETL (Extract, Transform, Load) workflow, secure user authentication, and readiness for enterprise BI tools like Tableau.

Key Features
Automated Data Ingestion: Background scheduler fetches live pricing (`yfinance`) and recent news headlines (`NewsAPI`) at customizable intervals.
NLP Sentiment Analysis: Utilizes VADER to assign sentiment scores (bullish/bearish) to financial news in real-time.
Secure Authentication: Built-in user registration and login system with password hashing (`bcrypt`).
Interactive Dashboard: Live updating line charts (price trends) and bar charts (average sentiment) built directly into the UI.
Tableau Ready: One-click CSV data export optimized for immediate ingestion into Tableau Public for advanced visualization.
Profile Management: Users can upload and save custom profile pictures.

System Architecture
The application follows a strict three-layer architecture:
1. Data Ingestion & Processing Layer (`engine.py`): Handles API requests and applies Natural Language Processing to text data.
2. Storage Layer (`database.py`): A localized SQLite database managing both the dynamic stock data schema and the secure user credentials table.
3. Presentation Layer (`app.py`): A reactive Streamlit frontend that acts as both the control panel for the background scheduler and the primary data dashboard.

Technology Stack
Frontend: Streamlit
Backend: Python
Database: SQLite
APIs: yfinance, NewsAPI
NLP: VADER (vaderSentiment)
Security: bcrypt
Task Scheduling: APScheduler
Data Manipulation: Pandas

Local Setup & Installation

1. Clone the repository:
'''bash
git clone [https://github.com/YOUR_USERNAME/stock-market-pbl.git](https://github.com/anushka_gokhale/stock-market-pbl.git)
cd stock-market-pbl