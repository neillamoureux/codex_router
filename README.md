# Codex Model Router

A repository-local Codex routing policy for handling simple work in the primary
session and delegating substantive engineering to workers selected by
capability.

## Repository contents

```text
.agents/skills/model-router/SKILL.md
.codex/agents/model_router_routine.toml
.codex/agents/model_router_complex.toml
.codex/config.merge.toml
docs/codex-routing.md
```

## Routing behavior

The primary session classifies software-development tasks by reasoning needs:

```text
SIMPLE   -> PRIMARY
NORMAL   -> model_router_routine
COMPLEX  -> model_router_complex
```

The routine and complex profiles are capability tiers. Their names stay stable
as model offerings change. The `model` setting in each profile selects the
current model for that tier and can be updated independently.

Follow-up messages for the same task go to its existing worker. A task has one
implementation owner. Separate tasks may use separate workers when the
session's configured concurrency limit allows it.

## Installation

Copy the repository-local files into the project where Model Router should be
used:

```bash
mkdir -p .agents/skills/model-router
mkdir -p .codex/agents

cp /path/to/codex_router/.agents/skills/model-router/SKILL.md \
   .agents/skills/model-router/

cp /path/to/codex_router/.codex/agents/model_router_routine.toml \
   .codex/agents/

cp /path/to/codex_router/.codex/agents/model_router_complex.toml \
   .codex/agents/
```

Do not overwrite the target project's existing `AGENTS.md`, skills, agents, or
Codex configuration.

## Local Codex configuration

Enable agents and set a concurrency limit suitable for the environment. The
repository's merge snippet uses the current local defaults, including a primary
model example. Update model assignments as needed when available models change.

```toml
model = "gpt-6-luna"
model_reasoning_effort = "low"

[agents]
enabled = true
max_concurrent_threads_per_session = 2
```

Merge `.codex/config.merge.toml` into the user's local Codex configuration; do
not replace the whole configuration. Keep machine-specific settings such as
personal paths, credentials, plugins, and project trust entries local.

## Validation

Start Codex from the target project and verify that it reports the selected
route before substantive work:

```text
ROUTE: SIMPLE -> PRIMARY
ROUTE: NORMAL -> ROUTINE WORKER
ROUTE: COMPLEX -> COMPLEX WORKER
```

See [docs/codex-routing.md](docs/codex-routing.md) for the policy and validation
checklist.
