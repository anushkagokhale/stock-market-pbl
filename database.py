import sqlite3
import pandas as pd
from datetime import datetime
import bcrypt

DB_FILE = "stock_data.db"

def get_db_connection():
    """Returns a new SQLite connection"""
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    return conn

def create_schema():
    """Creates both the stock data and users tables"""
    conn = get_db_connection()
    
    # Stock Data Table
    conn.execute("""
    CREATE TABLE IF NOT EXISTS stock_data (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT NOT NULL,
        ticker TEXT NOT NULL,
        price REAL NOT NULL,
        headline TEXT NOT NULL,
        sentiment_score REAL NOT NULL
    );
    """)
    
    # NEW: Users Table
    conn.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT NOT NULL,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL
    );
    """)
    
    conn.commit()
    conn.close()

# --- USER AUTHENTICATION FUNCTIONS ---

def register_user(name, phone, username, password):
    """Hashes the password and saves a new user to the DB"""
    # Hash the password securely
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    
    conn = get_db_connection()
    try:
        conn.execute("INSERT INTO users (name, phone, username, password_hash) VALUES (?, ?, ?, ?)",
                     (name, phone, username, hashed.decode('utf-8')))
        conn.commit()
        return True # Success
    except sqlite3.IntegrityError:
        return False # Username already exists!
    finally:
        conn.close()

def verify_login(username, password):
    """Checks if the username exists and the password matches the hash"""
    conn = get_db_connection()
    cursor = conn.execute("SELECT password_hash FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        stored_hash = row[0].encode('utf-8')
        # Check if the provided password matches the stored hash
        if bcrypt.checkpw(password.encode('utf-8'), stored_hash):
            return True
    return False

# --- STOCK DATA FUNCTIONS (Unchanged) ---

def insert_records(records: list[dict]):
    if not records:
        return
    conn = get_db_connection()
    sql = """
    INSERT INTO stock_data 
    (timestamp, ticker, price, headline, sentiment_score)
    VALUES (?, ?, ?, ?, ?)
    """
    data = [(r["timestamp"], r["ticker"], r["price"], r["headline"], r["sentiment_score"]) for r in records]
    conn.executemany(sql, data)
    conn.commit()
    conn.close()

def get_latest_data(limit: int = 100, ticker: str = None) -> pd.DataFrame:
    conn = get_db_connection()
    if ticker:
        query = "SELECT timestamp, ticker, price, headline, sentiment_score FROM stock_data WHERE ticker = ? ORDER BY timestamp DESC LIMIT ?"
        df = pd.read_sql_query(query, conn, params=(ticker, limit))
    else:
        query = "SELECT timestamp, ticker, price, headline, sentiment_score FROM stock_data ORDER BY timestamp DESC LIMIT ?"
        df = pd.read_sql_query(query, conn, params=(limit,))
    conn.close()
    return df

# Initialize database
create_schema()