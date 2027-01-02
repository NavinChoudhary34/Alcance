
# ADR-0001: Modular monolith with resumable agent workflows

## Context

Alcance has many parts: a data pipeline, ML models, four agents, an API, a RAG pipeline,
communication providers and two web portals (an administrator portal for targeting,
campaigns and analytics, and a candidate portal for registration and the enrollment
assistant). I am building it alone in about 120 working hours, and it has to run on free
or low-cost hosting. Agent workflows pause for human approval and for external events
(webhooks, candidate replies), so I cannot assume a process that stays alive for hours.

## Options considered

1. **Microservices** (one deployable per agent). They scale independently, but they bring
   many deployables, network contracts and distributed debugging. I cannot afford that in
   the time I have.
2. **Modular monolith** (one codebase, one FastAPI backend, modules per domain, one
   Postgres database). It is simple for me to build, test and deploy. I chose this.
3. **Scripts and notebooks first, API later.** This gives me no shared workflow state and
   no approval gates, so it does not meet my plan.

## Decision

- I will keep one codebase (`src/alcance`) with modules for data, ML, agents,
  communication, enrollment and analytics. Modules will call each other through Python
  interfaces, not HTTP.
- I will serve both portals from one FastAPI backend.
- I will run agent workflows on LangGraph with Postgres checkpoints, so each one can pause
  and resume without a long-running process.
- I will run the scheduler and background worker as a separate process from the same
  codebase, so timed jobs do not depend on the web process staying awake.

## Consequences

- Easier: one repository, one CI pipeline, one deployment, and simple end-to-end tests.
- Harder: in a monolith every module runs in the same process, so nothing physically stops
  one module from importing another's internals or reading its database tables. With
  microservices the network forces each service to go through a defined interface. Here I
  have to keep the separation myself: each module exposes a small set of functions, other
  modules call only those, and a tool such as import-linter can enforce the rules in CI.
  Narrow interfaces also let me split a module out later.
- Risk: free hosting tiers may put idle web services to sleep. I will check this at S43 and
  keep the scheduler out of the web process.
