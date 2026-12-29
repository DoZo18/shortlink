import os 
import psycopg
from fastapi import FastAPI
app = FastAPI()

def connect():
    conn = psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5433"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD"),
        dbname=os.getenv("POSTGRES_DB")
    )
    return conn

def create_tables():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS links (
                id SERIAL PRIMARY KEY,
                code TEXT UNIQUE NOT NULL,
                url TEXT NOT NULL,
                created_at TIMESTAMPTZ DEFAULT now()
            )
        """)


create_tables()

@app.get("/api/health")
def health_check():
    return {"status": "ok"}
