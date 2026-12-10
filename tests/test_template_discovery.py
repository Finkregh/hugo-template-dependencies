"""Tests for template discovery functionality."""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from hugo_template_dependencies.analyzer.template_discovery import TemplateDiscovery
from hugo_template_dependencies.graph.hugo_graph import HugoTemplate

if TYPE_CHECKING:
    from collections.abc import Generator

    from pyfakefs.fake_filesystem import FakeFilesystem
    from pytest_subprocess.fake_process import FakeProcess


@pytest.fixture
def temp_hugo_project() -> Generator[Path, None, None]:
    """Create a temporary Hugo project structure for testing.

    Yields:
        Path to temporary Hugo project directory

    """
    with tempfile.TemporaryDirectory() as temp_dir:
        project_path = Path(temp_dir)
        layouts_path = project_path / "layouts"
        layouts_path.mkdir()

        yield project_path


@pytest.fixture
def discovery() -> TemplateDiscovery:
    """Create TemplateDiscovery instance.

    Returns:
        TemplateDiscovery instance

    """
    return TemplateDiscovery()


class TestTemplateDiscovery:
    """Test cases for template discovery."""

    def test_discover_templates_empty_project(
        self,
        temp_hugo_project: Path,
        discovery: TemplateDiscovery,
    ) -> None:
        """Test template discovery in empty project.

        Args:
            temp_hugo_project: Temporary Hugo project path
            discovery: TemplateDiscovery instance

        """
        templates = discovery.discover_templates(temp_hugo_project)

        assert isinstance(templates, list)
        assert len(templates) == 0

    def test_discover_templates_html_files(
        self,
        temp_hugo_project: Path,
        discovery: TemplateDiscovery,
    ) -> None:
        """Test discovery of HTML template files.

        Args:
            temp_hugo_project: Temporary Hugo project path
            discovery: TemplateDiscovery instance

        """
        layouts_path = temp_hugo_project / "layouts"

        # Create test templates
        (layouts_path / "index.html").write_text("<html>{{ .Content }}</html>")
        (layouts_path / "single.html").write_text("<html>{{ .Title }}</html>")

        templates = discovery.discover_templates(temp_hugo_project)

        assert len(templates) == 2
        assert all(isinstance(t, HugoTemplate) for t in templates)

        # Check file paths
        file_names = [t.file_path.name for t in templates]
        assert "index.html" in file_names
        assert "single.html" in file_names

    def test_discover_templates_multiple_extensions(
        self,
        temp_hugo_project: Path,
        discovery: TemplateDiscovery,
    ) -> None:
        """Test discovery of templates with different extensions.

        Args:
            temp_hugo_project: Temporary Hugo project path
            discovery: TemplateDiscovery instance

        """
        layouts_path = temp_hugo_project / "layouts"

        # Create templates with different extensions
        (layouts_path / "feed.xml").write_text("<xml>{{ .Content }}</xml>")
        (layouts_path / "data.json").write_text('{"title": "{{ .Title }}"}')
        (layouts_path / "image.svg").write_text("<svg>Content</svg>")
        (layouts_path / "script.js").write_text("console.log('test');")
        (layouts_path / "style.css").write_text("body { color: red; }")
        (layouts_path / "readme.txt").write_text("Text file")

        templates = discovery.discover_templates(temp_hugo_project)

        assert len(templates) == 6

        extensions = [t.file_path.suffix for t in templates]
        assert ".xml" in extensions
        assert ".json" in extensions
        assert ".svg" in extensions
        assert ".js" in extensions
        assert ".css" in extensions
        assert ".txt" in extensions

    def test_discover_templates_nested_directories(
        self,
        temp_hugo_project: Path,
        discovery: TemplateDiscovery,
    ) -> None:
        """Test discovery of templates in nested directory structures.

        Args:
            temp_hugo_project: Temporary Hugo project path
            discovery: TemplateDiscovery instance

        """
        layouts_path = temp_hugo_project / "layouts"

        # Create nested structure
        partials_path = layouts_path / "_partials"
        partials_path.mkdir()
        (partials_path / "header.html").write_text("<header>Header</header>")

        nested_path = partials_path / "nested" / "deep"
        nested_path.mkdir(parents=True)
        (nested_path / "component.html").write_text("<div>Component</div>")

        default_path = layouts_path / "_default"
        default_path.mkdir()
        (default_path / "baseof.html").write_text("<html>Base</html>")

        templates = discovery.discover_templates(temp_hugo_project)

        assert len(templates) == 3

        # Check nested files are discovered
        relative_paths = [str(t.file_path.relative_to(layouts_path)) for t in templates]
        assert "_partials/header.html" in relative_paths
        assert "_partials/nested/deep/component.html" in relative_paths
        assert "_default/baseof.html" in relative_paths

    def test_discover_templates_excludes_non_template_files(
        self,
        temp_hugo_project: Path,
        discovery: TemplateDiscovery,
    ) -> None:
        """Test that non-template files are excluded.

        Args:
            temp_hugo_project: Temporary Hugo project path
            discovery: TemplateDiscovery instance

        """
        layouts_path = temp_hugo_project / "layouts"

        # Create template and non-template files
        (layouts_path / "template.html").write_text("<html>Template</html>")
        (layouts_path / "readme.md").write_text("# README")
        (layouts_path / "config.yaml").write_text("config: value")
        (layouts_path / "script.py").write_text("print('test')")
        (layouts_path / ".hidden").write_text("hidden file")

        templates = discovery.discover_templates(temp_hugo_project)

        # Should only find the HTML file
        assert len(templates) == 1
        assert templates[0].file_path.name == "template.html"

    def test_discover_templates_excludes_directories(
        self,
        temp_hugo_project: Path,
        discovery: TemplateDiscovery,
    ) -> None:
        """Test that directories are excluded from results.

        Args:
            temp_hugo_project: Temporary Hugo project path
            discovery: TemplateDiscovery instance

        """
        layouts_path = temp_hugo_project / "layouts"

        # Create subdirectories
        (layouts_path / "partials").mkdir()
        (layouts_path / "shortcodes").mkdir()

        # Create one template file
        (layouts_path / "index.html").write_text("<html>Index</html>")

        templates = discovery.discover_templates(temp_hugo_project)

        # Should only find the file, not directories
        assert len(templates) == 1
        assert all(t.file_path.is_file() for t in templates)

    def test_discover_templates_no_layouts_directory(
        self,
        discovery: TemplateDiscovery,
    ) -> None:
        """Test discovery when layouts directory doesn't exist.

        Args:
            discovery: TemplateDiscovery instance

        """
        with tempfile.TemporaryDirectory() as temp_dir:
            project_path = Path(temp_dir)
            # Don't create layouts directory

            templates = discovery.discover_templates(project_path)

            assert isinstance(templates, list)
            assert len(templates) == 0

    def test_discover_templates_template_types(
        self,
        temp_hugo_project: Path,
        discovery: TemplateDiscovery,
    ) -> None:
        """Test that discovered templates have correct types.

        Args:
            temp_hugo_project: Temporary Hugo project path
            discovery: TemplateDiscovery instance

        """
        layouts_path = temp_hugo_project / "layouts"

        # Create different template types
        (layouts_path / "baseof.html").write_text("<html>Baseof</html>")
        (layouts_path / "index.html").write_text("<html>Index</html>")
        (layouts_path / "single.html").write_text("<html>Single</html>")

        partials_path = layouts_path / "_partials"
        partials_path.mkdir()
        (partials_path / "header.html").write_text("<header>Header</header>")

        templates = discovery.discover_templates(temp_hugo_project)

        assert len(templates) == 4

        # Check template types are assigned
        for template in templates:
            assert hasattr(template, "template_type")
            assert template.template_type is not None

    def test_discover_templates_with_partials(
        self,
        temp_hugo_project: Path,
        discovery: TemplateDiscovery,
    ) -> None:
        """Test discovery of partial templates.

        Args:
            temp_hugo_project: Temporary Hugo project path
            discovery: TemplateDiscovery instance

        """
        layouts_path = temp_hugo_project / "layouts"

        # Create partials directory
        partials_path = layouts_path / "_partials"
        partials_path.mkdir()

        (partials_path / "header.html").write_text("<header>Header</header>")
        (partials_path / "footer.html").write_text("<footer>Footer</footer>")
        (partials_path / "nav.html").write_text("<nav>Navigation</nav>")

        templates = discovery.discover_templates(temp_hugo_project)

        assert len(templates) == 3

        # All should be from _partials directory
        for template in templates:
            assert "_partials" in str(template.file_path)

    def test_discover_templates_with_shortcodes(
        self,
        temp_hugo_project: Path,
        discovery: TemplateDiscovery,
    ) -> None:
        """Test discovery of shortcode templates.

        Args:
            temp_hugo_project: Temporary Hugo project path
            discovery: TemplateDiscovery instance

        """
        layouts_path = temp_hugo_project / "layouts"

        # Create shortcodes directory
        shortcodes_path = layouts_path / "shortcodes"
        shortcodes_path.mkdir()

        (shortcodes_path / "youtube.html").write_text("<div>YouTube</div>")
        (shortcodes_path / "image.html").write_text("<img src='test'>")

        templates = discovery.discover_templates(temp_hugo_project)

        assert len(templates) == 2

        # Check shortcode files are discovered
        for template in templates:
            assert "shortcodes" in str(template.file_path)

    def test_discover_templates_mixed_structure(
        self,
        temp_hugo_project: Path,
        discovery: TemplateDiscovery,
    ) -> None:
        """Test discovery in complex mixed directory structure.

        Args:
            temp_hugo_project: Temporary Hugo project path
            discovery: TemplateDiscovery instance

        """
        layouts_path = temp_hugo_project / "layouts"

        # Create complex structure
        (layouts_path / "index.html").write_text("<html>Index</html>")

        default_path = layouts_path / "_default"
        default_path.mkdir()
        (default_path / "single.html").write_text("<html>Single</html>")
        (default_path / "list.html").write_text("<html>List</html>")

        partials_path = layouts_path / "_partials"
        partials_path.mkdir()
        (partials_path / "header.html").write_text("<header>Header</header>")

        nested_partials = partials_path / "components"
        nested_partials.mkdir()
        (nested_partials / "card.html").write_text("<div>Card</div>")

        shortcodes_path = layouts_path / "shortcodes"
        shortcodes_path.mkdir()
        (shortcodes_path / "alert.html").write_text("<div>Alert</div>")

        templates = discovery.discover_templates(temp_hugo_project)

        assert len(templates) == 6

        # Verify all expected files are found
        file_names = [t.file_path.name for t in templates]
        assert "index.html" in file_names
        assert "single.html" in file_names
        assert "list.html" in file_names
        assert "header.html" in file_names
        assert "card.html" in file_names
        assert "alert.html" in file_names

    def test_template_extensions_configuration(
        self,
        discovery: TemplateDiscovery,
    ) -> None:
        """Test that template extensions are properly configured.

        Args:
            discovery: TemplateDiscovery instance

        """
        # Check default extensions
        assert ".html" in discovery.template_extensions
        assert ".xml" in discovery.template_extensions
        assert ".json" in discovery.template_extensions
        assert ".svg" in discovery.template_extensions
        assert ".js" in discovery.template_extensions
        assert ".css" in discovery.template_extensions
        assert ".txt" in discovery.template_extensions
        assert ".rss" in discovery.template_extensions
        assert ".atom" in discovery.template_extensions
        assert ".mjs" in discovery.template_extensions
        assert ".cjs" in discovery.template_extensions

    def test_discover_templates_with_special_characters(
        self,
        temp_hugo_project: Path,
        discovery: TemplateDiscovery,
    ) -> None:
        """Test discovery of templates with special characters in names.

        Args:
            temp_hugo_project: Temporary Hugo project path
            discovery: TemplateDiscovery instance

        """
        layouts_path = temp_hugo_project / "layouts"

        # Create templates with special characters (valid filesystem names)
        (layouts_path / "page-template.html").write_text("<html>Page</html>")
        (layouts_path / "template_with_underscores.html").write_text(
            "<html>Underscores</html>",
        )
        (layouts_path / "template.2.html").write_text("<html>Version 2</html>")

        templates = discovery.discover_templates(temp_hugo_project)

        assert len(templates) == 3

        file_names = [t.file_path.name for t in templates]
        assert "page-template.html" in file_names
        assert "template_with_underscores.html" in file_names
        assert "template.2.html" in file_names

    def test_discover_templates_real_world_mock(
        self,
        discovery: TemplateDiscovery,
    ) -> None:
        """Test discovery using actual mock templates from tests/mocks.

        Args:
            discovery: TemplateDiscovery instance

        """
        # Use the real mock directory from the project
        mock_path = Path(__file__).parent / "mocks" / "basic_partial_pattern"

        if mock_path.exists():
            templates = discovery.discover_templates(mock_path)

            # Should find templates in the mock directory
            assert len(templates) >= 1
            assert all(isinstance(t, HugoTemplate) for t in templates)

    def test_discover_templates_preserves_file_paths(
        self,
        temp_hugo_project: Path,
        discovery: TemplateDiscovery,
    ) -> None:
        """Test that file paths are correctly preserved.

        Args:
            temp_hugo_project: Temporary Hugo project path
            discovery: TemplateDiscovery instance

        """
        layouts_path = temp_hugo_project / "layouts"

        template_path = layouts_path / "test.html"
        template_path.write_text("<html>Test</html>")

        templates = discovery.discover_templates(temp_hugo_project)

        assert len(templates) == 1
        assert templates[0].file_path == template_path
        assert templates[0].file_path.is_absolute()

    def test_discover_templates_empty_files(
        self,
        temp_hugo_project: Path,
        discovery: TemplateDiscovery,
    ) -> None:
        """Test discovery of empty template files.

        Args:
            temp_hugo_project: Temporary Hugo project path
            discovery: TemplateDiscovery instance

        """
        layouts_path = temp_hugo_project / "layouts"

        # Create empty template files
        (layouts_path / "empty.html").write_text("")
        (layouts_path / "nonempty.html").write_text("<html>Content</html>")

        templates = discovery.discover_templates(temp_hugo_project)

        # Should find both empty and non-empty files
        assert len(templates) == 2

    def test_discover_templates_rss_and_atom_feeds(
        self,
        temp_hugo_project: Path,
        discovery: TemplateDiscovery,
    ) -> None:
        """Test discovery of RSS and Atom feed templates.

        Args:
            temp_hugo_project: Temporary Hugo project path
            discovery: TemplateDiscovery instance

        """
        layouts_path = temp_hugo_project / "layouts"

        (layouts_path / "feed.rss").write_text("<rss>Feed</rss>")
        (layouts_path / "atom.atom").write_text("<feed>Atom</feed>")

        templates = discovery.discover_templates(temp_hugo_project)

        assert len(templates) == 2

        extensions = [t.file_path.suffix for t in templates]
        assert ".rss" in extensions
        assert ".atom" in extensions

    def test_discover_templates_js_variants(
        self,
        temp_hugo_project: Path,
        discovery: TemplateDiscovery,
    ) -> None:
        """Test discovery of JavaScript template variants.

        Args:
            temp_hugo_project: Temporary Hugo project path
            discovery: TemplateDiscovery instance

        """
        layouts_path = temp_hugo_project / "layouts"

        (layouts_path / "script.js").write_text("console.log('test');")
        (layouts_path / "module.mjs").write_text("export default {};")
        (layouts_path / "common.cjs").write_text("module.exports = {};")

        templates = discovery.discover_templates(temp_hugo_project)

        assert len(templates) == 3

        extensions = [t.file_path.suffix for t in templates]
        assert ".js" in extensions
        assert ".mjs" in extensions
        assert ".cjs" in extensions


class TestThemeDiscovery:
    """Test cases for theme-based template discovery with Hugo command mocking.

    These tests use fake_process to mock Hugo config commands and fake_filesystem
    to create test project structures. All Hugo output is captured from real
    Hugo commands and documented in tests/mocks/captured_data/phase2/.
    """

    def test_discover_templates_single_theme(
        self,
        fake_filesystem: FakeFilesystem,
        fake_process: FakeProcess,
    ) -> None:
        """Test template discovery with single theme configuration.

        Captured from: tests/mocks/single_theme_test/
        Command: hugo config
        Date: 2026-02-24
        Hugo version: v0.156.0+extended

        Args:
            fake_filesystem: Fake filesystem fixture
            fake_process: Fake process fixture for mocking subprocess calls

        """
        # Set up project structure with fake filesystem
        project_path = Path("/test/hugo-project")

        # Create theme templates
        fake_filesystem.create_file(
            project_path
            / "themes"
            / "my-theme"
            / "layouts"
            / "_default"
            / "baseof.html",
            contents='<!DOCTYPE html><html><body>{{ block "main" . }}{{ end }}</body></html>',
        )
        fake_filesystem.create_file(
            project_path
            / "themes"
            / "my-theme"
            / "layouts"
            / "_partials"
            / "header.html",
            contents="<header>{{ .Site.Title }}</header>",
        )
        fake_filesystem.create_file(
            project_path
            / "themes"
            / "my-theme"
            / "layouts"
            / "_partials"
            / "footer.html",
            contents="<footer>&copy; {{ now.Year }}</footer>",
        )

        # Create project layouts directory (empty for this test)
        fake_filesystem.create_dir(project_path / "layouts")

        # MOCK HUGO CONFIG COMMAND with real captured data
        # Simplified from full captured output - key fields for theme discovery
        hugo_config_output = """baseURL = 'https://example.com'
languageCode = 'en-us'
theme = ['my-theme']
themesDir = 'themes'
title = 'Single Theme Test'

[module]
  [[module.imports]]
    path = 'my-theme'
"""

        # Register the mock BEFORE calling discover_templates
        fake_process.register(
            ["hugo", "config"],
            stdout=hugo_config_output,
            returncode=0,
        )

        # Discover templates
        discovery = TemplateDiscovery()
        templates = discovery.discover_templates(project_path)

        # Verify mock was called
        assert fake_process.call_count(["hugo", "config"]) == 1

        # Verify theme templates were discovered
        assert len(templates) == 3
        assert all(isinstance(t, HugoTemplate) for t in templates)

        # Check that theme templates are included
        template_names = [t.file_path.name for t in templates]
        assert "baseof.html" in template_names
        assert "header.html" in template_names
        assert "footer.html" in template_names

        # Verify templates are from theme directory
        theme_templates = [t for t in templates if "my-theme" in str(t.file_path)]
        assert len(theme_templates) == 3

    def test_discover_templates_multiple_themes(
        self,
        fake_filesystem: FakeFilesystem,
        fake_process: FakeProcess,
    ) -> None:
        """Test template discovery with multiple themes (theme cascade).

        Captured from: tests/mocks/multiple_themes_test/
        Command: hugo config
        Date: 2026-02-24
        Hugo version: v0.156.0+extended

        Tests Hugo's theme cascade where templates from the first theme
        override templates from subsequent themes.

        Args:
            fake_filesystem: Fake filesystem fixture
            fake_process: Fake process fixture for mocking subprocess calls

        """
        # Set up project structure with fake filesystem
        project_path = Path("/test/hugo-project")

        # Create base theme templates
        fake_filesystem.create_file(
            project_path
            / "themes"
            / "base-theme"
            / "layouts"
            / "_default"
            / "baseof.html",
            contents="<!DOCTYPE html><html><body>Base Theme</body></html>",
        )
        fake_filesystem.create_file(
            project_path
            / "themes"
            / "base-theme"
            / "layouts"
            / "_partials"
            / "base-header.html",
            contents="<header>Base Header</header>",
        )
        fake_filesystem.create_file(
            project_path
            / "themes"
            / "base-theme"
            / "layouts"
            / "_partials"
            / "base-footer.html",
            contents="<footer>Base Footer</footer>",
        )

        # Create override theme templates
        fake_filesystem.create_file(
            project_path
            / "themes"
            / "override-theme"
            / "layouts"
            / "_default"
            / "single.html",
            contents='{{ define "main" }}<article>Override Theme</article>{{ end }}',
        )
        fake_filesystem.create_file(
            project_path
            / "themes"
            / "override-theme"
            / "layouts"
            / "_partials"
            / "override-content.html",
            contents="<div>Override Content</div>",
        )

        # Create project layouts directory (empty for this test)
        fake_filesystem.create_dir(project_path / "layouts")

        # MOCK HUGO CONFIG COMMAND with real captured data
        # Simplified from full captured output - key fields for theme discovery
        hugo_config_output = """baseURL = 'https://example.com'
languageCode = 'en-us'
theme = ['override-theme', 'base-theme']
themesDir = 'themes'
title = 'Multiple Themes Test'

[module]
  [[module.imports]]
    path = 'override-theme'

  [[module.imports]]
    path = 'base-theme'
"""

        # Register the mock BEFORE calling discover_templates
        fake_process.register(
            ["hugo", "config"],
            stdout=hugo_config_output,
            returncode=0,
        )

        # Discover templates
        discovery = TemplateDiscovery()
        templates = discovery.discover_templates(project_path)

        # Verify mock was called
        assert fake_process.call_count(["hugo", "config"]) == 1

        # Verify templates from both themes were discovered
        assert len(templates) == 5
        assert all(isinstance(t, HugoTemplate) for t in templates)

        # Check templates from override theme (first in cascade)
        override_templates = [
            t for t in templates if "override-theme" in str(t.file_path)
        ]
        assert len(override_templates) == 2

        # Check templates from base theme (second in cascade)
        base_templates = [t for t in templates if "base-theme" in str(t.file_path)]
        assert len(base_templates) == 3

    def test_discover_templates_custom_themes_dir(
        self,
        fake_filesystem: FakeFilesystem,
        fake_process: FakeProcess,
    ) -> None:
        """Test template discovery with custom themesDir configuration.

        Captured from: tests/mocks/custom_themes_dir/
        Command: hugo config
        Date: 2026-02-24
        Hugo version: v0.156.0+extended

        Tests Hugo's ability to use a custom directory for themes instead
        of the default 'themes' directory.

        Args:
            fake_filesystem: Fake filesystem fixture
            fake_process: Fake process fixture for mocking subprocess calls

        """
        # Set up project structure with fake filesystem
        project_path = Path("/test/hugo-project")

        # Create theme in custom directory
        fake_filesystem.create_file(
            project_path
            / "custom-themes"
            / "custom-theme"
            / "layouts"
            / "_default"
            / "baseof.html",
            contents="<!DOCTYPE html><html><body>Custom Location</body></html>",
        )
        fake_filesystem.create_file(
            project_path
            / "custom-themes"
            / "custom-theme"
            / "layouts"
            / "_partials"
            / "custom-header.html",
            contents="<header>Custom Theme Header</header>",
        )
        fake_filesystem.create_file(
            project_path
            / "custom-themes"
            / "custom-theme"
            / "layouts"
            / "_default"
            / "single.html",
            contents='{{ define "main" }}<main>{{ .Content }}</main>{{ end }}',
        )

        # Create project layouts directory (empty for this test)
        fake_filesystem.create_dir(project_path / "layouts")

        # MOCK HUGO CONFIG COMMAND with real captured data
        # Simplified from full captured output - key fields for theme discovery
        hugo_config_output = """baseURL = 'https://example.com'
languageCode = 'en-us'
theme = ['custom-theme']
themesDir = 'custom-themes'
title = 'Custom ThemesDir Test'

[module]
  [[module.imports]]
    path = 'custom-theme'
"""

        # Register the mock BEFORE calling discover_templates
        fake_process.register(
            ["hugo", "config"],
            stdout=hugo_config_output,
            returncode=0,
        )

        # Discover templates
        discovery = TemplateDiscovery()
        templates = discovery.discover_templates(project_path)

        # Verify mock was called
        assert fake_process.call_count(["hugo", "config"]) == 1

        # Verify theme templates were discovered from custom directory
        assert len(templates) == 3
        assert all(isinstance(t, HugoTemplate) for t in templates)

        # Check that templates are from custom-themes directory
        custom_theme_templates = [
            t for t in templates if "custom-themes" in str(t.file_path)
        ]
        assert len(custom_theme_templates) == 3

        # Verify specific template files
        template_names = [t.file_path.name for t in templates]
        assert "baseof.html" in template_names
        assert "custom-header.html" in template_names
        assert "single.html" in template_names

    def test_discover_templates_theme_with_project_override(
        self,
        fake_filesystem: FakeFilesystem,
        fake_process: FakeProcess,
    ) -> None:
        """Test that project templates override theme templates.

        Uses single theme captured data but adds project-level templates
        to verify Hugo's template resolution priority.

        Args:
            fake_filesystem: Fake filesystem fixture
            fake_process: Fake process fixture for mocking subprocess calls

        """
        # Set up project structure with fake filesystem
        project_path = Path("/test/hugo-project")

        # Create theme templates
        fake_filesystem.create_file(
            project_path
            / "themes"
            / "my-theme"
            / "layouts"
            / "_default"
            / "baseof.html",
            contents="<!DOCTYPE html><html><body>Theme Base</body></html>",
        )
        fake_filesystem.create_file(
            project_path
            / "themes"
            / "my-theme"
            / "layouts"
            / "_partials"
            / "header.html",
            contents="<header>Theme Header</header>",
        )

        # Create project templates (should be discovered first)
        fake_filesystem.create_file(
            project_path / "layouts" / "_default" / "single.html",
            contents='{{ define "main" }}<article>Project Single</article>{{ end }}',
        )
        fake_filesystem.create_file(
            project_path / "layouts" / "_partials" / "footer.html",
            contents="<footer>Project Footer</footer>",
        )

        # MOCK HUGO CONFIG COMMAND with real captured data
        # Simplified from full captured output - key fields for theme discovery
        hugo_config_output = """baseURL = 'https://example.com'
languageCode = 'en-us'
theme = ['my-theme']
themesDir = 'themes'
title = 'Single Theme Test'

[module]
  [[module.imports]]
    path = 'my-theme'
"""

        # Register the mock BEFORE calling discover_templates
        fake_process.register(
            ["hugo", "config"],
            stdout=hugo_config_output,
            returncode=0,
        )

        # Discover templates
        discovery = TemplateDiscovery()
        templates = discovery.discover_templates(project_path)

        # Verify mock was called
        assert fake_process.call_count(["hugo", "config"]) == 1

        # Verify both project and theme templates were discovered
        assert len(templates) == 4

        # Project templates should come first (higher priority)
        project_templates = [t for t in templates if "themes" not in str(t.file_path)]
        assert len(project_templates) == 2

        # Theme templates should come after
        theme_templates = [t for t in templates if "my-theme" in str(t.file_path)]
        assert len(theme_templates) == 2

        # Verify project templates appear before theme templates in list
        first_two = templates[:2]
        assert all("themes" not in str(t.file_path) for t in first_two)
