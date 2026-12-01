from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from app.db import connect, init_db, log_event
from pathlib import Path

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(title="AAB - Autonomous AI Business", version="0.1.0", lifespan=lifespan)

class TaskIn(BaseModel):
    title: str = Field(min_length=2, max_length=120)
    description: str = Field(default="", max_length=2000)

class ApprovalIn(BaseModel):
    action: str = Field(min_length=2, max_length=120)
    details: str = Field(default="", max_length=2000)

@app.get("/api/health")
def health():
    return {"status": "ok", "app": "AAB", "version": "0.1.0"}

@app.get("/api/overview")
def overview():
    with connect() as conn:
        tasks = conn.execute("SELECT status, COUNT(*) AS n FROM tasks GROUP BY status").fetchall()
        pending = conn.execute("SELECT COUNT(*) FROM approvals WHERE status='pending'").fetchone()[0]
    return {"tasks": {row["status"]: row["n"] for row in tasks}, "pending_approvals": pending}

@app.get("/api/tasks")
def list_tasks():
    with connect() as conn:
        rows = conn.execute("SELECT * FROM tasks ORDER BY id DESC LIMIT 100").fetchall()
    return [dict(row) for row in rows]

@app.post("/api/tasks", status_code=201)
def create_task(item: TaskIn):
    with connect() as conn:
        cur = conn.execute("INSERT INTO tasks(title, description) VALUES (?, ?)", (item.title, item.description))
        task_id = cur.lastrowid
    log_event("task.created", f"task_id={task_id}; title={item.title}")
    return {"id": task_id, "status": "queued"}

@app.get("/api/approvals")
def list_approvals():
    with connect() as conn:
        rows = conn.execute("SELECT * FROM approvals ORDER BY id DESC LIMIT 100").fetchall()
    return [dict(row) for row in rows]

@app.post("/api/approvals", status_code=201)
def create_approval(item: ApprovalIn):
    with connect() as conn:
        cur = conn.execute("INSERT INTO approvals(action, details) VALUES (?, ?)", (item.action, item.details))
        approval_id = cur.lastrowid
    log_event("approval.requested", f"approval_id={approval_id}; action={item.action}")
    return {"id": approval_id, "status": "pending"}

@app.post("/api/approvals/{approval_id}/decision")
def decide_approval(approval_id: int, decision: str):
    if decision not in {"approved", "rejected"}:
        raise HTTPException(status_code=400, detail="decision must be approved or rejected")
    with connect() as conn:
        cur = conn.execute("UPDATE approvals SET status=?, decided_at=CURRENT_TIMESTAMP WHERE id=? AND status='pending'", (decision, approval_id))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="pending approval not found")
    log_event("approval.decided", f"approval_id={approval_id}; decision={decision}")
    return {"id": approval_id, "status": decision}

@app.get("/", response_class=HTMLResponse)
def dashboard():
    return Path("dashboard/index.html").read_text(encoding="utf-8")
