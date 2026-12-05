"""Offline inspection of portable weight-space artifacts."""

from .adapter import AdapterAdmission, admit_adapter
from .footprint import Footprint, estimate_footprint
from .manifest import ManifestError, VerifiedBundle, verify_bundle

from .planning import plan_weights, replay_weight_plan
from .recipient import RecipientPrediction, verify_recipient
from .staging import StagedBundle, current_bundle, stage_bundle
from .serving import export_recipient_compose, load_recipient, serve_recipient

from .store import add_variant, restore_variant, store_inventory

from .profile import profile_recipient

from .ranking import rank_variants

__all__ = [
    "rank_variants",
    "profile_recipient",
    "add_variant",
    "restore_variant",
    "store_inventory",
    "export_recipient_compose",
    "load_recipient",
    "serve_recipient",
    "plan_weights",
    "replay_weight_plan",
    "RecipientPrediction",
    "verify_recipient",
    "StagedBundle",
    "current_bundle",
    "stage_bundle",
    "AdapterAdmission",
    "admit_adapter",
    "Footprint",
    "estimate_footprint",
    "ManifestError",
    "VerifiedBundle",
    "verify_bundle",
]
