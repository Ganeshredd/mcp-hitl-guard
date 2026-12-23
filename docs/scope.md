# Workspace and permission guards

`ScopeContext` describes the authenticated actor, the active workspace, and
the roles and scopes assigned by your application. Construct it from verified
session or OAuth state on the server, not from an agent's tool arguments.
It is immutable, but it does not authenticate the caller or fetch live roles.

## Pin the workspace before accessing data

`enforce_active_workspace(context, ...)` returns the active workspace. A
non-empty conflicting requested workspace is rejected by default with
`WorkspaceMismatchError`. Use the returned ID for your data access. If an
application intentionally chooses to ignore stale conversation memory,
`override_stale_memory=True` pins the active workspace instead. This is
not permission to access data from the stale workspace.

Supply `required_permission` to check authorization. Without a policy, the
permission must be in `context.scopes`. With an `AccessPolicy`, it is the
policy's decision that controls access. A denial raises
`UnauthorizedActionError`. Without a required permission no permission
check is made.

## Compose access policies

- `StaticRolePolicy` grants an exact permission found in the actor's scopes or
  configured roles; a role grant of `"*"` covers all permissions. It does not
  query an identity provider.
- `AllOfPolicy` requires every child to grant; use it when independent
  checks must all pass.
- `AnyOfPolicy` requires at least one child to grant; use it only when any
  listed authorization path is sufficient.

Both composition policies require at least one child. A child that raises
or returns anything other than exactly `True` is treated as denying. All-of
stops at its first denial; any-of stops at its first grant. In any-of, an
error in one child does not veto a valid grant by another.

## Example: reject stale workspaces and unauthorized writes

```python
from mcp_hitl_guard import (
    AllOfPolicy,
    AnyOfPolicy,
    ScopeContext,
    StaticRolePolicy,
    UnauthorizedActionError,
    WorkspaceMismatchError,
    enforce_active_workspace,
)

context = ScopeContext(
    actor_id="demo-user",
    active_workspace_id="east",
    roles=frozenset({"buyer", "reviewer"}),
)
buyer = StaticRolePolicy({"buyer": {"orders:read", "orders:create"}})
reviewer = StaticRolePolicy({"reviewer": {"orders:read"}})
both = AllOfPolicy([buyer, reviewer])
either = AnyOfPolicy([buyer, reviewer])

assert enforce_active_workspace(
    context, required_permission="orders:read", policy=both
) == "east"
assert either.is_allowed(context, "orders:create")
assert not both.is_allowed(context, "orders:create")

try:
    enforce_active_workspace(context, requested_workspace_id="west")
except WorkspaceMismatchError:
    print("Workspace denied")
else:
    raise AssertionError("Cross-workspace access accepted")

try:
    enforce_active_workspace(
        context, required_permission="orders:create", policy=both
    )
except UnauthorizedActionError:
    print("Permission denied")
else:
    raise AssertionError("Unauthorized write accepted")
```

In a real server, translate these exceptions into an appropriate denial
response; avoid exposing tenant details in untrusted logs or responses.
The guard cannot secure application code that ignores the returned workspace,
unprotected tool paths, or authorization derived from unverified context.
Use it with `guard_mcp_write` for mutating tools, and consult the
[threat model](threat-model.md) for boundary assumptions.
