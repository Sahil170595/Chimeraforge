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
