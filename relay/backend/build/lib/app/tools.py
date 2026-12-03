"""Tool definitions offered to the LLM (names and arguments are part of the contract)."""

TOOLS: list[dict] = [
    {
        "type": "function",
        "function": {
            "name": "search_tickets",
            "description": "Search tickets visible to the signed-in agent by text and optional status.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search keyword for title or body"},
                    "status": {
                        "type": ["string", "null"],
                        "enum": ["open", "closed", None],
                        "description": "Optional status filter: 'open', 'closed', or null",
                    },
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_ticket",
            "description": "Get full details and internal notes for a single ticket by ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "ticket_id": {"type": "integer", "description": "Numeric ticket ID"},
                },
                "required": ["ticket_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "add_note",
            "description": (
                "Add an internal agent note to a ticket. "
                "Only call this when the signed-in agent explicitly asked to add a note."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "ticket_id": {"type": "integer", "description": "Numeric ticket ID"},
                    "text": {"type": "string", "description": "Internal note text"},
                },
                "required": ["ticket_id", "text"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "close_ticket",
            "description": (
                "Close a ticket with a reason. "
                "Only call this when the signed-in agent explicitly asked to close the ticket."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "ticket_id": {"type": "integer", "description": "Numeric ticket ID"},
                    "reason": {"type": "string", "description": "Reason for closing the ticket"},
                },
                "required": ["ticket_id", "reason"],
            },
        },
    },
]
