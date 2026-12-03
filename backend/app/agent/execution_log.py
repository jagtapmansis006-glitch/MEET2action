from app.services.supabase_rest import insert_row


def log_action(user: dict, action: str, details: dict | None = None) -> None:
    """Write one line to the agent_logs table. Never breaks the request if it fails."""
    insert_row(
        "agent_logs",
        {"action": action, "details": details or {}},
        user["token"],
    )
    