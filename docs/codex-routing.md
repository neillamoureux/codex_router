# Codex Model Routing

This repository selects an execution tier by task complexity. The primary
session handles simple work and coordinates routine or complex worker profiles
for substantive engineering.

## Routing policy

| Classification | Execution |
|---|---|
| SIMPLE | Handle directly in the primary session |
| NORMAL | Delegate to the configured routine worker |
| COMPLEX | Delegate to the configured complex worker |

Report the selected route before substantive work:

```text
ROUTE: SIMPLE -> PRIMARY
ROUTE: NORMAL -> ROUTINE WORKER
ROUTE: COMPLEX -> COMPLEX WORKER
```

The profile names `model_router_routine` and `model_router_complex` describe
capability tiers. Model assignments live in each profile's `model` field and
can change without changing the routing policy or profile names.

## Ownership and worker reuse

Routing is task-scoped rather than turn-scoped. Each task has at most one
implementation owner.

When a worker already owns the current task:

1. Send follow-up instructions to that worker.
2. Keep using it through clarifications, requested adjustments, and validation
   fixes.
3. Transfer ownership only when the task is reclassified to a different tier
   or the task is complete.

On escalation from NORMAL to COMPLEX, stop assigning work to the routine
worker, pass its findings and working-tree state to the complex worker, and
continue with the complex worker as the sole owner. The coordinator recognizes
the canonical `MODEL_ROUTER_ESCALATE_COMPLEX` marker and, during migration, the
legacy `MODEL_ROUTER_ESCALATE_SOL` marker from older routine profiles.

At most one routine worker and one complex worker may be active across the
session. One of each may work on independent tasks when the environment
concurrency limit allows it. If the required tier is already busy with another
task, wait for it to become free. Do not create parallel workers for the same
task.

## Worker cleanup

When a worker reaches a terminal state, record its result and validation
information, close it, and clear its task reference. Completed workers may still
count toward the configured concurrency limit until closed.

## Agent definitions

The worker profiles are stored in:

```text
.codex/agents/model_router_routine.toml
.codex/agents/model_router_complex.toml
```

The routing policy is stored in:

```text
.agents/skills/model-router/SKILL.md
.agents/skills/model-router/references/worker-contract.md
```

The coordinator passes the installed contract path in each handoff. Worker
profiles read this shared contract before working; the coordinator alone applies
the routing and delegation rules. See the README for installation and migration
instructions.

## Local Codex configuration

Enable agents and set the concurrency limit to suit the environment. The
repository merge snippet includes the current local model defaults. Model
assignments should be updated independently as the available models change.
Do not commit machine-specific configuration such as personal paths,
credentials, plugins, or project trust entries.

## Validation checklist

Use a fresh Codex session when checking the policy.

### SIMPLE task

Submit a small, obvious request. Expected route:

```text
ROUTE: SIMPLE -> PRIMARY
```

No worker should be created.

### NORMAL task

Submit an ordinary implementation or debugging request. Expected route:

```text
ROUTE: NORMAL -> ROUTINE WORKER
```

Exactly one `model_router_routine` worker should own the task. Send it a
follow-up before it finishes and confirm the same worker receives it.

### COMPLEX task

Submit a task involving architecture, concurrency, security, or difficult
ambiguous debugging. Expected route:

```text
ROUTE: COMPLEX -> COMPLEX WORKER
```

Exactly one `model_router_complex` worker should own the task. Send it a
follow-up before it finishes and confirm the same worker receives it.

### Escalation

Start a NORMAL task and confirm it begins with the routine worker. If its
investigation shows that the task requires complex-level reasoning, confirm
ownership transfers to the complex worker and the routine worker stops receiving
new work for that task.

### Session worker limits

Run independent NORMAL and COMPLEX tasks concurrently. Confirm there is at
most one active worker of each tier. Request another NORMAL task while the
routine worker is occupied and confirm it waits for that tier rather than
starting or reassigning a second routine worker. Repeat for COMPLEX.

### Cleanup

After a worker finishes, confirm that it is closed. Then start another task of
the same role and verify that the completed worker does not block it.

## Expected routing trace

A trace may look like this:

```text
ROUTE: NORMAL -> ROUTINE WORKER
SPAWNED: model_router_routine <id>
REUSED: model_router_routine <id>

ROUTE: COMPLEX -> COMPLEX WORKER
SPAWNED: model_router_complex <id>
CLOSED: model_router_routine <id>
CLOSED: model_router_complex <id>
```
