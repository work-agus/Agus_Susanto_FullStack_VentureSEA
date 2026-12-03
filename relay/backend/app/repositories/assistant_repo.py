import json


def get_conversation_owner(db, conversation_id: str) -> int | None:
    row = db.execute(
        "SELECT user_id FROM assistant_messages WHERE conversation_id = ? LIMIT 1",
        (conversation_id,),
    ).fetchone()
    return row["user_id"] if row else None


def get_messages(db, conversation_id: str, limit: int = 20) -> list[dict]:
    rows = db.execute(
        "SELECT role, content FROM assistant_messages "
        "WHERE conversation_id = ? ORDER BY id DESC LIMIT ?",
        (conversation_id, limit),
    ).fetchall()
    return [{"role": r["role"], "content": r["content"]} for r in reversed(rows)]


def save_messages(db, conversation_id: str, user_id: int, messages: list[tuple[str, str]], created_at: str) -> None:
    db.executemany(
        "INSERT INTO assistant_messages (conversation_id, user_id, role, content, created_at) "
        "VALUES (?, ?, ?, ?, ?)",
        [(conversation_id, user_id, role, content, created_at) for role, content in messages],
    )
    db.commit()


def create_pending_actions(db, actions: list[dict], created_at: str) -> None:
    if not actions:
        return
    db.executemany(
        "INSERT INTO pending_actions (id, conversation_id, user_id, tool_name, arguments_json, status, created_at) "
        "VALUES (?, ?, ?, ?, ?, 'pending', ?)",
        [
            (
                a["id"],
                a["conversation_id"],
                a["user_id"],
                a["tool_name"],
                json.dumps(a["arguments"]),
                created_at,
            )
            for a in actions
        ],
    )
    db.commit()


def get_pending_action(db, action_id: str) -> dict | None:
    row = db.execute("SELECT * FROM pending_actions WHERE id = ?", (action_id,)).fetchone()
    if row is None:
        return None
    data = dict(row)
    data["arguments"] = json.loads(data.pop("arguments_json"))
    return data


def update_pending_action_status(db, action_id: str, status: str) -> None:
    db.execute("UPDATE pending_actions SET status = ? WHERE id = ?", (status, action_id))
    db.commit()


def log_audit(
    db,
    conversation_id: str,
    user_id: int,
    tools_called: list[str],
    duration_ms: int,
    status: str,
    created_at: str,
) -> None:
    db.execute(
        "INSERT INTO assistant_audit (conversation_id, user_id, tools_called, duration_ms, status, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (conversation_id, user_id, json.dumps(tools_called), duration_ms, status, created_at),
    )
    db.commit()


def list_audit(db, user_id: int | None = None, limit: int = 50) -> list[dict]:
    if user_id is None:
        rows = db.execute(
            "SELECT * FROM assistant_audit ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    else:
        rows = db.execute(
            "SELECT * FROM assistant_audit WHERE user_id = ? ORDER BY id DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
    result = []
    for r in rows:
        item = dict(r)
        item["tools_called"] = json.loads(item["tools_called"])
        result.append(item)
    return result
