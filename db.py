import os
import json
import sqlite3
import bcrypt
import jwt
import datetime
import certifi
from pymongo import MongoClient

# Use the environment variables
MONGO_URI = os.getenv("MONGO_URI")
JWT_SECRET = os.getenv("JWT_SECRET", "super-secret-prism-key-12345")
LOCAL_DB_PATH = os.path.join(os.path.dirname(__file__), "prism_local.db")

# Initialize MongoDB client (with local SQLite fallback if not set or unreachable)
client = None
db = None
users_collection = None
chats_collection = None

if MONGO_URI:
    try:
        client = MongoClient(MONGO_URI, tlsCAFile=certifi.where(), tlsAllowInvalidCertificates=True)
        db = client.get_database('Prism') # Explicitly use uppercase Prism to match Atlas
        users_collection = db.get_collection('users')
        chats_collection = db.get_collection('chats')
    except Exception as e:
        client = None
        db = None
        users_collection = None
        chats_collection = None
        print(f"WARNING: Failed to initialize MongoDB ({e}). Falling back to local SQLite ({LOCAL_DB_PATH}).", flush=True)
else:
    print(f"WARNING: MONGO_URI is not set. Falling back to local SQLite ({LOCAL_DB_PATH}).", flush=True)


def _get_sqlite_conn():
    """Return a SQLite connection with auth and chat tables initialized."""
    conn = sqlite3.connect(LOCAL_DB_PATH)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS users (email TEXT PRIMARY KEY, password TEXT NOT NULL, created_at TEXT NOT NULL)"
    )
    conn.execute(
        "CREATE TABLE IF NOT EXISTS chats (email TEXT PRIMARY KEY, threads TEXT NOT NULL, updated_at TEXT NOT NULL)"
    )
    conn.commit()
    return conn

def generate_token(email):
    """Generate a JWT token for the user valid for 7 days"""
    payload = {
        'exp': datetime.datetime.utcnow() + datetime.timedelta(days=7),
        'iat': datetime.datetime.utcnow(),
        'sub': email
    }
    return jwt.encode(payload, JWT_SECRET, algorithm='HS256')

def verify_token(token):
    """Verify a JWT token and return the user email if valid"""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=['HS256'])
        return payload['sub']
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

def register_user(email, password):
    hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    now = datetime.datetime.utcnow()

    if users_collection is not None:
        if users_collection.find_one({'email': email}):
            return False, "User already exists."
        users_collection.insert_one({
            'email': email,
            'password': hashed_password,
            'created_at': now
        })
        return True, generate_token(email)

    with _get_sqlite_conn() as conn:
        if conn.execute("SELECT 1 FROM users WHERE email = ?", (email,)).fetchone():
            return False, "User already exists."
        conn.execute(
            "INSERT INTO users (email, password, created_at) VALUES (?, ?, ?)",
            (email, hashed_password, now.isoformat())
        )
        conn.commit()
    return True, generate_token(email)

def authenticate_user(email, password):
    stored_password = None
    if users_collection is not None:
        user = users_collection.find_one({'email': email})
        if user:
            stored_password = user['password']
    else:
        with _get_sqlite_conn() as conn:
            row = conn.execute("SELECT password FROM users WHERE email = ?", (email,)).fetchone()
            if row:
                stored_password = row[0]

    if not stored_password:
        return False, "Invalid email or password."

    if bcrypt.checkpw(password.encode('utf-8'), stored_password.encode('utf-8')):
        return True, generate_token(email)

    return False, "Invalid email or password."

def save_user_chats(email, threads):
    now = datetime.datetime.utcnow()
    if chats_collection is not None:
        chats_collection.update_one(
            {'email': email},
            {'$set': {'threads': threads, 'updated_at': now}},
            upsert=True
        )
        return True

    with _get_sqlite_conn() as conn:
        conn.execute(
            """
            INSERT INTO chats (email, threads, updated_at) VALUES (?, ?, ?)
            ON CONFLICT(email) DO UPDATE SET threads = excluded.threads, updated_at = excluded.updated_at
            """,
            (email, json.dumps(threads), now.isoformat())
        )
        conn.commit()
    return True

def get_user_chats(email):
    if chats_collection is not None:
        data = chats_collection.find_one({'email': email})
        if data and 'threads' in data:
            return data['threads']
        return []

    with _get_sqlite_conn() as conn:
        row = conn.execute("SELECT threads FROM chats WHERE email = ?", (email,)).fetchone()
        if row:
            return json.loads(row[0])
    return []
