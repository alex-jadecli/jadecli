"""Tests for jade.cli — CLI commands."""

import pytest
from jade.cli.app import app
from jade.core.decorators import clear_registry
from typer.testing import CliRunner

runner = CliRunner()


@pytest.fixture(autouse=True)
def _clean():
    clear_registry()
    yield
    clear_registry()


class TestVersionCommand:
    def test_version_output(self):
        result = runner.invoke(app, ["version"])
        assert result.exit_code == 0
        assert "JadeFlow v" in result.stdout


class TestInitCommand:
    def test_init_creates_project(self, tmp_path):
        result = runner.invoke(app, ["init", "myproject", "--directory", str(tmp_path)])
        assert result.exit_code == 0
        assert "Initialized JadeFlow project" in result.stdout

        project_dir = tmp_path / "myproject"
        assert project_dir.exists()
        assert (project_dir / "workflows").exists()
        assert (project_dir / "workflows" / "hello.py").exists()
        assert (project_dir / "jadeflow.toml").exists()


class TestRunCommand:
    def test_run_hello_world(self):
        import os

        examples_dir = os.path.join(os.path.dirname(__file__), "..", "..", "..", "examples")
        hello_path = os.path.join(examples_dir, "hello_world.py")

        if not os.path.exists(hello_path):
            pytest.skip("examples/hello_world.py not found")

        result = runner.invoke(app, ["run", hello_path, "hello_world"])
        assert result.exit_code == 0
        assert "success" in result.stdout.lower()

    def test_run_nonexistent_file(self):
        result = runner.invoke(app, ["run", "/nonexistent/file.py", "my_flow"])
        assert result.exit_code == 1
        assert "not found" in result.stdout.lower()

    def test_run_nonexistent_flow(self, tmp_path):
        # Create a valid python file with no flows
        f = tmp_path / "empty.py"
        f.write_text("x = 1\n")
        result = runner.invoke(app, ["run", str(f), "ghost_flow"])
        assert result.exit_code == 1
        assert "not found" in result.stdout.lower()


class TestValidateCommand:
    def test_validate_valid_flow(self):
        import os

        examples_dir = os.path.join(os.path.dirname(__file__), "..", "..", "..", "examples")
        hello_path = os.path.join(examples_dir, "hello_world.py")

        if not os.path.exists(hello_path):
            pytest.skip("examples/hello_world.py not found")

        result = runner.invoke(app, ["validate", hello_path, "hello_world"])
        assert result.exit_code == 0
        assert "valid" in result.stdout.lower()


class TestStatusCommand:
    def test_status_shows_flows(self):
        import os

        examples_dir = os.path.join(os.path.dirname(__file__), "..", "..", "..", "examples")
        hello_path = os.path.join(examples_dir, "hello_world.py")

        if not os.path.exists(hello_path):
            pytest.skip("examples/hello_world.py not found")

        result = runner.invoke(app, ["status", hello_path])
        assert result.exit_code == 0
        assert "hello_world" in result.stdout
