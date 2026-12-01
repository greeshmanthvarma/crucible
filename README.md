# Crucible

Crucible is a local coding-agent harness. The model works in an isolated Git
worktree, interactive commands require approval tied to an exact command digest,
and the harness controls validation, acceptance, and integration. Conversations,
tool traces, and artifacts are retained across restarts.

The app uses FastAPI and SQLite with a React frontend. Docker isolates commands,
and LiteLLM connects to model providers. The CLI runs fixture-based evaluations
and bounded improvement experiments.

## Quick start

Install Git, Python 3.13, uv, Node.js 24, and pnpm. Start Docker before creating
tasks or running behavioral evaluations.

```sh
make install
make milestone
```

`make install` installs locked dependencies and prepares the local tokenizer
cache. `make milestone` runs a deterministic workflow test without live model
credentials.

Start the backend and frontend in separate terminals from the repository root.

```sh
CRUCIBLE_DEVELOPMENT_ORIGIN=http://localhost:5173 make dev-backend
```

```sh
make dev-frontend
```

Open `http://localhost:5173/#bootstrap=<secret>` with the one-time secret printed
by the backend. If Vite prints a different origin, use that origin in both the
URL and the backend environment variable.

Register a local Git repository with at least one commit, create a task from
`HEAD`, and send a message. The default `fake` model exercises the workflow
without credentials. For real coding, set `CRUCIBLE_MODEL` and the provider
credential before starting the backend. [Model setup](guides/local-operations.md#model-configuration)

## Checks

- `make check` runs lint, type checks, tests, migration checks, OpenAPI drift
  detection, and the frontend build.
- `make smoke-eval` runs deterministic fixture evaluations with Docker.
- `make smoke-docker` and `make smoke-real-model` exercise optional integrations
  with a configured image or provider credentials.

## Guides

- [Local operations](guides/local-operations.md) covers model setup, token
  counting, command approvals, evaluation, and repair runs.
- [Benchmarks and experiments](guides/benchmark-experiments.md) covers SWE-bench
  admission, calibration, mining, and the isolated improvement CLI.
