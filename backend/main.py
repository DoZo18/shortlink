import os 
import secrets
import psycopg
from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel,HttpUrl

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

class LinkIn(BaseModel):
    url: HttpUrl

@app.post("/api/links")
def create_link(link: LinkIn):
    code = secrets.token_urlsafe(6)
    with connect() as conn:
        conn.execute(
            "INSERT INTO links (code, url) VALUES (%s, %s)",
            (code, str(link.url))
        )
    return {"code": code, "url": str(link.url)}

@app.get("/r/{code}")
def go_to_link(code: str):
    with connect() as conn:
        result = conn.execute(
            "SELECT url FROM links WHERE code = %s",
            (code,)
        ).fetchone()
        if result is None:
            raise HTTPException(status_code=404, detail="Link not found")
        return RedirectResponse(result[0])