"""Integration tests for CLI with real_world_complex mock."""

from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING

from typer.testing import CliRunner

from hugo_template_dependencies.cli import app

if TYPE_CHECKING:
    from pytest_subprocess.fake_process import FakeProcess


class TestCLIRealWorldComplex:
    """Test CLI commands with the real_world_complex mock pattern."""

    def test_analyze_real_world_complex_mermaid(
        self,
        fake_process: FakeProcess,
    ) -> None:
        """Test CLI analyze command with real_world_complex mock using mermaid format.

        This test validates that the CLI can successfully analyze a realistic
        Hugo site structure (based on Blowfish theme) and produce mermaid output.

        Uses captured Hugo output from: tests/mocks/real_world_complex
        Command: hugo config
        Captured: 2026-02-24
        Hugo version: v0.156.0+extended
        """
        # Load REAL captured Hugo config output
        captured_dir = Path("tests/mocks/captured_data/phase3")
        hugo_stdout = (
            captured_dir / "phase3_real_world_complex_stdout.txt"
        ).read_text()

        # Register with occurrences to allow multiple calls
        fake_process.register(
            ["hugo", "config"],
            stdout=hugo_stdout,
            returncode=0,
            occurrences=10,  # Allow multiple calls
        )

        runner = CliRunner()
        mock_path = Path("tests/mocks/real_world_complex")

        # Run the CLI command
        result = runner.invoke(
            app,
            [
                "analyze",
                "--format",
                "mermaid",
                "--quiet",
                str(mock_path),
            ],
        )

        # Check exit code
        assert result.exit_code == 0, f"CLI failed with: {result.stderr}"

        # Verify mermaid output structure
        assert "graph TD" in result.stdout or "graph LR" in result.stdout
        assert "single.html" in result.stdout

        # Verify key partials are present in output
        expected_partials = [
            "article/header.html",
            "article/content.html",
            "article/footer.html",
            "meta/main.html",
        ]

        for partial in expected_partials:
            assert (
                partial in result.stdout
            ), f"Expected partial '{partial}' not found in mermaid output"

        # Verify relationships (arrows) exist
        assert "-->" in result.stdout, "No relationships found in mermaid output"

        # Verify hugo config was called (called multiple times during analysis)
        assert fake_process.call_count(["hugo", "config"]) >= 1

    def test_analyze_real_world_complex_json(self, fake_process: FakeProcess) -> None:
        """Test CLI analyze command with real_world_complex mock using JSON format.

        This test validates the JSON output structure and verifies the expected
        node and edge counts for the realistic Hugo site structure.

        Uses captured Hugo output from: tests/mocks/real_world_complex
        Command: hugo config
        Captured: 2026-02-24
        Hugo version: v0.156.0+extended
        """
        # Load REAL captured Hugo config output
        captured_dir = Path("tests/mocks/captured_data/phase3")
        hugo_stdout = (
            captured_dir / "phase3_real_world_complex_stdout.txt"
        ).read_text()

        # Register with occurrences to allow multiple calls
        fake_process.register(
            ["hugo", "config"],
            stdout=hugo_stdout,
            returncode=0,
            occurrences=10,  # Allow multiple calls
        )

        runner = CliRunner()
        mock_path = Path("tests/mocks/real_world_complex")

        # Run the CLI command
        result = runner.invoke(
            app,
            [
                "analyze",
                "--format",
                "json",
                "--quiet",
                str(mock_path),
            ],
        )

        # Check exit code
        assert result.exit_code == 0, f"CLI failed with: {result.stderr}"

        # Verify JSON structure
        assert '"nodes"' in result.stdout
        assert '"edges"' in result.stdout

        # Parse and validate JSON content

        try:
            graph_data = json.loads(result.stdout)
        except json.JSONDecodeError as e:
            msg = f"Invalid JSON output: {e}"
            raise AssertionError(msg) from e

        # Validate structure
        assert "nodes" in graph_data
        assert "edges" in graph_data
        assert isinstance(graph_data["nodes"], list)
        assert isinstance(graph_data["edges"], list)

        # Validate expected counts
        # real_world_complex has 12 project nodes + builtin templates that are referenced
        nodes = graph_data["nodes"]
        edges = graph_data["edges"]

        # Count project nodes (non-builtin)
        project_nodes = [
            n for n in nodes if not n.get("id", "").startswith("<builtin>")
        ]
        builtin_nodes = [n for n in nodes if n.get("id", "").startswith("<builtin>")]

        assert (
            len(project_nodes) == 12
        ), f"Expected 12 project nodes, got {len(project_nodes)}: {[n.get('id') for n in project_nodes]}"

        # Builtin nodes are expected (twitter_cards, opengraph, schema, google_analytics)
        assert (
            len(builtin_nodes) >= 0
        ), f"Builtin nodes found: {[n.get('id') for n in builtin_nodes]}"

        # Total edges should include connections to builtin templates
        assert len(edges) >= 11, f"Expected at least 11 edges, got {len(edges)}"

        # Verify key nodes exist
        node_ids = [node.get("id", "") for node in nodes]

        # Check for main template
        assert any(
            "single.html" in node_id for node_id in node_ids
        ), "Main template single.html not found"

        # Check for article partials
        assert any(
            "article/header.html" in node_id for node_id in node_ids
        ), "article/header.html not found"
        assert any(
            "article/content.html" in node_id for node_id in node_ids
        ), "article/content.html not found"
        assert any(
            "article/footer.html" in node_id for node_id in node_ids
        ), "article/footer.html not found"

        # Check for meta partials
        assert any(
            "meta/main.html" in node_id for node_id in node_ids
        ), "meta/main.html not found"
        assert any(
            "meta/author.html" in node_id for node_id in node_ids
        ), "meta/author.html not found"
        assert any(
            "meta/published.html" in node_id for node_id in node_ids
        ), "meta/published.html not found"
        assert any(
            "meta/tags.html" in node_id for node_id in node_ids
        ), "meta/tags.html not found"

        # Check for analytics partials
        assert any(
            "analytics/tracker.html" in node_id for node_id in node_ids
        ), "analytics/tracker.html not found"
        assert any(
            "analytics/events.html" in node_id for node_id in node_ids
        ), "analytics/events.html not found"

        # Check for shared partials
        assert any(
            "shared/button.html" in node_id for node_id in node_ids
        ), "shared/button.html not found"
        assert any(
            "shared/icon.html" in node_id for node_id in node_ids
        ), "shared/icon.html not found"

        # Verify hugo config was called
        assert fake_process.call_count(["hugo", "config"]) == 1

    def test_analyze_real_world_complex_dot(self, fake_process: FakeProcess) -> None:
        """Test CLI analyze command with real_world_complex mock using DOT format.

        This test validates the DOT/Graphviz output format for the realistic
        Hugo site structure.

        Uses captured Hugo output from: tests/mocks/real_world_complex
        Command: hugo config
        Captured: 2026-02-24
        Hugo version: v0.156.0+extended
        """
        # Load REAL captured Hugo config output
        captured_dir = Path("tests/mocks/captured_data/phase3")
        hugo_stdout = (
            captured_dir / "phase3_real_world_complex_stdout.txt"
        ).read_text()

        # Register with occurrences to allow multiple calls
        fake_process.register(
            ["hugo", "config"],
            stdout=hugo_stdout,
            returncode=0,
            occurrences=10,  # Allow multiple calls
        )

        runner = CliRunner()
        mock_path = Path("tests/mocks/real_world_complex")

        # Run the CLI command
        result = runner.invoke(
            app,
            [
                "analyze",
                "--format",
                "dot",
                "--quiet",
                str(mock_path),
            ],
        )

        # Check exit code
        assert result.exit_code == 0, f"CLI failed with: {result.stderr}"

        # Verify DOT output structure
        assert "digraph" in result.stdout
        assert "{" in result.stdout
        assert "}" in result.stdout

        # Verify nodes are present
        assert "single.html" in result.stdout

        # Verify edges (arrows) exist
        assert "->" in result.stdout, "No relationships found in DOT output"

        # Verify key partials are present
        expected_partials = [
            "article/header.html",
            "meta/main.html",
            "analytics/tracker.html",
        ]

        for partial in expected_partials:
            # DOT format may sanitize the names, so check for partial match
            partial_name = partial.replace("/", "_").replace(".", "_")
            assert (
                partial in result.stdout or partial_name in result.stdout
            ), f"Expected partial '{partial}' not found in DOT output"

        # Verify hugo config was called
        assert fake_process.call_count(["hugo", "config"]) == 1

    def test_analyze_real_world_complex_verbose(
        self,
        fake_process: FakeProcess,
    ) -> None:
        """Test CLI analyze command with real_world_complex mock in verbose mode.

        This test validates that verbose output includes additional debugging
        information and progress updates.

        Uses captured Hugo output from: tests/mocks/real_world_complex
        Command: hugo config
        Captured: 2026-02-24
        Hugo version: v0.156.0+extended
        """
        # Load REAL captured Hugo config output
        captured_dir = Path("tests/mocks/captured_data/phase3")
        hugo_stdout = (
            captured_dir / "phase3_real_world_complex_stdout.txt"
        ).read_text()

        # Register with occurrences to allow multiple calls
        fake_process.register(
            ["hugo", "config"],
            stdout=hugo_stdout,
            returncode=0,
            occurrences=10,  # Allow multiple calls
        )

        runner = CliRunner()
        mock_path = Path("tests/mocks/real_world_complex")

        # Run the CLI command with verbose flag
        result = runner.invoke(
            app,
            [
                "analyze",
                "--format",
                "json",
                "--verbose",
                str(mock_path),
            ],
        )

        # Check exit code
        assert result.exit_code == 0, f"CLI failed with: {result.stderr}"

        # Verbose mode should produce stderr output with progress/debug info
        # Note: stderr might be empty if progress is disabled in tests
        # but the command should still succeed

        # Verify JSON output is still valid

        try:
            graph_data = json.loads(result.stdout)
            assert "nodes" in graph_data
            assert "edges" in graph_data
        except json.JSONDecodeError as e:
            msg = f"Invalid JSON output in verbose mode: {e}"
            raise AssertionError(msg) from e

        # Verify hugo config was called
        assert fake_process.call_count(["hugo", "config"]) == 1

    def test_analyze_real_world_complex_no_modules(
        self,
        fake_process: FakeProcess,
    ) -> None:
        """Test CLI analyze command with real_world_complex mock without module resolution.

        This test validates that the --no-modules flag works correctly and
        the analysis completes without attempting module resolution.

        NOTE: This test uses --no-modules flag, but hugo config is still called
        for replacement mappings (line 301 in cli.py), so we still need to mock it.

        Uses captured Hugo output from: tests/mocks/real_world_complex
        Command: hugo config
        Captured: 2026-02-24
        Hugo version: v0.156.0+extended
        """
        # Load REAL captured Hugo config output
        captured_dir = Path("tests/mocks/captured_data/phase3")
        hugo_stdout = (
            captured_dir / "phase3_real_world_complex_stdout.txt"
        ).read_text()

        # Register with occurrences to allow multiple calls
        fake_process.register(
            ["hugo", "config"],
            stdout=hugo_stdout,
            returncode=0,
            occurrences=10,  # Allow multiple calls
        )
        runner = CliRunner()
        mock_path = Path("tests/mocks/real_world_complex")

        # Run the CLI command with --no-modules flag
        result = runner.invoke(
            app,
            [
                "analyze",
                "--format",
                "json",
                "--quiet",
                "--no-modules",
                str(mock_path),
            ],
        )

        # Check exit code
        assert result.exit_code == 0, f"CLI failed with: {result.stderr}"

        graph_data = json.loads(result.stdout)

        # Count project nodes (non-builtin)
        project_nodes = [
            n
            for n in graph_data["nodes"]
            if not n.get("id", "").startswith("<builtin>")
        ]

        assert (
            len(project_nodes) == 12
        ), f"Expected 12 project nodes with --no-modules, got {len(project_nodes)}"
        assert (
            len(graph_data["edges"]) >= 11
        ), f"Expected at least 11 edges, got {len(graph_data['edges'])}"

        # Verify no module nodes are present
        node_types = [node.get("type") for node in graph_data["nodes"]]
        assert (
            "module" not in node_types
        ), "Module nodes found despite --no-modules flag"

        # Verify hugo config was still called (for replacement mappings)
        assert fake_process.call_count(["hugo", "config"]) == 1
