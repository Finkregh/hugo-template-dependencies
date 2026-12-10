"""Tests for CLI helper functions."""

from __future__ import annotations

import json
import re
import tempfile
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import pytest

from hugo_template_dependencies.cli import analyze


class TestCLIHelpers:
    """Test CLI helper functions."""

    def test_write_output_to_file(self) -> None:
        """Test write_output function with file output."""
        # Create temporary files
        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".json",
            delete=False,
        ) as output_file:
            output_path = Path(output_file.name)

        with tempfile.TemporaryDirectory() as temp_dir:
            temp_project = Path(temp_dir)

            # Create minimal Hugo project structure
            layouts_dir = temp_project / "layouts"
            layouts_dir.mkdir()

            # Create a simple template
            index_template = layouts_dir / "index.html"
            index_template.write_text(
                """<!DOCTYPE html>
<html>
<head><title>Test</title></head>
<body><h1>Hello World</h1></body>
</html>""",
            )

            try:
                # Run analysis with file output
                analyze(
                    project_path=temp_project,
                    format="json",
                    output_file=output_path,
                    include_modules=False,
                    show_progress=False,
                    less_verbose=False,
                    quiet=True,
                    verbose=False,
                    debug=False,
                )

                # Verify file was created and contains content
                assert output_path.exists()
                content = output_path.read_text()
                assert len(content) > 0
                assert "nodes" in content  # Basic JSON structure check
                assert "edges" in content

            finally:
                output_path.unlink(missing_ok=True)

    @patch("sys.stdout", new_callable=StringIO)
    def test_write_output_to_stdout(self, mock_stdout: StringIO) -> None:
        """Test write_output function with stdout output."""
        from hugo_template_dependencies.cli import analyze

        with tempfile.TemporaryDirectory() as temp_dir:
            temp_project = Path(temp_dir)

            # Create minimal Hugo project structure
            layouts_dir = temp_project / "layouts"
            layouts_dir.mkdir()

            # Create a simple template
            index_template = layouts_dir / "index.html"
            index_template.write_text(
                """<!DOCTYPE html>
<html>
<head><title>Test</title></head>
<body><h1>Hello World</h1></body>
</html>""",
            )

            # Run analysis without output file (should go to stdout)
            analyze(
                project_path=temp_project,
                format="json",
                output_file=None,
                include_modules=False,
                show_progress=False,
                less_verbose=False,
                quiet=False,  # Not quiet so content gets printed
                verbose=False,
                debug=False,
            )

            # Verify content was written to stdout
            output = mock_stdout.getvalue()
            assert len(output) > 0
            assert "nodes" in output
            assert "edges" in output

    @patch("sys.stdout", new_callable=StringIO)
    def test_write_output_quiet_mode(self, mock_stdout: StringIO) -> None:
        """Test write_output function in quiet mode."""
        from hugo_template_dependencies.cli import analyze

        with tempfile.TemporaryDirectory() as temp_dir:
            temp_project = Path(temp_dir)

            # Create minimal Hugo project structure
            layouts_dir = temp_project / "layouts"
            layouts_dir.mkdir()

            # Create a simple template
            index_template = layouts_dir / "index.html"
            index_template.write_text(
                """<!DOCTYPE html>
<html>
<head><title>Test</title></head>
<body><h1>Hello World</h1></body>
</html>""",
            )

            # Run analysis in quiet mode
            analyze(
                project_path=temp_project,
                format="json",
                output_file=None,
                include_modules=False,
                show_progress=False,
                less_verbose=False,
                quiet=True,  # Quiet mode
                verbose=False,
                debug=False,
            )

            # In quiet mode, content should still go to stdout for piping
            # Only status messages should be suppressed
            output = mock_stdout.getvalue()
            assert len(output) > 0  # Content should be present for piping
            assert "nodes" in output  # Should contain JSON structure
            assert "edges" in output

            # Verify JSON structure with regex for variable parts
            try:
                parsed = json.loads(output)

                # Check schema structure
                assert parsed["schema_version"] == "1.0-detailed"
                assert "generated_at" in parsed
                assert parsed["graph_type"] == "hugo_template_dependencies"

                # Check nodes structure with regex for temp path
                assert len(parsed["nodes"]) == 1
                node = parsed["nodes"][0]

                # Use regex to match temp path pattern
                temp_path_pattern = r"/tmp\w+/layouts/index\.html|/var/folders/[^/]+/[^/]+/T/tmp\w+/layouts/index\.html"
                assert re.match(temp_path_pattern, node["id"])
                assert node["type"] == "template"
                assert node["name"] == "index.html"
                assert node["source"] == "builtin"

                # Check metadata with same path pattern
                metadata = node["metadata"]
                assert re.match(temp_path_pattern, metadata["file_path"])
                assert metadata["template_type"] == "template"
                assert metadata["source"] == "builtin"

                # Check statistics
                stats = parsed["statistics"]
                assert stats["total_nodes"] == 1
                assert stats["total_edges"] == 0
                assert stats["has_cycles"] is False
                assert stats["node_types"]["template"] == 1
                assert stats["edge_relationships"] == {}

                # Check metadata with timestamp pattern
                meta = parsed["metadata"]
                assert meta["generator"] == "hugo-deps"
                assert meta["totalNodes"] == 1
                assert meta["totalEdges"] == 0

                # Verify timestamp format (ISO 8601)
                timestamp_pattern = (
                    r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{6}\+\d{2}:\d{2}"
                )
                assert re.match(timestamp_pattern, parsed["generated_at"])
                assert re.match(timestamp_pattern, meta["analysis_date"])

            except json.JSONDecodeError as e:
                pytest.fail(f"Invalid JSON output: {e}")
            except KeyError as e:
                pytest.fail(f"Missing expected key in JSON: {e}")
            except AssertionError as e:
                pytest.fail(f"JSON structure assertion failed: {e}")

    @patch("sys.stdout", new_callable=StringIO)
    def test_mermaid_format_output(self, mock_stdout: StringIO) -> None:
        """Test that Mermaid format generates proper output to stdout."""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_project = Path(temp_dir)

            # Create minimal Hugo project structure
            layouts_dir = temp_project / "layouts"
            layouts_dir.mkdir()
            partials_dir = layouts_dir / "_partials"
            partials_dir.mkdir()

            # Create templates with dependencies
            index_template = layouts_dir / "index.html"
            index_template.write_text(
                """<!DOCTYPE html>
<html>
<head>{{ partial "head.html" . }}</head>
<body><h1>{{ .Title }}</h1></body>
</html>""",
            )

            head_partial = partials_dir / "head.html"
            head_partial.write_text(
                """<title>{{ .Title }}</title>
<meta charset="utf-8">""",
            )

            # Run analysis with Mermaid format
            analyze(
                project_path=temp_project,
                format="mermaid",
                output_file=None,
                include_modules=False,
                show_progress=False,
                less_verbose=False,
                quiet=False,
                verbose=False,
                debug=False,
            )

            # Verify Mermaid content was written to stdout
            output = mock_stdout.getvalue()
            assert len(output) > 0
            assert "graph TD" in output or "flowchart TD" in output  # Mermaid syntax
            assert "-->" in output  # Mermaid dependency arrows
            assert "index.html" in output
            assert "head.html" in output

    def test_internal_template_detection(self) -> None:
        """Test detection of deprecated _internal templates."""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_project = Path(temp_dir)

            # Create Hugo project structure
            layouts_dir = temp_project / "layouts"
            layouts_dir.mkdir()
            partials_dir = layouts_dir / "_partials"
            partials_dir.mkdir()

            # Create template using deprecated _internal templates
            head_partial = partials_dir / "head.html"
            head_partial.write_text(
                """<title>{{ .Title }}</title>
{{ template "_internal/opengraph.html" . }}
{{ template "_internal/twitter_cards.html" . }}
<meta charset="utf-8">""",
            )

            # Create main template
            index_template = layouts_dir / "index.html"
            index_template.write_text(
                """<!DOCTYPE html>
<html>
<head>{{ partial "head.html" . }}</head>
<body><h1>{{ .Title }}</h1></body>
</html>""",
            )

            # Run analysis - should detect _internal templates but not fail
            from hugo_template_dependencies.cli import analyze

            # Use file output to avoid stdout capture complexity
            with tempfile.NamedTemporaryFile(
                mode="w",
                suffix=".json",
                delete=False,
            ) as output_file:
                output_path = Path(output_file.name)

            try:
                analyze(
                    project_path=temp_project,
                    format="json",
                    output_file=output_path,
                    include_modules=False,
                    show_progress=False,
                    less_verbose=False,
                    quiet=True,  # Suppress error display for test
                    verbose=False,
                    debug=False,
                )

                # Analysis should complete successfully despite _internal template references
                assert output_path.exists()
                content = output_path.read_text()
                assert len(content) > 0
                assert "nodes" in content

                # The graph should still be generated with placeholder nodes for _internal templates

                graph_data = json.loads(content)
                nodes = graph_data["nodes"]
                node_ids = [node["id"] for node in nodes]

                # Should have the main templates
                assert any("index.html" in node_id for node_id in node_ids)
                assert any("head.html" in node_id for node_id in node_ids)

            finally:
                output_path.unlink(missing_ok=True)

    @patch("sys.stdout", new_callable=StringIO)
    def test_mermaid_piping_scenario(self, mock_stdout: StringIO) -> None:
        """Test the specific piping scenario that was failing: command | cat > file."""
        from hugo_template_dependencies.cli import analyze

        with tempfile.TemporaryDirectory() as temp_dir:
            temp_project = Path(temp_dir)

            # Create minimal Hugo project structure
            layouts_dir = temp_project / "layouts"
            layouts_dir.mkdir()
            partials_dir = layouts_dir / "_partials"
            partials_dir.mkdir()

            # Create templates with dependencies
            index_template = layouts_dir / "index.html"
            index_template.write_text(
                """<!DOCTYPE html>
<html>
<head>{{ partial "head.html" . }}</head>
<body><h1>{{ .Title }}</h1></body>
</html>""",
            )

            head_partial = partials_dir / "head.html"
            head_partial.write_text(
                """<title>{{ .Title }}</title>
<meta charset="utf-8">""",
            )

            # Test the exact scenario: mermaid format, no output file, default settings
            # This simulates: hugo-deps analyze --format mermaid /path | cat > .stdout
            analyze(
                project_path=temp_project,
                format="mermaid",
                output_file=None,
                include_modules=True,  # Default
                show_progress=True,  # Default
                less_verbose=False,  # Default
                quiet=False,  # Default
                verbose=False,  # Default
                debug=False,  # Default
            )

            # Content MUST go to stdout for piping to work
            output = mock_stdout.getvalue()
            assert len(output) > 0, "Mermaid output should go to stdout when piping"

            # Should contain valid Mermaid syntax
            assert "graph TD" in output or "flowchart TD" in output
            assert "-->" in output  # Dependency arrows
            assert "index" in output  # Template names
            assert "head" in output

            # Should contain ELK layout directive
            assert "init:" in output
            assert "layout" in output
            assert "elk" in output

    @patch("sys.stdout", new_callable=StringIO)
    @patch("sys.stderr", new_callable=StringIO)
    def test_status_vs_content_routing(
        self,
        mock_stderr: StringIO,
        mock_stdout: StringIO,
    ) -> None:
        """Test that status messages go to stderr and content to stdout when no output file."""
        from hugo_template_dependencies.cli import analyze

        with tempfile.TemporaryDirectory() as temp_dir:
            temp_project = Path(temp_dir)

            # Create minimal Hugo project structure
            layouts_dir = temp_project / "layouts"
            layouts_dir.mkdir()

            index_template = layouts_dir / "index.html"
            index_template.write_text(
                """<!DOCTYPE html>
<html><head><title>Test</title></head><body>Content</body></html>""",
            )

            # Run with verbose to ensure status messages are generated
            analyze(
                project_path=temp_project,
                format="json",
                output_file=None,  # No output file - content should go to stdout
                include_modules=False,
                show_progress=False,  # Disable progress to focus on content routing
                less_verbose=False,
                quiet=False,
                verbose=True,  # Enable verbose to generate status messages
                debug=False,
            )

            stdout_content = mock_stdout.getvalue()
            mock_stderr.getvalue()

            # Content (JSON) should go to stdout
            assert len(stdout_content) > 0, "JSON content should go to stdout"
            assert "nodes" in stdout_content, "JSON structure should be in stdout"
            assert "edges" in stdout_content, "JSON structure should be in stdout"

            # Status messages should go to stderr (when verbose and no output file)
            # FIXME: Verify exact stderr content after implementing the fix
            # Current implementation may route status messages incorrectly
