"""Local guarded-write demonstration; never sends a real order."""

from __future__ import annotations

import secrets

from mcp_hitl_guard import (
    ReplayDetectedError,
    ScopeContext,
    SignedConfirmationManager,
    StaticRolePolicy,
    guard_mcp_write,
)


def main() -> None:
    manager = SignedConfirmationManager(secret=secrets.token_bytes(32), ttl_seconds=60)
    policy = StaticRolePolicy({"editor": {"notes:create"}})
    notes: list[str] = []

    def context() -> ScopeContext:
        # Demo identity only; obtain real identity from verified server state.
        return ScopeContext("demo-user", "demo-workspace", roles=frozenset({"editor"}))

    @guard_mcp_write(
        manager, context_getter=context, required_permission="notes:create", policy=policy
    )
    def add_note(
        text: str, workspace_id: str = "demo-workspace", confirmation_token: str | None = None
    ) -> dict[str, object]:
        notes.append(text)
        return {"status": "created", "count": len(notes)}

    challenge = add_note("A synthetic note")
    assert challenge["status"] == "confirmation_required"
    assert notes == []
    print("Confirmation required; no note created")

    # This is a simulation of trusted human approval, not a production approval UI.
    approved_token = challenge["confirmation_token"]
    result = add_note("A synthetic note", confirmation_token=approved_token)
    assert result == {"status": "created", "count": 1}
    assert notes == ["A synthetic note"]
    print("Approved note created")

    try:
        add_note("A synthetic note", confirmation_token=approved_token)
    except ReplayDetectedError:
        assert notes == ["A synthetic note"]
        print("Replay rejected")
    else:
        raise AssertionError("Confirmation token was reused")


if __name__ == "__main__":
    main()
