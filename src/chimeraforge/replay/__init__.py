"""Offline serving simulations from explicit local traces."""

from ._input import ReplayError
from .pair import replay_pair
from .budget import replay_draft_budget
from .acceptance import replay_acceptance
from .tenants import replay_tenants
from .batching import replay_batching
from .cache import replay_prefix_cache
from .pages import replay_prefix_pages
from .pools import replay_pools
from .queue import replay_queue
from .residency import replay_residency, stored_adapter

__all__ = [
    "ReplayError",
    "replay_pair",
    "replay_draft_budget",
    "replay_acceptance",
    "replay_tenants",
    "replay_batching",
    "replay_pools",
    "replay_prefix_cache",
    "replay_prefix_pages",
    "replay_queue",
    "replay_residency",
    "stored_adapter",
]
