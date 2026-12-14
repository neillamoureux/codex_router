  ## Codex routing

  Use the repository model-router skill for substantive software-development
  tasks.

  Routing policy:

  - Classify work as SIMPLE, NORMAL, or COMPLEX using the repository
    model-router skill.
  - Keep SIMPLE work in the primary session. Delegate NORMAL and COMPLEX work
    to the configured routine or complex worker profiles when available.
  - Treat those profiles as capability tiers, not fixed model names. Follow
    their current configuration as models and agent names evolve.
  - Use at most one implementation worker for a task. Reuse the existing task
    owner for follow-ups, and transfer ownership only when escalating tiers.
  - Close completed workers with close_agent.
