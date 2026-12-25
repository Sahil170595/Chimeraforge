# Offline serving replay

Use simulation to compare the same trace under different serving decisions. The
input is a local JSON file or a Python dictionary. Each command emits JSON and
each corresponding function returns the same dictionary. Reports include a
SHA-256 digest of the validated input, serialized with sorted keys and compact
JSON. Results describe the declared policy and units. They exclude allocator
metadata, model weights, device buffers and backend-specific behavior unless
explicitly priced in the input.

Files must be regular UTF-8 JSON files up to 16 MiB with unique keys. Python
callers can supply an equivalent dictionary. A trace has 1–100,000 events and
at most 1,000,000 token IDs. Use nonnegative integers through 2^63−1 for IDs
of tokens, times and sizes. Capacity units and per-token sizes must be positive
where required. Names are nonblank strings with at most 256 characters.
Unexpected fields, malformed lifetimes and ambiguous values raise
`chimeraforge.replay.ReplayError` or exit 1 with a JSON error in the CLI.

## Concurrent prefix pages

```sh
chimeraforge replay prefix-pages examples/replay/prefix-pages.json
```

```python
from chimeraforge.replay import replay_prefix_pages

result = replay_prefix_pages("examples/replay/prefix-pages.json")
print(result["peak_bytes"], result["peak_private_bytes"])  # 128 224
```

The [worked example](../examples/replay/prefix-pages.json) specifies a uniform
`page_tokens` and `bytes_per_token` across all requests. Supply the KV bytes
per token summed over layers and heads for the device or placement being
budgeted. Each page costs their product. Distinct KV layouts need separate replays.

Events are ordered by nondecreasing `at_ms`. Equal timestamps execute in input
order. Every event has an `id` and an `op`.

* `start` declares the token IDs in `tokens`, the exact `model` revision,
  `adapter` identity (or null for the base), and a `namespace` for the remaining
  cache context. Give different namespaces to different tokenizers, attention
  configurations, salts, tenants or placements that must remain isolated.
* `append` adds a nonempty `tokens` array to a live request.
* `release` drops the request's references. The ID may then be reused.
  Unreleased requests are still present in `final_pages` at the trace cutoff.

Each complete page shares storage only with an identical complete prefix in
the same namespace, model and adapter. Incomplete pages are private even when
their tokens match. A page disappears when the last referencing request exits.
The simulation measures occupancy after each atomic event. It assumes instant
coalescing when a private tail fills and excludes transient copies.

In the example, two identical three-token requests each need one full page and
a private tail, for three physical pages. At the fourth event both tails have
filled identically and only two full pages remain. Request C shares the first
page, adds a different second page and has one private tail. Live pages peak at
four, versus seven with all-private allocation. The timeline reports
`saved_pages` against that simultaneous private count. `peak_event` is the first
zero-based event index attaining the physical peak. Private and shared peaks
can occur at different times.

## Persistent prefix cache

```sh
chimeraforge replay prefix-cache examples/replay/prefix-cache.json
```

```python
from chimeraforge.replay import replay_prefix_cache

report = replay_prefix_cache("examples/replay/prefix-cache.json")
print(report["best_capacity_pages"])  # 3
```

Use [ordered prompts](../examples/replay/prefix-cache.json) with the same
scope and KV units as above. Each request completes before the next lookup.
Set `policy` to `lru` and provide 1–64 distinct nonnegative `capacities_pages`.
Each capacity starts empty. A zero-page cache bypasses storage and has no
evictions. Each request hits only the longest contiguous sequence of complete
prefix pages present at arrival. An orphaned suffix cannot skip an expired
parent. Then touch or insert all complete pages in prompt order, evicting
the least recently used page when full. The unfinished tail always recomputes.

`page_hit_rate` uses complete pages as its denominator (null when none exist).
`token_hit_rate` counts all input tokens in the denominator. A
`full_prefix_hits` request has at least one complete page and hits all complete
pages. Supply an integer `recompute_ns_per_token` to price every recomputed
token at the same rate, or null to leave the cost unknown. This estimate
excludes lookup overhead, batching, decode work and concurrent live KV bytes.

In the example, two pages save eight of 19 tokens. Three pages let the
divergent branch coexist with the first prompt's second page and save ten
tokens. Four pages give no further benefit. The report selects the smallest
**tested** capacity with the fewest recomputed tokens (three pages, 96 bytes).
Use representative traffic to decide whether that saving justifies the bytes.

## Joint KV and adapter pools

```sh
chimeraforge replay pools examples/replay/pools.json
```

```python
from chimeraforge.replay import replay_pools

report = replay_pools("examples/replay/pools.json")
print(report["timeline"][1]["id"], report["timeline"][1]["reason"])
# B adapter_fragmentation
```

Use the same live prefix events with a positive `kv_pages` limit and a
separate fixed pool of `adapter_slots`. Each slot has positive `max_rank`
and `bytes`. Set `slot_policy` to `best_fit`. For each (model, adapter) pair
in `adapters`, provide a positive rank and tensor byte count. An
[`admit_adapter`](../src/chimeraforge/weightspace/adapter.py) result's
`replay_requirement()` returns one such entry. Copy its model and adapter
identities to the matching events. This preserves the base and adapter
digests and distinguishes configurations using the same tensors.

On a start, share an active slot for the same pair even across KV namespaces.
Use null for a base-only request. Otherwise reserve the smallest free slot
that fits both rank and bytes, breaking ties by lower maximum rank and then
input index. Release it at the last reference. At most 16 million slot
comparisons are allowed per replay. KV pages and slots cannot borrow from
one another. `reserved_bytes` is the sum of both pool capacities.

* Check slots first. `adapter_capacity` means insufficient free slot bytes.
  `adapter_fragmentation` means enough aggregate bytes but no compatible
  single slot. Occupied slot padding counts as `adapter_waste_bytes`.
* Check KV next. At `kv_capacity`, reject a new request atomically or abort
  a growing one and release all its references. Later events for a failed
  request remain validated but are skipped through its release. `admitted`
  counts successful starts, including any later aborted. `kv_waste_bytes`
  counts unused space in live private tails.
* Each row reports the slot used by the operation (including the slot just
  released) and pool occupancy after it. Rejected starts have no slot.

In [the example](../examples/replay/pools.json), A exactly fills the
128-byte rank-eight slot. B needs another such slot while only two rank-four
64-byte slots are free. C and D can share one slot and one complete page.
D's growth would exceed the three-page limit, so it aborts. After A
leaves, C can grow and has 16 bytes of unused KV and 32 bytes of slot padding.

## Adapter residency across requests

```sh
chimeraforge replay residency examples/replay/residency.json
```

```python
from chimeraforge.replay import replay_residency

result = replay_residency("examples/replay/residency.json")
print([budget["best_pins"] for budget in result["budgets"]])  # [['hot'], []]
```

In the [worked trace](../examples/replay/residency.json), the hot adapter
alternates with a second adapter that has a short burst of consecutive uses.
With four persistent bytes, LRU reads 44 bytes. Pinning the hot adapter
reads 31, even charging for the initial preload. Eight bytes fit both and
LRU reads only 17. Four model switches occur. This simulation keeps the
adapter pool across base changes and excludes base loading and execution.

Each `variant` references a unique ID in `variants`. Use immutable identities
and scope IDs by tenant where sharing is forbidden. Supply its model, resident
`tensor_bytes`, `cold_transfer_bytes` and a measured per-load `transfer_ns`
or null. To populate one row from a verified local store, call
`chimeraforge.replay.stored_adapter(store, manifest_sha256, admission, transfer_ns=None)`.
Pass an `admit_adapter` result. The helper rehashes the store, requires the
stored variant to contain the admitted base, adapter and configuration
objects, and prices a cold read of the adapter and configuration only.
Every load with missing time increments `unpriced_loads` and makes the total
`transfer_ns` null. The partial sum remains in `known_transfer_ns`.

For each distinct nonnegative budget in `budgets_bytes`, the first policy
is unpinned LRU. Optionally test distinct nonempty sets of variant IDs
in `pin_sets` (use an empty list for LRU alone). All pins load up front.
Oversized pin sets are marked infeasible. Demand misses use the remaining
space, evicting in LRU order until the adapter fits. If even an empty
unpinned region is too small, serve the request using a separate transient
staging buffer and leave the cache untouched. The declared `staging_bytes`
must fit any single adapter and is additional to each persistent budget.
`tenant_misses` excludes preloads, while `loads` and `read_bytes` include them.

The selected feasible policy minimizes total cold read bytes. Ties favor
fewer loads, then fewer pins, then sorted pin IDs in lexicographical order.
This choice does not optimize latency. At most 256 budget-policy pairs and
250,000 combined requests and preloads are allowed, counting every pair.

## First-come, first-served queue

```sh
chimeraforge replay queue examples/replay/queue.json
```

```python
from chimeraforge.replay import replay_queue

result = replay_queue("examples/replay/queue.json")
print(result["completed"], result["cancelled"], result["rejected"])  # 5 2 1
```

Set `workers` to the positive number of independent concurrent requests
and `max_waiting` to the number of **additional** waiting slots. Zero
waiting slots rejects arrivals when all workers are occupied. Give every
request a unique `id`, nondecreasing `arrival_ms`, a positive `service_ms`
sample measured without queueing and an absolute `cancel_ms` at or after
arrival (or null). Use integer milliseconds on one clock. This offline
baseline treats samples as fixed under concurrency. It excludes batching,
preemption, contention, cancellation overhead and backend execution.

At each timestamp, finish active work first and cancel any remaining
requests due for cancellation. Dispatch queued work in arrival order
before taking new arrivals. Ties within each phase use input order. A
request cancelled exactly on arrival takes no worker or waiting slot.
Cancelling a running request frees its worker immediately. A later
cancellation has no effect on a completed or rejected request.

The [example](../examples/replay/queue.json) starts A and B at 0, queues
C and D, and rejects E. At 2, C cancels and F can join the queue. B finishes
at 3, so D starts ahead of the new arrival G. F starts at 5 and cancels
at 6, which lets G start. D and G finish at 7 and 8. The workers then sit
idle until H arrives at 12 and finishes at 15.

The timeline lists all starts and terminal events. The request table stays
in trace order. `end_ms` includes every outcome. Only completions have
`finish_ms` and `latency_ms`, measured from arrival through queue and
service. `wait_ms` runs to the start or a queued cancellation. It is null
for a rejection. D waits three milliseconds and spends four in service,
so its latency is seven milliseconds.

## Continuous batching

```sh
chimeraforge replay batching examples/replay/batching.json
```

```python
from chimeraforge.replay import replay_batching

policies = replay_batching("examples/replay/batching.json")
print([r["ttft_ms"] for r in policies["chunked_prefill"]["requests"]])  # [20, 9, 16]
```

Use distinct request IDs in nondecreasing `arrival_ms` order. Give each
a positive `prompt_tokens` count and total requested `output_tokens`.
The final prefill step emits the first output at iteration end. Each
additional output needs a separate decode iteration for that request.
Total prompt tokens plus additional outputs must fit 100,000 per replay
policy. The clock jumps over idle gaps.

Set a positive `token_budget` for all prefill and decode tokens in a step.
Supply a positive `chunk_tokens` at most that budget. Each service curve
row gives the positive integer `duration_ms` for exactly one combination
of total prefill and decode tokens. Supply measured times for the same
model, hardware and load conditions. Missing shapes stop the comparison.
The model treats all requests in a step as finishing their work together.
It excludes variation with context length or cache state within a shape.

* `fcfs` fills each step from the prompt queue first. An unfinished prompt
  stays at the front. Even newer prompts take priority over older decodes.
  Long bursts can therefore delay tokens after the first.
* `chunked_prefill` prioritizes decode. Use spare budget for at most one
  chunk per waiting prompt. Rotate unfinished prompts to the back.
* Each decoder contributes at most one token per step. Untouched decoders
  remain ahead of those just served. Newly completed prefills join last,
  in allocation order. Arrivals during a step wait until its end. Simultaneous
  arrivals enter in trace order after existing queue rotations.

In the [synthetic example](../examples/replay/batching.json), the second
prompt gets its first token at 9 ms with chunking, versus 18 ms with FCFS.
The first prompt pays for that improvement, waiting 20 ms instead of 18.
Request C arrives during the first iteration. Its `ttft_ms` is measured
from that arrival, including time spent waiting to join a step. `finish_ms`
is absolute and `latency_ms` is relative to arrival.

## Tenant admission

```sh
chimeraforge replay tenants examples/replay/tenants.json
```

```python
from chimeraforge.replay import replay_tenants

result = replay_tenants("examples/replay/tenants.json")
print(result["weighted_fair"]["dispatch_order"])  # ['b1', 'b2', 'a1', 'b3']
```

Provide positive `workers` and a positive observation horizon `until_ms`.
Declare each tenant's unique `id`, integer `weight` from 1 to 1,024 and
nonnegative `min_completed` target. Requests use the queue simulator's
unique IDs, ordered arrival times and positive service samples. Add the
`tenant` and absolute `deadline_ms` at or after arrival. All requests
must arrive before the horizon. This comparison uses unbounded waiting
space and no cancellations, preemption or work sharing.

At each boundary free completed workers, enqueue all arrivals, then dispatch.
FIFO follows input order. Weighted admission assigns each arrival an exact
virtual finish value. Start with the greater of its tenant's previous value
and the last value dispatched globally (both initially zero), then add
service milliseconds divided by weight. Prefer lower values and break ties
by input order. Keep the virtual clock across idle periods. This policy
uses supplied job sizes, so inaccurate service estimates can change order.

Minimum completions and deadlines are evaluation targets. Neither controls
priority. Count a finish exactly at the horizon and allow no new starts there.
Service includes partial work through the horizon, summed across workers.
An unfinished job with a deadline at or before the horizon has missed it.
Later deadlines on unfinished jobs are pending, with `deadline_missed` null.
Completed jobs are on time if they finish at or before their deadline.

In the [saturated example](../examples/replay/tenants.json), FIFO finishes
only A's four requests. Weighting gives A one completion and B three. B's
three deadline misses disappear, but both schedules leave C completely
unserved. The tenant table includes C and its unmet minimum.

## Acceptance by draft position

```sh
chimeraforge replay acceptance examples/replay/acceptance.json
chimeraforge replay acceptance examples/speculation/steps.json
```

```python
from chimeraforge.replay import replay_acceptance

stats = replay_acceptance("examples/speculation/steps.json")
print([r["accepted"] for r in stats["positions"]])  # [4, 3, 1, 1]
```

In [steps/v1](../examples/speculation/steps.json), each record specifies the
number of proposed tokens (1–1,024) and the length of the matching prefix
(0 through proposed). Exclude corrections and bonus tokens. At position
`i` starting at one, survival is the fraction of drafts accepting at least
`i` tokens **among those proposing at least that many**. Short drafts leave
later denominators. These are observed prefix fractions, not conditional
next-token probabilities.

The [vllm/0.11.2 example](../examples/replay/acceptance.json) uses exactly two
ordered snapshots in `records`. Each contains a Unix timestamp `at_ms` and
the native Prometheus sample names, labels and values for draft count,
draft tokens, accepted tokens and accepted tokens per zero-based position.
Include both `_total` and `_created` samples for one model and engine.
Only full-depth windows identify the per-position denominators from these
counters. If the difference in draft tokens differs from the draft count
difference times depth, supply the raw steps. Negative deltas, changed
creation times, mixed labels and inconsistent totals fail. Counters that
reset and recover with identical creation metadata cannot be distinguished.

### Reproduce the counter capture

Captured 2026-12-25 using the
[pinned vLLM counter implementation](https://github.com/vllm-project/vllm/blob/275de34170654274616082721348b7edd9741d32/vllm/v1/spec_decode/metrics.py)
and its [model and engine labels](https://github.com/vllm-project/vllm/blob/275de34170654274616082721348b7edd9741d32/vllm/v1/metrics/loggers.py).
Download that revision's raw `metrics.py` and run from the repository root.

```sh
uv run --no-project --python 3.11 --with prometheus-client==0.23.1 python scripts/capture_vllm_acceptance.py /path/to/metrics.py
```

The generator checks the source SHA-256 and loads the original counter
classes without initializing an inference engine. It records one warmup
draft before the window and the five synthetic steps inside it. Repeated
captures have fresh timestamps. The count deltas stay the same, measuring
the counter interface only. No inference or throughput claim follows.

## Draft depth under a memory budget

```sh
chimeraforge replay draft-budget examples/replay/draft-budget.json
```

```python
from chimeraforge.replay import replay_draft_budget

choice = replay_draft_budget("examples/replay/draft-budget.json")
print(choice["best_depth"])  # 2
```

Provide the `target` and `draft` identifiers, resident `target_bytes`,
incremental `draft_bytes` and the total `available_bytes` for this pair.
Embed the preceding acceptance input as an object in `acceptance`. Use the
same actual pair, tokenizer, traffic and hardware conditions for all samples.
The draft label and raw-step target label are caller declarations. For
vLLM input, `target` must equal the `model_name` alias across both
snapshots. An alias cannot establish which checkpoint was loaded. The
report records each label's source and binds the input and the acceptance
sample by SHA-256.

Supply consecutive depths 0 through K in `costs`. At each depth, measure
the full serial draft cost `draft_ns` and target cost `verify_ns` per
cycle. At depth zero, set draft cost to zero and use a single ordinary
target step. Supply peak additional `scratch_bytes` including KV, temporary
buffers and runtime overhead at each depth. The target stays resident.
Positive depths also require the draft. The memory test assumes one
common pool, with shared allocations counted just once.

Every observed draft must propose at least K tokens. Truncate its matched
prefix to each depth and add one target correction or bonus token. For
N observations, `emitted_tokens` is N plus the sum of accepted position
counts through that depth. `expected_tokens` divides this by N. The
estimated nanoseconds per emitted token equal total cycle time divided
by expected tokens. This assumes unchanged prefix behavior under
truncation, no stops or end effects and no overlap between stages.

Choose the feasible depth with the lowest exact cost ratio, breaking ties
toward smaller depth. A null result means no tested depth fits. The
[synthetic example](../examples/replay/draft-budget.json) emits 12 tokens
over five cycles at depth two, about 58.33 ns per token. Depth four emits
14 but costs 75 ns per token. Cutting the budget to 920 bytes leaves
only target-only decoding feasible.

## CPU pair benchmark

```sh
python -m pip install "chimeraforge[weightspace]"
chimeraforge replay pair examples/replay/pair.json
```

```python
from chimeraforge.replay import replay_pair

report = replay_pair("examples/replay/pair.json")
print(report["greedy_agreement"], report["accepted"], report["proposed"])  # True 14 19
print(report["timing"]["speedup"])  # Measured on this host
```

The [reference pair](../examples/replay/pair.json) contains two trained
finite-context neural language models and six prompts. No model server,
download or GPU is involved. Reproduce the checkpoints from the synthetic
training corpus and fixed seeds in [the training script](../scripts/train_replay_pair.py).
The fixture was generated on 2026-12-25 with CPython 3.11 and NumPy 2.4.6.

```sh
uv run --no-project --python 3.11 --with numpy==2.4.6 python scripts/train_replay_pair.py
```

The script trains a three-token, 12-hidden-unit target and a one-token,
four-hidden-unit draft with full-batch cross-entropy gradients. The corpus
makes the next action depend on both color and animal. The draft sees only
the animal. For example, after “blue fox” it proposes “runs” where the
target predicts “sleeps”. The disagreement exercises correction. The final
output tokens must still agree with target-only decoding.

### Using your own checkpoints

Put `target` and `draft` in the trace as separate objects, each containing a
`model` and `sha256` of that model. The checksum covers the original JSON
values including the tokenizer. Use the following calculation before shipping
your weights. This verifies file contents against the supplied digest. Obtain
the expected digest separately when establishing trust.

```python
import hashlib
import json

def checkpoint(model):
    raw = json.dumps(model, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return {"sha256": hashlib.sha256(raw.encode()).hexdigest(), "model": model}
```

The supported model format is `tiny-mlp/v1`. Specify these fields exactly.

| Field | Value |
| --- | --- |
| `format` | `tiny-mlp/v1` |
| `tokenizer` | Ordered `tokens` list of 3–256 unique labels plus distinct in-range `bos_id` and `eos_id` |
| `input` | Nested array with shape [context, vocabulary, hidden] |
| `bias` | Hidden bias vector |
| `output` | Nested array with shape [hidden, vocabulary] |
| `output_bias` | Vocabulary bias vector |

Both tokenizers must be identical. Contexts may differ (1–64 tokens),
as may hidden widths (1–128 units). Parameters are finite JSON numbers
of magnitude at most 1,000,000 loaded as float64. For each next-token
prediction, take the context suffix and pad on the left with BOS. Sum one
input vector per position, add the hidden bias and apply tanh. Multiply by
the output matrix and add the vocabulary bias. Exclude BOS and choose the
lowest ID among equal maximum scores.

Supply `prompts` with unique `id` values and nonempty `tokens` arrays of
ordinary token IDs, excluding BOS and EOS. Use `depth` from 1 to 32,
`max_new_tokens` from 1 to 512 and `repeats` from 1 to 50. A depth chosen
by `draft-budget` is one candidate to benchmark. Reduce the workload if
the conservative bound exceeds 250,000 next-token evaluations or 100
million hidden operations. The bound assumes a new speculative cycle
per output token, including one untimed warmup for each mode. Each
next-token evaluation counts hidden width times context plus hidden
width times vocabulary.

### Reading the measurement

The draft proposes up to the selected depth or remaining output limit,
stopping at EOS. The target scores the proposed prefixes in one CPU batch.
Accept the longest matching prefix. On mismatch emit the target correction.
If all agree, add one target bonus when space remains. Generation stops on
EOS (included in the output) or the token cap. Compare **every** emitted
token against an independent target-only greedy loop. Check
`greedy_agreement` before interpreting performance. The embedded
`acceptance` report counts proposals once per workload, excluding target
corrections and bonuses. The two tensor byte totals exclude scratch,
Python objects and runtime memory.

Each nanosecond sample times the complete prompt population in order,
including token generation and step recording. The clock excludes loading
and validation. Alternate which mode goes first after warmup. Inspect raw
samples and nearest-rank p50 and p95. Speedup divides target-only p50 by
speculative p50, so values below one report a slowdown. Results describe
this CPU, NumPy runtime and workload only. The tiny fixture checks the
algorithm and can be slower with a draft. It cannot predict performance
of larger models or GPU kernels.
