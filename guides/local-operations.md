# Local operations

For installation and browser sign-in, see the [quick start](../README.md#quick-start).

## Token counting

Token counting is local: production context checks and host budget reservations
share a pinned `tiktoken` `o200k_base` policy over the complete Responses payload
(messages, tool calls/results, and schemas), with 20% plus framing headroom.
This is an estimate, not an exact or universal model tokenizer mapping;
provider-reported usage remains authoritative and reservation overruns fail closed.
`make install` downloads the hash-pinned vocabulary once to
`~/.cache/crucible/tiktoken`. Set `TIKTOKEN_CACHE_DIR` before installation and
startup to override this persistent location. For manual backend setup, run
`uv run python -m crucible.models.token_counting --prepare` after `uv sync`.
Runtime refuses missing/corrupt vocabulary rather than downloading it or falling
back to character counts. Both worker Dockerfiles prepare a read-only-accessible
cache at image-build time; existing images must be rebuilt and readmitted.
The older character estimator remains only for historical repair evidence replay
and explicitly injected test fixtures, not production dispatch.

## Modest Eval Runner

The Eval Runner is an explicit local CLI. It creates ordinary Tasks and Runs from
pinned Git fixture commits, evaluates the Workspace after each Run, and retains
each Trial, report Artifact, and raw trace reference. Hidden behavioral checks
need a reachable Docker daemon and the pinned Alpine evaluator image under
`evals/development/cases/`. The `smoke` Suite has one harness Case and two small
coding Cases; hidden test source never enters the coding Task Workspace.

From `backend/`, run a repeatable offline proof in a fresh data directory:

```sh
uv run crucible eval run smoke --deterministic --trials 2 --data-dir "$(mktemp -d /tmp/crucible-eval.XXXXXX)"
```

`make smoke-eval` runs one Trial per Case. The deterministic gateway uses the
normal model/tool loop with a versioned local trajectory (`fake` model, no
provider credentials). A live model run is opt-in: set a real model in a Case
manifest and invoke `eval run` without `--deterministic`.

```sh
uv run crucible eval show <invocation-id> --data-dir <same-dir>
```

Each row links to a private JSON report (fixture/config digests, verdict,
evaluator evidence, metrics, raw Run trace IDs). `--trials N` repeats each Case
with a fresh fixture and separate Task/Run identities. `estimated_cost` stays
`null` until you pass a versioned `--price-table`.

Case manifests may set `[budgets]`, `[settings]` (including Validation command
specs), and `[setup].required_paths`. If a Case requests `execute_command`, the
CLI prints the exact command and Approval digest and waits for `approve` or
`deny`—closing input does not imply approval. Held-out partitions need
`--partition held-out` and `--held-out-root <private-root>`; deterministic
trajectories are unavailable there.

## Task workflow

Repository registration stores the canonical Git root. Repository settings
snapshot Validation commands, sandbox image/network policy, repair bounds, and
Compaction limits into each Run.

A Task owns one retained Conversation across Runs. Steering joins the active Run
at the next model boundary; a message after a terminal Run starts another.
Compaction summarizes complete semantic units without deleting original Messages,
traces, or Artifacts. Validation is harness-authored; repair stays bounded inside
the same Run.

Acceptance creates an immutable Result Revision in the Task Workspace and leaves
the registered checkout unchanged. Integration needs a selected Result Revision,
the expected target ref/revision, and a clean target. Conflicts abort only when
exact restoration is proven; otherwise durable state is `recovery_required`.
Integrated Tasks keep Conversation, Validation evidence, Result Revisions,
Artifacts, and Integration history for later review.

## Model configuration

Crucible embeds LiteLLM `1.102.0` behind a single Responses gateway for all real
providers. Provider/model pairs must support LiteLLM's Responses interface;
unsupported combinations fail without a Chat Completions fallback. The `fake`
model remains available for deterministic local execution and tests. Set the
credential env var for the selected provider (for example `OPENAI_API_KEY`).
Secrets are read by the provider SDK and never written to Events, Context
Manifests, or Task worktrees. Default quality gates use captured chunks and
scripted gateways only.

```sh
export CRUCIBLE_MODEL=openai/gpt-6-luna
export CRUCIBLE_MODEL_INPUT_LIMIT=100000
export CRUCIBLE_MODEL_OUTPUT_RESERVE=4096
export CRUCIBLE_MAX_STEPS=20
export CRUCIBLE_MAX_TOOL_CALLS=100
export CRUCIBLE_MAX_MODEL_TOKENS=200000
export CRUCIBLE_MAX_ACTIVE_SECONDS=600
```

Defaults: 20 Steps per Run, at most 100 Tool Calls in one batch. Each request
records a Context Manifest (model, estimated input size, root instruction digest,
Tool schema digest). Oversize required evidence fails with `context_limit`;
exhausted Steps fail with `budget_exhausted`.

The Responses adapter uses stateless requests (`store=false`) and replays
Crucible's durable normalized conversation, including provider Tool Call IDs.
Encrypted reasoning-state replay is not yet persisted.

Repository tools: `list_files`, `search_files`, `read_file`, `write_file`,
`edit_file`, `apply_patch`, `workspace_status`, `workspace_diff`. Paths stay inside the Task
worktree; reads/outputs are bounded; writes are atomic; a complete batch is
validated before any call begins. `execute_command` is the Docker-only command
boundary.

`search_files` returns bounded excerpts, workspace-relative paths and UTF-8 byte
offsets, including for long single-line JSON. Continue a truncated search by passing
`next_cursor` as `cursor` with the same query and path. Searches are not snapshots;
restart if files change. A timeout or scan-output limit is an incomplete search,
not proof of no matches. Match transport, retained stderr and serialized results
are independently bounded; oversized matches require a narrower expression.

Opt-in live connectivity smoke:

```sh
export CRUCIBLE_REAL_MODEL=...
# plus the provider credential
uv run pytest tests/contract/models/test_real_model_smoke.py
```

## Approved Docker commands

Docker with a reachable daemon is required to provision Tasks and execute
commands. Each Task owns one labeled dependency volume at
`/workspace/node_modules`. Commands are structured executable + arg arrays—never
shell strings—and each receives a durable Approval bound to the Tool Call and the
digest shown in the UI. Denial terminalizes that call without cancelling the Run.

Approved containers run as `65532:65532` with a read-only root filesystem, all
capabilities dropped, `no-new-privileges`, bounded CPU/memory/PIDs/time/output,
and network `none` unless the displayed command requests outbound access. Only
the Task worktree and its verified dependency volume are mounted. Provider
credentials stay on the host gateway; only explicit non-secret env entries in the
digest-bound spec are supplied (names visible in the UI, values not).

Stdout/stderr is independently bounded for live Events, model-facing text, and
retained evidence. Private content-addressed Artifacts live under
`CRUCIBLE_DATA_DIR/artifacts` (default `backend/data/artifacts`) with mode-0600
files, retrieved by opaque Artifact IDs. Cancellation and restart reconciliation
stop/remove exact label-verified containers and never replay an uncertain
command. Orphaned or ownership-mismatched Docker resources are reported, not
automatically deleted.

Real lifecycle smoke (locally available, non-root-compatible image pinned by
digest):

```sh
export CRUCIBLE_DOCKER_TEST_IMAGE='example/runner@sha256:...'
cd backend
uv run pytest -m docker tests/integration/sandbox/test_docker_lifecycle.py -q
```

## Repair runs

In a chat with a failed Run, send `/repair`. The host diagnoses the incident,
reviews a sealed reproduction, verifies its baseline, and tries up to three
proposals per independently approved fix. Accepted fixes advance the next fix's
baseline. Fixed development and private validation gates must not regress.
The compact repair card survives refresh and shows the stage, charged role
attempts, safe outcome and PR link. Ordinary command approvals remain unchanged.

Use **Stop repair** to cancel active execution. Send `/repair resume` (or use
**Resume repair**) after stopping, an interruption or an infrastructure error;
startup never resumes automatically. `/repair close` closes an inactive repair
without deleting its evidence or worktree. Unknown edits stop for review and are
preserved. Stop before closing an active repair. The branch `repair/<repair-id>`
and `CRUCIBLE_DATA_DIR/repair-worktrees/<repair-id>` are retained.

Run the committed harness from a clean, current `main` checkout and restart it
before real repairs. Admission fetches remote main without changing working files
and checks the running source identity. Configure the Crucible origin on GitHub,
authenticate `gh` on the host, and keep Git author identity configured. One repair
executes globally; an existing open repair PR blocks another, including a repair
whose label application failed. Publication retries discover the saved head/base
PR before creating one. No accepted commits means no PR. Publication never
force-pushes or merges; merge the PR and update/restart main manually.

Repair workers require Docker and a locally available image pinned by digest:

```sh
export CRUCIBLE_REPAIR_IMAGE='your-worker@sha256:<full-image-digest>'
export CRUCIBLE_MODEL='your-provider/model'
# Set the selected provider's credential on the host, e.g. OPENAI_API_KEY.
export CRUCIBLE_REPAIR_GATEWAY_ENDPOINT='http://host.docker.internal:8000/internal/repair-model/responses'
```

The gateway endpoint must be reachable from workers at the backend's actual port.
Workers receive scoped, expiring gateway credentials and finite budgets; provider
and GitHub credentials remain on the host. Diagnosis/review cannot edit source;
proposal commands operate in the repair worktree, without private eval mounts.
Missing historical evidence can make a reproduction unsupported; it must not be
invented to obtain an improvement.

Accepted incidents are private local regression data. Back up the database,
`CRUCIBLE_DATA_DIR/artifacts`, `repair-incidents`, and `repair-fixtures` together;
references alone are not portable. Keep these private files out of Git and PR
bodies. The public PR report uses mechanism categories and observed counts, and
includes measurement limits. A private local JSON report includes case IDs and
provenance, so retain its output with private permissions:

```sh
cd backend
umask 077
uv run python scripts/report_repairs.py --database crucible.db <repair-id> > data/repair-report.json
```

The CLI reads durable role attempts (including invalid outputs and infrastructure
retries), executed trial observations, reported versus estimated tokens, cache
reuse and wall/execution intervals. Missing historical timings/cache records stay
unavailable. Reused evidence is not added to executed-job token totals. Provider
records do not prove a natural failure: `natural_failure_verified` remains false
until a human separately verifies the source incident. Deterministic fixtures and
scripted providers are plumbing checks, not natural-improvement measurements.

For the live demonstration, first pass deterministic stop/resume/restoration and
Docker containment checks. Choose an actual failed Run from normal work under the
unchanged running harness, invoke `/repair`, and retain its private report and
verified PR evidence. Do not seed a defect or change evaluation gates to obtain a
success. If no supported improvement is found, record that result. The user
reviews/merges the PR and restarts the updated harness. CI uses fake providers;
paid provider calls and real publication are separate user-invoked work.
