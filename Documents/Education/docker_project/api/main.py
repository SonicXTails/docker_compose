from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import random
import psycopg2
import os
from datetime import datetime

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "db"),
    "port": os.getenv("DB_PORT", "5432"),
    "dbname": os.getenv("DB_NAME", "appdb"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "postgres"),
}

app = FastAPI(title="MPT Docker API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    return psycopg2.connect(**DB_CONFIG)

def init_db():
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS calc_history (
                id SERIAL PRIMARY KEY,
                operation VARCHAR(20),
                num1 FLOAT,
                num2 FLOAT,
                result FLOAT,
                created_at TIMESTAMP DEFAULT NOW()
            );
            CREATE TABLE IF NOT EXISTS rps_history (
                id SERIAL PRIMARY KEY,
                player_choice VARCHAR(10),
                computer_choice VARCHAR(10),
                result VARCHAR(10),
                created_at TIMESTAMP DEFAULT NOW()
            );
        """)
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"DB init error: {e}")

@app.on_event("startup")
def startup():
    import time
    time.sleep(3)  # wait for postgres
    init_db()

# ── CALCULATOR ──────────────────────────────────────────

class CalcRequest(BaseModel):
    operation: str  # add | sub | mul | div
    num1: float
    num2: float

@app.post("/calc")
def calculate(req: CalcRequest):
    ops = {
        "add": (lambda a, b: a + b, "+"),
        "sub": (lambda a, b: a - b, "-"),
        "mul": (lambda a, b: a * b, "*"),
        "div": (lambda a, b: a / b if b != 0 else None, "/"),
    }
    if req.operation not in ops:
        raise HTTPException(400, "operation must be: add, sub, mul, div")
    fn, symbol = ops[req.operation]
    if req.operation == "div" and req.num2 == 0:
        raise HTTPException(400, "Division by zero")
    result = fn(req.num1, req.num2)
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO calc_history (operation, num1, num2, result) VALUES (%s,%s,%s,%s)",
            (req.operation, req.num1, req.num2, result)
        )
        conn.commit(); cur.close(); conn.close()
    except Exception as e:
        print(f"DB error: {e}")
    return {"expression": f"{req.num1} {symbol} {req.num2} = {result}", "result": result}

@app.get("/calc/history")
def calc_history():
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT operation, num1, num2, result, created_at FROM calc_history ORDER BY created_at DESC LIMIT 20")
        rows = cur.fetchall()
        cur.close(); conn.close()
        return [{"operation": r[0], "num1": r[1], "num2": r[2], "result": r[3], "time": str(r[4])} for r in rows]
    except Exception as e:
        raise HTTPException(500, str(e))

# ── ROCK PAPER SCISSORS ─────────────────────────────────

class RPSRequest(BaseModel):
    choice: str  # rock | paper | scissors

@app.post("/rps")
def play_rps(req: RPSRequest):
    options = ["rock", "paper", "scissors"]
    if req.choice not in options:
        raise HTTPException(400, "choice must be: rock, paper, or scissors")
    computer = random.choice(options)
    wins = {("rock","scissors"), ("paper","rock"), ("scissors","paper")}
    if req.choice == computer:
        result = "tie"
    elif (req.choice, computer) in wins:
        result = "win"
    else:
        result = "lose"
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO rps_history (player_choice, computer_choice, result) VALUES (%s,%s,%s)",
            (req.choice, computer, result)
        )
        conn.commit(); cur.close(); conn.close()
    except Exception as e:
        print(f"DB error: {e}")
    return {"player": req.choice, "computer": computer, "result": result}

@app.get("/rps/history")
def rps_history():
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT player_choice, computer_choice, result, created_at FROM rps_history ORDER BY created_at DESC LIMIT 20")
        rows = cur.fetchall()
        cur.close(); conn.close()
        return [{"player": r[0], "computer": r[1], "result": r[2], "time": str(r[3])} for r in rows]
    except Exception as e:
        raise HTTPException(500, str(e))

@app.get("/")
def root():
    return {"message": "MPT Docker API", "docs": "/docs", "endpoints": ["/calc", "/rps", "/calc/history", "/rps/history"]}
