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
