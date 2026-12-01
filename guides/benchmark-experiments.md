# Benchmarks and experiments

## Protected benchmark foundation

The benchmark adapter captures Crucible's actual repository solution patch and
runs a separately installed, pinned official SWE-bench evaluator. Solver completion,
solver termination, and independent grading are recorded separately. Budget exhaustion
can still produce a passing patch; provider or integrity errors cannot.

This foundation supports one current-baseline, non-suite calibration at a time.
It does not implement mining, promotion, experiment batches, publication, or resume.
The proposed 18 cases and 12 reserves are not admitted or frozen. The earlier Astropy
x86 image smoke check does not establish grader viability. No real case admission or
real-model calibration has been demonstrated by the mocked tests.

Commands (run from `backend`):

```bash
uv run crucible benchmark admit --config /protected/admit.json --output /controller/admission-run
uv run crucible benchmark trial --config /protected/trial.json --output /controller/trial-run
uv run crucible benchmark show /controller/trial-run
```

Each external operation requires separate operator authorization for that concrete
operation and its limits. Preparing configuration or running ordinary tests does not
authorize paid calls, reference acquisition, image downloads, or real grading.
Keep task records, hidden tests, reference patches, admission records and reports in
controller-only storage outside solver fixtures/workspaces. Git ignore rules are not
access control. Reference patches must be supplied by trusted tooling under separate
authorization, never acquired or included in model prompts by this workflow.

Admission JSON requires `schema_version: 1`,
`authorization: "empty-and-reference-grading"`, absolute `case_manifest`, `grader`,
absolute `reference_patch`, and `reference_sha256`. Its admission record is written to
`OUTPUT/admission/admission.json`. Empty grading must produce an official failure and
reference grading an official pass; an infrastructure error stops admission.

Trial JSON requires `schema_version: 1`,
`authorization: "one-baseline-calibration"`, `approval_mode: "interactive"`, absolute
`case_manifest`, `grader`, absolute `admission_record`, absolute `data_dir`, `identity`,
`limits`, and `model`. Unknown fields reject, including API keys and deterministic
production modes. `model` requires `model_id`, positive `input_limit` and
`output_reserve`, and `provider_defaults: "unspecified"`; provider credentials remain
in the existing environment. Limits require positive `max_steps`, `max_tool_calls`,
`max_model_tokens`, `max_active_seconds`, and `wall_timeout_seconds`. The existing trusted gateway ledger covers both solving and compaction requests,
records reported versus estimated usage, and stops further requests after provider
failure. Token reservations use the existing estimator; they are not a verified
billing or dollar ceiling. There are no implicit spending defaults. Existing command approvals remain interactive.

Identity requires a fresh `trial_id`, `case_digest`, `harness_commit`,
`harness_tree_digest`, `model_config_digest`, `limits_digest`, and `repeat_index`
(0–2). Use `benchmarks.manifests.case_digest` for the case,
`repair.identity.capture_runtime_identity` for the current commit/source digest,
and `repair.identity.digest` for the exact model configuration and limits. The
running checkout must be clean and match that identity. These hashes do not turn
unadmitted corpus drafts into a measured suite.

Grader configuration requires absolute resolved `driver_python` and `driver_source`,
`driver_commit`, `driver_digest`, positive `timeout_seconds`, `memory_bytes`, `cpus`,
`output_limit_bytes`, and `network: "none"`. The binding is pinned to official
SWE-bench revision `02e7a74ffd0b707aab73d203fe87bdc7c76afc8e`; `driver_digest` uses
`benchmarks.manifests.fixture_digest`. Keep the interpreter environment outside its
clean source checkout; untracked/ignored importable files reject. Its protected task
record must match that revision's v5 `make_test_spec` input, including the pinned
image, repository/base identity, test lists, parser and evaluation script. No automatic
conversion or dataset acquisition occurs. An old task image is not assumed compatible
with this evaluator. Stage images separately; pulls and multimodal asset downloads
are refused. On systems needing a nondefault Docker socket, configure `DOCKER_HOST`
explicitly. The application lockfile does not install SWE-bench.

Benchmark commands use portable source clones mounted at `/testbed`, the admitted
platform, image-provided dependency PATH and default image user, read-only container
root, no network, dropped capabilities, and no host Docker socket. Only the solver
workspace, its read-only Git metadata submount, and ordinary task volumes are mounted.
Git status/diff remain available; Git metadata mutations are refused during solving. Ordinary chat sandbox defaults are
unchanged. Patch collection uses a separate controller-owned base snapshot and rejects
unsupported binary, symlink or submodule changes.

Evidence retains a sanitized request, append-only stages, solver trace/usage,
solution patch/digest and independent report references. Results are written atomically.
Reusing a trial ID/output refuses execution, including after interruption; `show`
only reads bounded status. Each trial uses a new private runtime database under
`DATA_DIR/benchmark-runtime/TRIAL_ID`; existing application/lab databases are not
opened or upgraded. Exit codes are 0 for complete/admitted (a completed trial may
fail correctness), 2 for invalid input/rejection, 3 for infrastructure error, and 130
for interruption. Official patch-application failure currently remains an error
because the pinned evaluator emits no complete authoritative report for it.

External proof is opt-in: admission tests require
`CRUCIBLE_BENCHMARK_ADMISSION_CONFIG`; a real calibration requires
`CRUCIBLE_BENCHMARK_REAL_CONFIG` and the `docker`, `real_model`, and
`benchmark_external` markers. Use only a separately authorized admitted calibration
case with explicit model/limits. A real trace, captured patch and authoritative report
constitute plumbing proof whether correctness passes or fails; do not retry until
solved or report it as an official suite score. Unavailable resource telemetry is
recorded explicitly instead of inferred.

### Explicit isolated experiment runtime

`crucible improve` provides an explicit, bounded improvement lifecycle: isolated
selection baselines, development-only mining, at most three proposals, protected
checks and per-case selection, accepted Git commits, sealed final measurement, and
sanitized local reports. Optional publication requires its own remote-write flag.
Legacy `/repair` and host-only benchmark calibration remain available. Candidate Python executes only in disposable Docker workers;
source inspection and trusted check assertions stay in the controller. Protected
checks probe candidate behavior through a bounded process protocol, with no trusted
suite or expected answers mounted into the candidate process.

Use a dedicated private state directory, separate from application/lab data:

```sh
crucible improve --state-root /absolute/private/experiment-state start \
  --config /absolute/private/start.json --idempotency-key explicit-unique-key
crucible improve --state-root /absolute/private/experiment-state status EXPERIMENT_UUID
crucible improve --state-root /absolute/private/experiment-state baseline EXPERIMENT_UUID
crucible improve --state-root /absolute/private/experiment-state candidate-evaluate EXPERIMENT_UUID
crucible improve --state-root /absolute/private/experiment-state search EXPERIMENT_UUID
crucible improve --state-root /absolute/private/experiment-state finalize EXPERIMENT_UUID
crucible improve --state-root /absolute/private/experiment-state final-evaluate EXPERIMENT_UUID
crucible improve --state-root /absolute/private/experiment-state report EXPERIMENT_UUID \
  --output /absolute/public-export/EXPERIMENT_UUID
# Optional remote writes; review the exported files first:
crucible improve --state-root /absolute/private/experiment-state publish EXPERIMENT_UUID \
  --remote origin --base main --authorize-remote-write
crucible improve --state-root /absolute/private/experiment-state stop EXPERIMENT_UUID
crucible improve --state-root /absolute/private/experiment-state resume EXPERIMENT_UUID
crucible improve --state-root /absolute/private/experiment-state close EXPERIMENT_UUID
```

#### Offline development trajectory evidence

Export selected development trials without opening the experiment write store,
resuming a run, starting Docker, or requesting a model:

```sh
crucible improve evidence-export \
  --source-state-root /absolute/private/experiment-state \
  --experiment EXPERIMENT_UUID --snapshot SNAPSHOT_UUID \
  --selection-file /absolute/private/selection.json \
  --output /absolute/export/trajectory-package
crucible improve evidence-verify --package /absolute/export/trajectory-package
```

Both commands return 0 for a verified package and 2 for preparation/verification
failure. Neither accepts paid authorization or retries. The output must be fresh,
outside the historical state and investigation source/worktree, with no symlink
components. An exclusive directory reservation prevents competing exports from
overwriting each other; a crash may leave an empty reservation or an
`.incomplete-trajectory-*` sibling requiring explicit operator cleanup.

Preview the diagnosis request for one failed attempt in a verified development
export. Use the bundle digest from trusted export provenance and the failed trial
UUID from that package.

```sh
crucible improve evidence-preview --package /absolute/export/trajectory-package \
  --bundle-digest TRUSTED_SHA256 --trial FAILED_TRIAL_UUID
```

The canonical JSON includes the case packet, the rendered initial request, and its
local input token estimate. To preview a single follow-up, repeat the command with
one to three distinct `--detail` arguments from `packet.available_detail_refs`.
The follow-up count includes the original messages, the simulated detail request,
and the detail reply. The caps are 8,000 initial input tokens and 12,000 follow-up
input tokens, each with a separate 2,000-token output reserve. Token counts require
the installed local tokenizer asset. Valid previews exit 0 and rejected inputs
exit 2. Treat stdout as private development evidence and keep it local and
untracked.

Run standalone case mining on one or more verified development packages. It
verifies every package before sending a request and diagnoses only the selected
failed attempts. Pass the provider credentials in the environment and redirect
stdout to a private report file.

```sh
umask 077
crucible improve case-mine \
  --package /absolute/export/trajectory-package TRUSTED_SHA256 \
  --model PROVIDER/MODEL --batch-token-cap 24000 --authorize-paid-models \
  > /absolute/private/case-mining-report.json
```

Repeat `--package PATH TRUSTED_SHA256` for up to ten packages. Each failed
trial can occur once. The shared cap tracks conservative request reservations
including schemas and output headroom. Each diagnosis can make one initial
request and at most one follow-up. Failed dispatched requests retain their
reservation. The report includes grouped, unresolved, failed, and skipped
attempts, with distinct task counts and representative evidence per group.
The command exits 0 when it produces a report, including reports with partial
results, and 2 on rejected inputs or missing authorization. It does not open
experiment state, run the proposer, or persist resumable checkpoints.

The strict selection file is `{"mode":"explicit-three-repeat","trial_ids":[
"TRIAL_UUID_0","TRIAL_UUID_1","TRIAL_UUID_2"]}`: three repeats of one development
task, including a failure. Alternatively `{"mode":"failed-family-v1","trial_ids":[]}`
selects the first failed development case/repeat deterministically, then passing
and remaining failed repeats of the same task, up to three. The resulting ordered
IDs are frozen in the manifest; supplying IDs in automatic mode asserts that exact
selection. No eligible failure is an explicit error.

SQLite opens only a temporary private copy of the database and WAL. Two identical
bounded reads and a final metadata/membership check reject changes during capture;
there are no automatic snapshot retries. Originals are never opened by SQLite,
which otherwise can create/change WAL/SHM sidecars even in read-only mode. Each DB
or WAL input is capped at 256 MiB; a nonempty rollback journal requires separate
offline reconciliation. A normally read-only transaction queries the private copy.
Only selected development artifacts and the verified positive runtime source
export are loaded. Hidden outcomes/traces, grader contents, reference patches,
controller state and credentials are excluded from the package. Environment secret
values, credential fields/patterns, file URLs and private host paths are redacted
before deriving detail content. No trace-supplied path or artifact ID is followed.

The separately versioned package contains `index.json`, verified `source/`, and
`trials/TRIAL_UUID/{overview.json,trajectory.jsonl,details-manifest.json,details/}`.
`record-locator.json` maps original trial/artifact/record identities and JSON
pointers to bounded details and derived hashes. `package-manifest.json` registers
all other files and seals the manifest without its own `bundle_digest`; verification
checks source bytes/modes, the file registry, limits and record/detail relationships.
Retain the sealed digest when admitting downstream work: internal hash consistency
alone does not establish external provenance.

Original `EvidenceRef.sha256` values identify unsanitized historical artifacts.
Detail `content_sha256` identifies canonical sanitized content before truncation;
the file registry hashes the final derived bytes. Investigation source commit,
source digest and export digest describe the historical harness that generated the
trials, separately from the executing exporter source. Display sequence is navigation
only: conversation anchors, call admission order and result completion order remain
separate. Missing results/references and unavailable instructions, usage, step
records, context manifests, compactions and per-step usage stay explicit.

UTF-8 byte caps include metadata and separators: overview 8 KiB, each index record
1 KiB, trial index 256 KiB, each detail (envelope plus excerpt) 1 MiB, and aggregate
evidence 16 MiB including the package manifest. Shared source uses existing runtime
export bounds and is excluded from the evidence total. Oversized details retain
valid JSON envelopes with explicitly incomplete UTF-8 excerpts and original
sanitized size/digest; index or aggregate overflow fails without event selection.
Complete trace input is bounded at 8 MiB and validated before truncation; legacy
trace conversion is unsupported. The measured view defaults and `MiningResult`
contract are unchanged. This exporter performs no analyst/synthesis orchestration.

### Opt-in mining diagnostic

`crucible improve mining-diagnostic` is separate from measured experiments. It
runs three independent, sequential trial analysts and then one synthesizer; it
cannot propose patches, run candidate trials, grade benchmarks, publish, or push.
The final `MiningResult` contract is unchanged. Validated precise support remains
in the private `synthesis-report.json` sidecar beside `mining-result.json`.

Prepare only from a verified saved-development package containing three repeats
of one task, including a recorded failure. The first planned diagnostic uses all
three saved repeats of `pytest-dev__pytest-10051`: one fail and two passes. This
is a selected historical family, not a sample of the full development suite;
the eligible-corpus denominator is unavailable in this package. Historical trial
source and current executing worker/controller source are recorded separately.

Supply a strict `mining_contracts.MiningDiagnosticConfig` JSON with
`schema_version: 1`, absolute `repository` and `package_dir`, and a complete
`contracts.MiningDiagnosticManifest`. The manifest pins a fresh diagnostic UUID,
`kind: "mining-diagnostic"`, schema/protocol 2,
`authorization: "explicit-mining-diagnostic"`, the exact package/selection/source
identities, explicit model settings, immutable image digests/platform and current
clean committed executing source/controller/lock digests. Obtain the four content
policy digests with `mining_diagnostic.diagnostic_policy_digests` on the verified
package; the configuration schema is available from
`MiningDiagnosticConfig.model_json_schema()`. Do not copy an old experiment
manifest unchanged or place historical ledger paths in role input.

Allowances are fixed: each analyst gets 50,000 cumulative tokens, 10 requests,
20 tool calls, 300 active seconds and 600 worker wall seconds; synthesis gets
100,000 tokens, 15 requests, 30 tool calls, 600 active seconds and 900 wall seconds.
The group ceiling is 250,000 tokens, 45 requests, 1,500 active seconds, 2,700 wall
seconds and 16 MiB output, with zero trial starts. Analyst reports are capped at
16 KiB; worker artifact streams and the synthesis envelope at 1 MiB each. Unused
allocation is not transferred. All failed, correction and explicitly retried
attempts remain charged to their original slot.

Offline commands require no provider key and never start workers. Output roots
must be new, absolute, nonsymlink paths outside the input package and executing
source checkout:

```sh
crucible improve mining-diagnostic prepare \
  --config /absolute/private/mining-config.json --output /absolute/private/diagnostic
crucible improve mining-diagnostic status --root /absolute/private/diagnostic
crucible improve mining-diagnostic report --root /absolute/private/diagnostic \
  --output /absolute/new-report
```

Preparation copies verified positive inputs and an immutable runtime into its own
private storage. Analysts see only their assigned `trial/` and investigation
`source/`; synthesis sees the selected `trials/`, validated compact reports and
source. All evidence views are mounted read-only, checksum-checked after execution,
and have no command/edit tools. Successful bounded reads establish inspection
receipts; listing/searching and agreement among analysts do not verify a claim.
Initial role input contains only paths to the per-view JSONL record/hash catalogs,
not their full contents. Search those catalogs by record ID or exact source path,
then read the relevant original detail and source lines. Catalog reads are only
navigation; they cannot satisfy original-support citation checks. Reading every
catalog page can still exhaust the unchanged cumulative allowance.
Schema/citation checks establish identities, byte access and membership, not
causality or semantic correctness. No-action dispositions are completed mining,
not measured improvement.

A paid run is a separate, explicitly authorized action. Do not invoke the next
command as part of offline verification:

```sh
crucible improve mining-diagnostic continue --root /absolute/private/diagnostic \
  --authorize-paid-models
```

Only normal invalid output can receive one format-only correction per slot,
within its remaining allowance. Corrections have no tools or new investigation
and reuse the primary job's receipts. Exhaustion, infrastructure failure and
incomplete investigation stop the invocation; synthesis requires all three valid,
normally completed analyses. Missing output never becomes an insufficient-evidence
success.

Stop and recover are explicit controls. Recovery reconciles exact owned effects,
verifies frozen inputs/artifacts, revokes known credentials and recovers provable
counts/accounting without launching anything. Durable orphan output does not
become an accepted report. Unknown usage stays retained and blocks dispatch;
recovery never resets an allowance. A recovered failed slot needs an authorization
bound to its latest failed attempt before a separately authorized continuation:

```sh
crucible improve mining-diagnostic stop --root /absolute/private/diagnostic
crucible improve mining-diagnostic recover --root /absolute/private/diagnostic
crucible improve mining-diagnostic authorize-retry --root /absolute/private/diagnostic \
  --slot SLOT_UUID --failed-attempt ATTEMPT_UUID
crucible improve mining-diagnostic close --root /absolute/private/diagnostic
```

Retry authorization is single-use, creates no new allowance and does not dispatch.
Changed frozen inputs require a new identity. Close requires reconciled accounting
and no active/uncertain effects, retains inputs and outputs, and prevents further
continuation. Exit codes are 0 for successful controls/completed mining, 2 for
configuration/identity/operator gates, 3 for execution/budget/infrastructure blocks,
and 130 for interruption. A blocked status is not an automatic retry instruction.

Reports contain deterministic `report.md`, `metrics.json` and
`report-manifest.json`. They include both source identities, allocation/exposure,
all attempts, unavailable versus known-zero usage, evidence completeness and
mechanical validation counts. They exclude raw model/source/task text and precise
support citations; no dollar estimate is invented without a frozen price basis.
Any comparison with the former miner is exploratory: non-token limits changed
and model behavior is stochastic. Measured-loop integration remains deferred: a later integration
must bind the output/support to the same measured round, development view and
accepted source, preserving existing proposal, evaluation and publication gates.
Arbitrary diagnostic JSON is not measured evidence.

### Measured experiment configuration

`start.json` has exactly `schema_version: 1`, `manifest_file`, `repository`,
`registry_root`, and `protected_suite_root`; paths must be absolute. The strict
`improvement.contracts.ExperimentManifest` defines the separately supplied manifest.
New searches require manifest schema 2 and `worker_protocol_version: 2`; historical
schema-1 state remains readable but cannot acquire v2 search authority.
Every model, limit, aggregate spending budget, admitted case/evaluator identity,
source/controller/dependency digest, image digest/platform, command policy and suite
digest must be explicit. The private registry uses schema 1 with `pending_slots`
and `cases` mapping IDs to `case_manifest`, `admission_record`, and `retired` fields.
The suite directory contains a schema-1 `suite.json` with `test_ids` exactly
`["guidance", "trajectory", "budget", "workspace"]`, `timeout_seconds`, and
`output_bytes`. Preserve and hash the entire protected suite directory.

Start requires a clean, current `main`, matching loaded controller source, read-only
remote freshness/PR admission, and exclusive repository ownership. It freezes state
and prepares a retained `codex/improve/UUID` worktree; it makes no model requests.
For manual candidate evaluation, edit only the six frozen editable paths in that
worktree. In a new measured `search`, the controller packages the accepted
snapshot's failed development families and runs structured case diagnosis under
the frozen mining and experiment budgets. The round supports up to ten failed
families and records a checksummed grouped report. Only groups with a linked or
contributing diagnosis become leads for the proposer. Uncertain usage requires
reconciliation, and an incomplete mining role never dispatches again implicitly.
The isolated proposer receives those leads and the same verified development
view. It inspects evidence with `read_file_chunk`:
each UTF-8 page contains at most 8192 bytes and returns a byte `next_offset`
(`null` at EOF), including for single-line JSON traces. Follow continuation only
for relevant details, rather than loading every trace. Role `read_file`, search,
and file-list output are also capped at 8192 bytes. This changes role evidence
access, not the ordinary coding solver's tools or the export's existing byte caps.
The case diagnosis and proposal instructions are frozen with the controller
source. They distinguish harness improvements from benchmark solutions, require
evidence-backed hypotheses and honest uncertainty, and forbid benchmark-specific
shortcuts or weakening protected gates. The proposer must
leave actual scoped edits for controller evaluation; its claims are not proof.
Candidate checks must pass before paid trial dispatch. Both
baseline and candidate run three repeats for each development/selection-validation
case, using the same isolated path and independent protected grading. Worker success
claims never determine correctness. Explicit repeated evaluation may reuse only
complete, compatible, artifact-verified observations in this experiment.

A case is one frozen task; each case has repeat indices 0, 1 and 2. Promotion requires
complete evidence for every development and selection-validation case, no decrease
in any case's pass count, and a strict gain on at least one development case. Two
rejections still leave the third proposal opportunity. Invalid or unchanged patches
consume a round.
Infrastructure errors remain inconclusive and never become behavioral rejections.
Accepted trials become the next baseline with their original identities intact.

`finalize` persists an immutable seal before exposing any final-test outcome. It
makes no model calls. Search, roles and promotion cannot resume after sealing.
`final-evaluate` explicitly measures initial and selected source with three trials
per final case under the frozen protocol. Identical source uses three original
trials shared by both versions. A final regression is reported without reopening
search or rolling back the selected commit.

`report` writes deterministic Markdown and metrics JSON; incomplete measurement or
usage is prominently inconclusive. Trial success and task success (at least two of
three trials) have separate denominators. Unknown costs, provider cache tokens,
setup timing and licenses are marked unavailable. Reports contain no raw logs,
reference/test source or private paths. Publishing final case identities retires
their unseen status for later experiments.

Publication consumes the frozen exported bundle and performs no model or grading
work. It stages only `reports/self-improvement/EXPERIMENT_UUID/` in an owned detached
export worktree, records the evaluated code commit separately, and preserves the
main and evaluated checkouts. Durable intent and exact remote-head/PR ownership
checks reconcile crashes after push or PR creation. It uses a normal non-force
push and the `crucible-improvement` label; unrelated remote changes block recovery.
Without an accepted patch, local reports remain valid and remote report-only
publication additionally requires `--report-only`, using
`codex/improve-report/EXPERIMENT_UUID`. Merging and restarting remain operator actions.

Interactive command approval requires terminal input and pauses the worker before
waiting. `preauthorized-disposable` mode additionally requires the start flag
`--authorize-disposable-commands`. This authorization covers bounded commands in the
admitted task environment only. No mode permits command network access or arbitrary
host paths. Worker/relay images must already exist at their pinned digests; the
runtime never builds or pulls images. The internal Docker bridge must support and
verify isolated gateway mode. Provider credentials remain in the host broker.

Stop/signals retain interruption evidence and reconcile exact owned effects. Resume
checks frozen inputs and ownership, archives controller-checkpointed interrupted
candidate edits, restores the accepted baseline, and returns ready without dispatch.
Unexpected edits are preserved and block restoration. Unfinished/uncertain spending
blocks resume; quotas are never reset. Close stops owned effects and releases locks
while retaining worktrees, branches, artifacts and spending records. Recovery never
silently repeats a trial. After explicit resume, `search` or `final-evaluate` must
be invoked separately. A failed trial may be superseded only under explicit
compatible recovery; both generations remain recorded and budgets stay unchanged.
An interrupted proposal consumes its original round. Exit codes are 0 for successful operations (including a
completed correctness failure), 2 for invalid/conflicting state, 3 for infrastructure
or recovery errors, and 130 for interruption.

Current verification uses temporary Git/SQLite and scripted Docker/model effects;
these are plumbing checks, not real isolation or improvement evidence. Before any
paid comparison, separately authorize and perform a tiny real Docker boundary proof,
then one explicit retired-calibration baseline/candidate comparison with all outcomes
retained. Image preparation, complete corpus admission (including the pending
replacement), explicit budget approval, and a fresh post-refactor baseline remain
operator gates. Do not freeze the incomplete corpus or reuse older host calibration
as an isolated baseline. No real experiment is launched by the test suite by default.

### One-shot isolated calibration

`crucible benchmark isolated-trial --config /absolute/config.json --output
/absolute/new-output` runs one retired calibration case, or one development-split
case, through the same Docker supervisor, scoped host model/command broker and
official grader as experiments. Selection-validation and final-test cases are
refused. It does not admit a measured suite, run mining/search, or publish anything.

The config is `IsolatedCalibrationConfig`: `manifest`, `repository`, and a separate
private `data_dir`. Its `CalibrationManifest` has kind `isolated-calibration`,
schema version 1, worker protocol 2, authorization `one-isolated-calibration`, and
interactive approval mode. It freezes current clean source/controller/lock hashes,
cached worker/relay image digests/platform, model, trial limits, command policy,
aggregate budget, calibration case/admission paths and digests, and a unique trial
ID. It contains no development/validation/final split entries or role limits.

Prepare images and prove real relay/command isolation before authorizing paid use.
Commands wait for an explicit `approve` on terminal stdin; other input or EOF denies.
No automatic retry or resume exists. Failed identities and quota/effect evidence
remain in the calibration-only SQLite ledger. A completed or budget-stopped worker
can be graded only after confirmed cleanup; infrastructure failures are not passes.
The existing `benchmark trial` command remains the older host-only calibration.
