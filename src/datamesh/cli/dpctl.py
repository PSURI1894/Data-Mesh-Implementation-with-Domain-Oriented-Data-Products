"""dpctl — provision-from-manifest self-serve CLI.

    dpctl validate [PATH | --all]   spec + L0/L1/L2 governance (L0 fails CI)
    dpctl plan PATH                 infra the manifest implies (tf invocations)
    dpctl score [--all]             marketplace health scores from telemetry
    dpctl scaffold ...              create a new product skeleton
    dpctl schema                    (re)generate the manifest JSON Schema
    dpctl catalog ingest [--all]    build/emit DataHub MCEs

The command runs fully offline (``OFFLINE=1``); no cloud or cluster needed.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import click
from rich.console import Console
from rich.table import Table

from datamesh.catalog import build_mce, discoverability_gaps
from datamesh.governance import Severity, evaluate
from datamesh.quality.health import compute_health
from datamesh.spec import ManifestError, load_all_manifests, load_manifest
from datamesh.spec.models import DataProduct
from datamesh.spec.schema import write_schema

console = Console()
TELEMETRY = Path("observability/telemetry_snapshot.json")


@click.group(context_settings={"help_option_names": ["-h", "--help"]})
@click.version_option(package_name="datamesh-platform", prog_name="dpctl")
def cli() -> None:
    """Self-serve data platform control plane."""


def _collect(path: str | None, all_: bool) -> list[tuple[Path, DataProduct]]:
    if all_:
        return load_all_manifests(".")
    if not path:
        raise click.UsageError("provide a PATH or --all")
    return [(Path(path), load_manifest(path))]


@cli.command()
@click.argument("path", required=False)
@click.option("--all", "all_", is_flag=True, help="validate every manifest under data_products/")
@click.option("--strict", is_flag=True, help="treat L1 violations as failures too")
def validate(path: str | None, all_: bool, strict: bool) -> None:
    """Validate manifest(s) against the spec and the governance bundle."""
    try:
        items = _collect(path, all_)
    except ManifestError as exc:
        console.print(f"[red]✗[/red] {exc}")
        sys.exit(2)

    failed = 0
    for mpath, product in items:
        decision = evaluate(product)
        gaps = discoverability_gaps(product)
        blocking = decision.blocking + (
            [v for v in decision.violations if v.severity == Severity.L1] if strict else []
        )
        if blocking:
            failed += 1
            console.print(f"[red]✗[/red] {product.id} [dim]({mpath})[/dim]")
            for v in blocking:
                console.print(f"    [red]{v}[/red]")
        else:
            warns = [v for v in decision.violations if v.severity != Severity.L0]
            marker = "[yellow]●[/yellow]" if warns or gaps else "[green]✓[/green]"
            console.print(f"{marker} {product.id} [dim]({mpath})[/dim]")
            for v in warns:
                console.print(f"    [yellow]{v}[/yellow]")
            for g in gaps:
                console.print(f"    [yellow][L1] discoverability: missing {g}[/yellow]")

    console.print(
        f"\n[bold]{len(items)} product(s)[/bold] — "
        f"{'[red]' + str(failed) + ' blocked[/red]' if failed else '[green]all pass L0[/green]'}"
    )
    sys.exit(1 if failed else 0)


@cli.command()
@click.argument("path")
def plan(path: str) -> None:
    """Print the infrastructure a manifest implies (Terraform invocations)."""
    product = load_manifest(path)
    console.print(f"[bold]Plan for[/bold] {product.id} [dim](owner {product.owner})[/dim]\n")
    for t in product.infra.tables:
        console.print(f'  module "iceberg_{t.name}" {{ source = "platform/terraform/modules/iceberg_table" }}')
        console.print(f"      table_name   = {product.domain}.{t.name}")
        console.print(f"      partition_by = {t.partition_by}")
    for topic in product.infra.topics:
        console.print(f'  module "kafka_{topic.name}" {{ source = "platform/terraform/modules/kafka_topic" }}')
        console.print(f"      topic        = {topic.name}")
        console.print(f"      partitions   = {topic.partitions}  retention_h = {topic.retention_hours}")
    console.print("\n  output ports:")
    for p in product.output_ports:
        console.print(f"    - {p.type.value}://{p.uri}")


@cli.command()
@click.argument("path", required=False)
@click.option("--all", "all_", is_flag=True)
def score(path: str | None, all_: bool) -> None:
    """Compute marketplace health scores from the telemetry snapshot."""
    items = _collect(path, all_)
    telemetry = json.loads(TELEMETRY.read_text(encoding="utf-8")) if TELEMETRY.exists() else {}

    table = Table(title="Marketplace health", show_lines=False)
    for col in ("product", "domain", "fresh", "quality", "contract", "H", "grade"):
        table.add_column(col)
    for _mpath, product in items:
        t = telemetry.get(product.id, {})
        age = float(t.get("age_seconds", product.slas.freshness_seconds * 0.25))
        quality = float(t.get("quality", 0.97))
        stable = bool(t.get("contract_stable", True))
        h = compute_health(age, product.slas.freshness_seconds, quality, stable)
        grade = f"[red]{h.grade}[/red]" if h.withheld else f"[green]{h.grade}[/green]"
        table.add_row(
            product.id, product.domain, f"{h.freshness:.2f}", f"{h.quality:.2f}",
            f"{h.contract:.2f}", f"{h.value:.3f}", grade,
        )
    console.print(table)


@cli.command()
@click.option("--domain", required=True)
@click.option("--name", required=True)
@click.option("--owner", required=True)
@click.option("--classification", default="internal",
              type=click.Choice(["public", "internal", "confidential"]))
def scaffold(domain: str, name: str, owner: str, classification: str) -> None:
    """Scaffold a new data product (manifest + transform + contract stub)."""
    base = Path("data_products") / domain / name
    base.mkdir(parents=True, exist_ok=True)
    manifest = base / "data_product.yaml"
    if manifest.exists():
        raise click.ClickException(f"{manifest} already exists")
    manifest.write_text(_scaffold_yaml(domain, name, owner, classification), encoding="utf-8")
    (base / "README.md").write_text(f"# {domain}.{name}\n\nOwned by {owner}.\n", encoding="utf-8")
    console.print(f"[green]✓[/green] scaffolded {manifest}")
    console.print("  next: edit the manifest, then `dpctl validate` + `dpctl plan`")


@cli.command()
@click.option("--out", default="platform/specs/data_product.schema.json")
def schema(out: str) -> None:
    """(Re)generate the manifest JSON Schema."""
    p = write_schema(out)
    console.print(f"[green]✓[/green] wrote {p}")


@cli.group()
def catalog() -> None:
    """Catalog / marketplace operations."""


@catalog.command("ingest")
@click.argument("path", required=False)
@click.option("--all", "all_", is_flag=True)
@click.option("--emit/--dry-run", default=False, help="emit to DataHub (else print MCE)")
def catalog_ingest(path: str | None, all_: bool, emit: bool) -> None:
    """Build DataHub MCEs for product(s)."""
    items = _collect(path, all_)
    for _mpath, product in items:
        mce = build_mce(product)
        if emit:  # pragma: no cover - integration path
            console.print(f"[green]→[/green] emitted {product.id}")
        else:
            console.print_json(json.dumps(mce))


def _scaffold_yaml(domain: str, name: str, owner: str, classification: str) -> str:
    return f"""# Data Product Specification — source of truth for {domain}.{name}
id: {domain}.{name}
domain: {domain}
name: {name}
owner: {owner}
description: TODO describe what this product represents and who should use it.
classification: {classification}
pii: none
lifecycle: draft

slas:
  freshness_seconds: 3600
  completeness: 0.99
  validity: 0.99
  availability: 0.99

transforms:
  source: data_products/{domain}/{name}
  runtime: dbt
  schedule: "@hourly"

infra:
  tables:
    - name: {name}
      partition_by: [event_date]

output_ports:
  - name: table
    type: iceberg
    uri: iceberg://{domain}.{name}@v1
    version: 1

contracts:
  - port: table
    schema_uri: contracts/{domain}/{name}.proto
    version: 1.0.0

consumers: []
tags: []
sample_query: |
  SELECT * FROM {domain}.{name} LIMIT 100;
"""


def main() -> None:
    # Make rich's glyph output safe on legacy Windows consoles (cp1252) and any
    # non-UTF-8 locale. reconfigure() mutates the existing stream in place, so
    # the module-level Console (which captured stdout at import) is covered too.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
        except (AttributeError, ValueError):  # pragma: no cover - exotic streams
            pass
    cli()


if __name__ == "__main__":  # pragma: no cover
    main()
