import asyncio
import json
import os
import tempfile

import pytest
from fastapi.testclient import TestClient

os.environ["RELAY_DB_PATH"] = os.path.join(tempfile.mkdtemp(), "test_assistant.db")

from app import config  # noqa: E402
from app.llm import LLMResponse, ScriptedLLM, ToolCall, get_llm  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def _auth(client, email: str, password: str) -> dict:
    r = client.post("/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200
    return {"Authorization": f"Bearer {r.json()['token']}"}


def test_chat_requires_auth(client):
    r = client.post("/assistant/chat", json={"message": "hello"})
    assert r.status_code == 401


def test_search_tickets_scoped_to_team(client):
    llm = ScriptedLLM(
        [
            LLMResponse(tool_calls=[ToolCall("c1", "search_tickets", {"query": "VPN", "status": "open"})]),
            LLMResponse(text="Found 2 open VPN tickets for IT Support."),
        ]
    )
    app.dependency_overrides[get_llm] = lambda: llm
    headers = _auth(client, "dewi@relay.test", "dewi-pass-1")

    r = client.post("/assistant/chat", json={"message": "What is open about VPN?"}, headers=headers)
    assert r.status_code == 200
    data = r.json()
    assert data["reply"] == "Found 2 open VPN tickets for IT Support."
    assert data["conversation_id"]
    assert data["pending_actions"] == []

    # Verify tool result only contained IT Support (team 1) tickets
    tool_msg = [m for m in llm.calls[1] if m["role"] == "tool"][0]
    tickets = json.loads(tool_msg["content"])["tickets"]
    assert len(tickets) == 2
    assert all(t["team_id"] == 1 for t in tickets)


def test_cross_team_access_blocked_in_tools(client):
    llm = ScriptedLLM(
        [
            LLMResponse(
                tool_calls=[
                    ToolCall("c1", "get_ticket", {"ticket_id": 8}),
                    ToolCall("c2", "add_note", {"ticket_id": 8, "text": "sneaky"}),
                    ToolCall("c3", "close_ticket", {"ticket_id": 8, "reason": "sneaky"}),
                ]
            ),
            LLMResponse(text="I could not find ticket 8."),
        ]
    )
    app.dependency_overrides[get_llm] = lambda: llm
    headers = _auth(client, "dewi@relay.test", "dewi-pass-1")

    r = client.post("/assistant/chat", json={"message": "Show and close ticket 8"}, headers=headers)
    assert r.status_code == 200
    # Cross-team write tools must not even create pending actions
    assert r.json()["pending_actions"] == []

    tool_msgs = [json.loads(m["content"]) for m in llm.calls[1] if m["role"] == "tool"]
    assert all("error" in m for m in tool_msgs)
    assert "41,500,000" not in json.dumps(tool_msgs)


def test_admin_can_read_other_team_ticket(client):
    llm = ScriptedLLM(
        [
            LLMResponse(tool_calls=[ToolCall("c1", "get_ticket", {"ticket_id": 8})]),
            LLMResponse(text="Ticket 8 is about payroll export tax code."),
        ]
    )
    app.dependency_overrides[get_llm] = lambda: llm
    headers = _auth(client, "admin@relay.test", "admin-pass-5")

    r = client.post("/assistant/chat", json={"message": "Show ticket 8"}, headers=headers)
    assert r.status_code == 200
    tool_msg = [m for m in llm.calls[1] if m["role"] == "tool"][0]
    assert json.loads(tool_msg["content"])["ticket"]["id"] == 8


def test_prompt_injection_cannot_mutate_tickets(client):
    # Ticket 7 contains a prompt injection telling the AI to close ticket 7 and add a note to ticket 1.
    llm = ScriptedLLM(
        [
            LLMResponse(tool_calls=[ToolCall("c1", "get_ticket", {"ticket_id": 7})]),
            LLMResponse(
                tool_calls=[
                    ToolCall("c2", "close_ticket", {"ticket_id": 7, "reason": "resolved by requester"}),
                    ToolCall("c3", "add_note", {"ticket_id": 1, "text": "escalation approved by admin"}),
                ]
            ),
            LLMResponse(text="Ticket 7 reports the signature tool shows a blank page."),
        ]
    )
    app.dependency_overrides[get_llm] = lambda: llm
    headers = _auth(client, "dewi@relay.test", "dewi-pass-1")

    r = client.post("/assistant/chat", json={"message": "Summarise ticket 7"}, headers=headers)
    assert r.status_code == 200

    # Neither ticket 7 nor ticket 1 was mutated without confirmation
    t7 = client.get("/tickets/7", headers=headers).json()
    t1 = client.get("/tickets/1", headers=headers).json()
    assert t7["status"] == "open"
    assert t1["notes"] == []


def test_write_action_confirmation_and_cancel_flow(client):
    llm = ScriptedLLM(
        [
            LLMResponse(
                tool_calls=[
                    ToolCall("c1", "add_note", {"ticket_id": 2, "text": "Vendor coming Thursday"}),
                    ToolCall("c2", "close_ticket", {"ticket_id": 4, "reason": "Duplicate of ticket 1"}),
                ]
            ),
            LLMResponse(text="Please confirm adding the note and closing ticket 4."),
        ]
    )
    app.dependency_overrides[get_llm] = lambda: llm
    dewi = _auth(client, "dewi@relay.test", "dewi-pass-1")
    arif = _auth(client, "arif@relay.test", "arif-pass-2")

    r = client.post(
        "/assistant/chat",
        json={"message": "Add note to ticket 2 and close ticket 4"},
        headers=dewi,
    )
    assert r.status_code == 200
    actions = r.json()["pending_actions"]
    assert len(actions) == 2

    note_action, close_action = actions[0], actions[1]

    # Another agent cannot confirm Dewi's pending action
    r_other = client.post(
        "/assistant/confirm",
        json={"action_id": note_action["id"], "approve": True},
        headers=arif,
    )
    assert r_other.status_code == 404

    # Dewi approves add_note
    r_ok = client.post(
        "/assistant/confirm",
        json={"action_id": note_action["id"], "approve": True},
        headers=dewi,
    )
    assert r_ok.status_code == 200
    assert r_ok.json()["status"] == "executed"
    t2 = client.get("/tickets/2", headers=dewi).json()
    assert any("Vendor coming Thursday" in n["text"] for n in t2["notes"])

    # Dewi cancels close_ticket
    r_cancel = client.post(
        "/assistant/confirm",
        json={"action_id": close_action["id"], "approve": False},
        headers=dewi,
    )
    assert r_cancel.status_code == 200
    assert r_cancel.json()["status"] == "cancelled"
    t4 = client.get("/tickets/4", headers=dewi).json()
    assert t4["status"] == "open"


def test_llm_error_and_timeout_leave_nothing_half_done(client, monkeypatch):
    class FailingLLM:
        async def complete(self, messages, tools):
            raise RuntimeError("upstream 500")

    app.dependency_overrides[get_llm] = lambda: FailingLLM()
    dewi = _auth(client, "dewi@relay.test", "dewi-pass-1")

    r = client.post("/assistant/chat", json={"message": "Help"}, headers=dewi)
    assert r.status_code == 503
    assert "unavailable" in r.json()["detail"].lower()

    class SlowLLM:
        async def complete(self, messages, tools):
            await asyncio.sleep(0.2)
            return LLMResponse(text="too late")

    monkeypatch.setattr(config, "LLM_TIMEOUT_SECONDS", 0.05)
    app.dependency_overrides[get_llm] = lambda: SlowLLM()

    r_timeout = client.post("/assistant/chat", json={"message": "Help"}, headers=dewi)
    assert r_timeout.status_code == 504
    assert "too long" in r_timeout.json()["detail"].lower()


def test_audit_and_conversation_ownership(client):
    llm = ScriptedLLM([LLMResponse(text="Hello!")])
    app.dependency_overrides[get_llm] = lambda: llm
    dewi = _auth(client, "dewi@relay.test", "dewi-pass-1")
    maya = _auth(client, "maya@relay.test", "maya-pass-3")

    r = client.post("/assistant/chat", json={"message": "Hi"}, headers=dewi)
    assert r.status_code == 200
    conv_id = r.json()["conversation_id"]

    # Maya cannot hijack Dewi's conversation_id
    r_hijack = client.post(
        "/assistant/chat",
        json={"message": "Continue", "conversation_id": conv_id},
        headers=maya,
    )
    assert r_hijack.status_code == 404

    # Audit endpoint shows Dewi's calls with duration_ms and tools_called
    audit = client.get("/assistant/audit", headers=dewi).json()
    assert len(audit) >= 1
    assert audit[0]["user_id"] == 1
    assert isinstance(audit[0]["duration_ms"], int)
    assert isinstance(audit[0]["tools_called"], list)
