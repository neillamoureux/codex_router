# Codex Model Router

A repository-local Codex routing policy for handling simple work in the primary
session and delegating substantive engineering to workers selected by
capability.

## Repository contents

```text
.agents/skills/model-router/SKILL.md
.agents/skills/model-router/references/worker-contract.md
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
implementation owner. At most one routine worker and one complex worker may
be active in the session. One of each can work on independent tasks when the
configured concurrency limit allows it. If a tier is busy, wait for it to
become free before starting another task at that tier.

## Installation

Copy the repository-local files into the project where Model Router should be
used:

```bash
mkdir -p .agents/skills/model-router/references
mkdir -p .codex/agents

cp /path/to/codex_router/.agents/skills/model-router/SKILL.md \
   .agents/skills/model-router/

cp /path/to/codex_router/.agents/skills/model-router/references/worker-contract.md \
   .agents/skills/model-router/references/

cp /path/to/codex_router/.codex/agents/model_router_routine.toml \
   .codex/agents/

cp /path/to/codex_router/.codex/agents/model_router_complex.toml \
   .codex/agents/
```

Inspect existing files before copying: the commands above overwrite files at
their destinations. Merge any local customizations and add an instruction to
the project's `AGENTS.md` to use the model-router skill for substantive
software-development work. The coordinator must pass the installed skill
contract path to workers.

To use the profiles across projects, install both the skill (including its
`references` directory) and profiles at the appropriate user skill and Codex
agent locations. A symlink to this repository can also share the files, provided
its target remains available. Restart Codex after installation.

## Upgrading older installations

1. Inspect and back up any customized routing skill, `AGENTS.md`, configuration,
   and `model_router_terra.toml` or `model_router_sol.toml` files in both the
   project and `~/.codex/agents`.
2. Install the new skill, its worker contract, and the routine and complex
   profiles together, preserving local customizations. Update references to
   `model_router_terra` and `model_router_sol` in routing instructions and
   config to `model_router_routine` and `model_router_complex`.
3. Once no configuration uses the old profiles, remove or archive the old
   agent files outside the agents directory so Codex does not discover them.
   Restart Codex and confirm both new profiles are available.

During migration the coordinator recognizes the old escalation marker as well
as the new one. Worker profiles need the shared contract installed before use.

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
