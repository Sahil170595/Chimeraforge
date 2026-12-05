"""Offline weight-space artifact commands."""

from __future__ import annotations

import json
from pathlib import Path

import typer

from chimeraforge.weightspace import (
    ManifestError,
    admit_adapter as check_adapter,
    estimate_footprint,
    verify_bundle,
)

from chimeraforge.weightspace import stage_bundle, verify_recipient as predict_recipient

weightspace_app = typer.Typer(help="Inspect local weight-space artifacts.", no_args_is_help=True)


def local_plan(ctx, manifest, capacity, materialized, overhead, save):
    from chimeraforge.weightspace import plan_weights

    permitted = {
        "weight_manifest",
        "capacity_bytes",
        "materialized",
        "overhead_bound_bytes",
        "save",
        "output_json",
    }
    try:
        if manifest is None or capacity is None:
            raise ManifestError("provide --weight-manifest and --capacity-bytes together")
        for key in ctx.params:
            if (
                key not in permitted
                and getattr(ctx.get_parameter_source(key), "name", "") == "COMMANDLINE"
            ):
                raise ManifestError(f"{key} does not apply to a fixed local weight plan")
        result = plan_weights(
            manifest,
            capacity_bytes=capacity,
            materialized=materialized,
            overhead_bound_bytes=overhead,
        )
        body = json.dumps(result, indent=2)
        if save is not None:
            # A new file also prevents accidentally overwriting a model, manifest or companion.
            with Path(save).open("x", encoding="utf-8") as stream:
                stream.write(body + "\n")
    except (OSError, ManifestError) as exc:
        typer.echo(json.dumps({"error": str(exc)}))
        raise typer.Exit(1) from exc
    typer.echo(body)


@weightspace_app.command("replay-plan")
def replay_plan(
    saved: Path, manifest: Path, materialized: Path | None = typer.Option(None)
) -> None:
    """Recompute a saved fixed-weight plan offline using the exact local artifacts."""
    from chimeraforge.weightspace import replay_weight_plan

    try:
        result = replay_weight_plan(saved, manifest, materialized=materialized)
    except ManifestError as exc:
        typer.echo(json.dumps({"error": str(exc)}))
        raise typer.Exit(1) from exc
    typer.echo(json.dumps(result))


@weightspace_app.command()
def verify(
    manifest: Path = typer.Argument(...),
    root: Path | None = typer.Option(None, help="Directory containing the declared files."),
    expected_sha256: str | None = typer.Option(None, help="Externally supplied manifest SHA-256."),
) -> None:
    """Verify every declared file's size and SHA-256 offline and emit a JSON receipt."""
    try:
        result = verify_bundle(manifest, root, expected_sha256=expected_sha256)
    except ManifestError as exc:
        typer.echo(json.dumps({"status": "invalid", "error": str(exc)}))
        raise typer.Exit(1) from exc
    typer.echo(json.dumps(result.to_dict()))


@weightspace_app.command()
def footprint(
    manifest: Path = typer.Argument(...),
    root: Path | None = typer.Option(None),
    expected_sha256: str | None = typer.Option(None),
    cached_sha256: list[str] | None = typer.Option(
        None, help="Already-held content digest. Repeat for multiple files."
    ),
) -> None:
    """Estimate transfer, storage, and declared materialization sizes in bytes."""
    try:
        result = estimate_footprint(
            manifest, root, expected_sha256=expected_sha256, cached_sha256=cached_sha256 or ()
        )
    except ManifestError as exc:
        typer.echo(json.dumps({"status": "invalid", "error": str(exc)}))
        raise typer.Exit(1) from exc
    typer.echo(json.dumps(result.to_dict()))


@weightspace_app.command()
def admit_adapter(
    base: Path,
    adapter_dir: Path,
    base_repo: str = typer.Option(...),
    base_revision: str = typer.Option(...),
    base_sha256: str = typer.Option(...),
) -> None:
    """Admit a standard linear LoRA pair against immutable local base weights."""
    try:
        result = check_adapter(
            base,
            adapter_dir,
            base_repo=base_repo,
            base_revision=base_revision,
            base_sha256=base_sha256,
        )
    except ManifestError as exc:
        typer.echo(json.dumps({"status": "invalid", "error": str(exc)}))
        raise typer.Exit(1) from exc
    typer.echo(json.dumps(result.to_dict()))


def _store_result(operation, *args, **kwargs):
    try:
        result = operation(*args, **kwargs)
    except ManifestError as exc:
        typer.echo(json.dumps({"error": str(exc)}))
        raise typer.Exit(1) from exc
    if isinstance(result, Path):
        result = {
            "manifest": str(result),
            "manifest_sha256": verify_bundle(result).manifest_sha256,
            "source_manifest_sha256": args[1],
        }
    typer.echo(json.dumps(result))


@weightspace_app.command("rank")
def rank(spec: Path) -> None:
    """Rank verified variants against explicit memory, startup and task constraints."""
    from chimeraforge.weightspace import rank_variants

    _store_result(rank_variants, spec)


@weightspace_app.command("profile")
def profile(
    manifest: Path,
    text: str = typer.Option(...),
    cold_runs: int = typer.Option(3),
    warm_calls: int = typer.Option(3),
    expected_sha256: str | None = typer.Option(None),
    event_log: Path | None = typer.Option(None),
) -> None:
    """Measure staging, loading, cold and steady inference and process peak RSS."""
    from chimeraforge.weightspace import profile_recipient

    _store_result(
        profile_recipient,
        manifest,
        text,
        cold_runs=cold_runs,
        warm_calls=warm_calls,
        expected_sha256=expected_sha256,
        event_log=event_log,
    )


@weightspace_app.command("store-add")
def store_add(
    manifest: Path, store: Path, expected_sha256: str | None = typer.Option(None)
) -> None:
    """Add a verified deployment closure and report newly stored bytes."""
    from chimeraforge.weightspace import add_variant

    _store_result(add_variant, store, manifest, expected_sha256=expected_sha256)


@weightspace_app.command("store-inventory")
def inventory(store: Path) -> None:
    """Rehash objects and report shared components and cold byte totals."""
    from chimeraforge.weightspace import store_inventory

    _store_result(store_inventory, store)


@weightspace_app.command("store-restore")
def restore(store: Path, manifest_sha256: str, destination: Path) -> None:
    """Restore the verified files for one variant without its original source."""
    from chimeraforge.weightspace import restore_variant

    _store_result(restore_variant, store, manifest_sha256, destination)


@weightspace_app.command("export-compose")
def export_compose(
    manifest: Path,
    destination: Path,
    image: str = typer.Option(...),
    port: int = typer.Option(8080),
    expected_sha256: str | None = typer.Option(None),
) -> None:
    """Export the pinned CPU recipient as a runnable Compose service."""
    from chimeraforge.weightspace import export_recipient_compose

    try:
        result = export_recipient_compose(
            manifest, destination, image=image, port=port, expected_sha256=expected_sha256
        )
    except ManifestError as exc:
        typer.echo(json.dumps({"error": str(exc)}))
        raise typer.Exit(1) from exc
    typer.echo(json.dumps(result))


@weightspace_app.command()
def serve(
    manifest: Path,
    expected_sha256: str = typer.Option(...),
    host: str = typer.Option("127.0.0.1"),
    port: int = typer.Option(8080),
) -> None:
    """Load one staged generation, then serve CPU predictions over HTTP."""
    from chimeraforge.weightspace import serve_recipient

    try:
        serve_recipient(manifest, expected_sha256=expected_sha256, host=host, port=port)
    except ManifestError as exc:
        typer.echo(json.dumps({"error": str(exc)}))
        raise typer.Exit(1) from exc


@weightspace_app.command()
def stage(
    manifest: Path,
    destination: Path,
    root: Path | None = typer.Option(None),
    expected_sha256: str | None = typer.Option(None),
) -> None:
    """Stage the local runtime closure and atomically select the verified generation."""
    try:
        result = stage_bundle(manifest, destination, root, expected_sha256=expected_sha256)
    except ManifestError as exc:
        typer.echo(json.dumps({"status": "invalid", "error": str(exc)}))
        raise typer.Exit(1) from exc
    typer.echo(json.dumps(result.to_dict()))


@weightspace_app.command()
def verify_recipient(
    manifest: Path,
    text: str = typer.Option(...),
    root: Path | None = typer.Option(None),
    expected_sha256: str | None = typer.Option(None),
) -> None:
    """Run a standalone linear recipient on raw text in a fresh CPU worker."""
    try:
        result = predict_recipient(manifest, text, root, expected_sha256=expected_sha256)
    except ManifestError as exc:
        typer.echo(json.dumps({"status": "invalid", "error": str(exc)}))
        raise typer.Exit(1) from exc
    typer.echo(json.dumps(result.to_dict()))
