

from flask import Flask, jsonify, request
from datetime import datetime, timezone

from database import initialize_database, get_connection
from agents import get_all_agents

app = Flask(__name__)

# Initialize database
initialize_database()

# Available task statuses
ALLOWED_STATUSES = [
    "pending",
    "in_progress",
    "completed",
    "failed"
]


# =====================================
# HOME
# =====================================

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "project": "AAB Foundation",
        "name": "Autonomous AI Business",
        "version": "0.1.0",
        "status": "online"
    })


# =====================================
# HEALTH CHECK
# =====================================

@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "service": "orchestrator",
        "timestamp": datetime.now(timezone.utc).isoformat()
    })


# =====================================
# AGENT MANAGER
# =====================================

@app.route("/agents", methods=["GET"])
def list_agents():
    agents = get_all_agents()

    return jsonify({
        "total": len(agents),
        "agents": agents
    })


# =====================================
# TASK QUEUE - GET TASKS
# =====================================

@app.route("/tasks", methods=["GET"])
def get_tasks():
    with get_connection() as conn:
        tasks = conn.execute(
            "SELECT * FROM tasks ORDER BY id DESC"
        ).fetchall()

    return jsonify([
        dict(task) for task in tasks
    ])


# =====================================
# TASK QUEUE - CREATE TASK
# =====================================

@app.route("/tasks", methods=["POST"])
def create_task():
    data = request.get_json(silent=True) or {}

    title = data.get("title")
    description = data.get("description", "")
    agent = data.get("agent", "orchestrator")

    available_agents = get_all_agents()

    if not isinstance(title, str) or not title.strip():
        return jsonify({
            "error": "Title wajib diisi"
        }), 400

    if not isinstance(agent, str):
        return jsonify({
            "error": "Agent tidak valid"
        }), 400

    if agent != "orchestrator" and agent not in available_agents:
        return jsonify({
            "error": "Agent tidak ditemukan"
        }), 400

    if not isinstance(description, str):
        return jsonify({
            "error": "Description harus berupa teks"
        }), 400

    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO tasks (
                title,
                description,
                agent
            )
            VALUES (?, ?, ?)
            """,
            (
                title.strip(),
                description,
                agent
            )
        )

        task_id = cursor.lastrowid

    return jsonify({
        "message": "Task berhasil dibuat",
        "task_id": task_id,
        "assigned_agent": agent,
        "status": "pending"
    }), 201


# =====================================
# TASK MANAGER - UPDATE STATUS
# =====================================

@app.route("/tasks/<int:task_id>/status", methods=["PATCH"])
def update_task_status(task_id):
    data = request.get_json(silent=True) or {}

    status = data.get("status")

    if status not in ALLOWED_STATUSES:
        return jsonify({
            "error": "Status tidak valid",
            "allowed_statuses": ALLOWED_STATUSES
        }), 400

    with get_connection() as conn:
        cursor = conn.execute(
            """
            UPDATE tasks
            SET status = ?
            WHERE id = ?
            """,
            (status, task_id)
        )

        if cursor.rowcount == 0:
            return jsonify({
                "error": "Task tidak ditemukan"
            }), 404

    return jsonify({
        "message": "Status berhasil diperbarui",
        "task_id": task_id,
        "status": status
    })


# =====================================
# ERROR HANDLER
# =====================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "error": "Endpoint tidak ditemukan"
    }), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        "error": "Internal server error"
    }), 500

@app.route("/tasks/<int:task_id>/result", methods=["GET"])
def get_task_result(task_id):
    with get_connection() as conn:
        result = conn.execute(
            "SELECT * FROM task_results WHERE task_id = ?",
            (task_id,)
        ).fetchone()

    if result is None:
        return jsonify({
            "error": "Hasil tugas tidak ditemukan"
        }), 404

    return jsonify(dict(result)), 200

# =====================================
# START SERVER
# =====================================

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=8000,
        debug=False
    )
