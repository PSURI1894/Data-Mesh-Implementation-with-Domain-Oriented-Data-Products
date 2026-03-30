from __future__ import annotations

from pathlib import Path

from click.testing import CliRunner

from datamesh.cli.dpctl import cli


def _scaffold(runner: CliRunner):
    return runner.invoke(
        cli,
        ["scaffold", "--domain", "marketing", "--name", "customer_360",
         "--owner", "mkt-data@example.com"],
    )


def test_scaffold_then_validate_passes() -> None:
    runner = CliRunner()
    with runner.isolated_filesystem():
        res = _scaffold(runner)
        assert res.exit_code == 0, res.output
        manifest = Path("data_products/marketing/customer_360/data_product.yaml")
        assert manifest.exists()

        val = runner.invoke(cli, ["validate", str(manifest)])
        assert val.exit_code == 0, val.output


def test_scaffold_twice_fails() -> None:
    runner = CliRunner()
    with runner.isolated_filesystem():
        assert _scaffold(runner).exit_code == 0
        assert _scaffold(runner).exit_code != 0


def test_validate_all_and_score_and_plan() -> None:
    runner = CliRunner()
    with runner.isolated_filesystem():
        _scaffold(runner)
        assert runner.invoke(cli, ["validate", "--all"]).exit_code == 0
        assert runner.invoke(cli, ["score", "--all"]).exit_code == 0
        manifest = "data_products/marketing/customer_360/data_product.yaml"
        plan = runner.invoke(cli, ["plan", manifest])
        assert plan.exit_code == 0
        assert "iceberg_table" in plan.output


def test_schema_command_writes_file() -> None:
    runner = CliRunner()
    with runner.isolated_filesystem():
        res = runner.invoke(cli, ["schema", "--out", "schema.json"])
        assert res.exit_code == 0
        assert Path("schema.json").exists()


def test_validate_blocks_confidential_without_review() -> None:
    runner = CliRunner()
    with runner.isolated_filesystem():
        runner.invoke(
            cli,
            ["scaffold", "--domain", "hr", "--name", "salaries",
             "--owner", "hr-data@example.com", "--classification", "confidential"],
        )
        res = runner.invoke(cli, ["validate", "data_products/hr/salaries/data_product.yaml"])
        assert res.exit_code == 1
        assert "privacy" in res.output.lower()
