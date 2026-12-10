"""Tests for builtin template resolution functionality."""

from __future__ import annotations

from pathlib import Path

from hugo_template_dependencies.builtin_templates import (
    get_builtin_templates,
    get_template_by_name,
)
from hugo_template_dependencies.graph.hugo_graph import HugoTemplate, TemplateType


class TestBuiltinTemplates:
    """Test builtin template lookup and resolution."""

    def test_get_template_by_name_twitter_cards(self) -> None:
        """Test that twitter_cards.html is found in builtin templates."""
        template = get_template_by_name("twitter_cards.html")
        assert template is not None
        assert template.name == "twitter_cards.html"
        assert template.path == "_partials/twitter_cards.html"
        assert template.category == "partials"

    def test_get_template_by_name_schema(self) -> None:
        """Test that schema.html is found in builtin templates."""
        template = get_template_by_name("schema.html")
        assert template is not None
        assert template.name == "schema.html"
        assert template.path == "_partials/schema.html"
        assert template.category == "partials"

    def test_get_template_by_name_opengraph(self) -> None:
        """Test that opengraph.html is found in builtin templates."""
        template = get_template_by_name("opengraph.html")
        assert template is not None
        assert template.name == "opengraph.html"
        assert template.path == "_partials/opengraph.html"
        assert template.category == "partials"

    def test_get_template_by_name_legacy_alias(self) -> None:
        """Test that legacy _internal aliases still work."""
        template = get_template_by_name("_internal/twitter_cards.html")
        assert template is not None
        assert template.name == "twitter_cards.html"
        assert "_internal/twitter_cards.html" in template.legacy_aliases

    def test_get_template_by_name_not_found(self) -> None:
        """Test that non-existent templates return None."""
        template = get_template_by_name("nonexistent.html")
        assert template is None

    def test_get_builtin_templates_partials(self) -> None:
        """Test filtering builtin templates by category."""
        partials = get_builtin_templates("partials")
        assert len(partials) > 0
        assert all(t.category == "partials" for t in partials)
        # Verify key partials are present
        partial_names = {t.name for t in partials}
        assert "twitter_cards.html" in partial_names
        assert "schema.html" in partial_names
        assert "opengraph.html" in partial_names

    def test_get_builtin_templates_shortcodes(self) -> None:
        """Test filtering builtin templates by shortcodes category."""
        shortcodes = get_builtin_templates("shortcodes")
        assert len(shortcodes) > 0
        assert all(t.category == "shortcodes" for t in shortcodes)

    def test_get_builtin_templates_all(self) -> None:
        """Test getting all builtin templates."""
        all_templates = get_builtin_templates()
        assert len(all_templates) > 0
        # Should have multiple categories
        categories = {t.category for t in all_templates}
        assert "partials" in categories
        assert "shortcodes" in categories


class TestBuiltinTemplateIntegration:
    """Test builtin template integration with HugoTemplate."""

    def test_create_builtin_placeholder_partial(self) -> None:
        """Test creating a builtin template placeholder for a partial."""
        builtin_info = get_template_by_name("twitter_cards.html")
        assert builtin_info is not None

        template_type = (
            TemplateType.PARTIAL
            if builtin_info.category == "partials"
            else (
                TemplateType.SHORTCODE
                if builtin_info.category == "shortcodes"
                else TemplateType.TEMPLATE
            )
        )

        placeholder = HugoTemplate(
            file_path=Path(f"<builtin>/{builtin_info.path}"),
            template_type=template_type,
            dependencies=[],
            source="builtin",
        )

        assert placeholder.template_type == TemplateType.PARTIAL
        assert placeholder.source == "builtin"
        assert "<builtin>/_partials/twitter_cards.html" in str(placeholder.file_path)

    def test_create_builtin_placeholder_shortcode(self) -> None:
        """Test creating a builtin template placeholder for a shortcode."""
        builtin_info = get_template_by_name("figure.html")
        assert builtin_info is not None

        template_type = (
            TemplateType.PARTIAL
            if builtin_info.category == "partials"
            else (
                TemplateType.SHORTCODE
                if builtin_info.category == "shortcodes"
                else TemplateType.TEMPLATE
            )
        )

        placeholder = HugoTemplate(
            file_path=Path(f"<builtin>/{builtin_info.path}"),
            template_type=template_type,
            dependencies=[],
            source="builtin",
        )

        assert placeholder.template_type == TemplateType.SHORTCODE
        assert placeholder.source == "builtin"
        assert "<builtin>/_shortcodes/figure.html" in str(placeholder.file_path)

    def test_builtin_template_node_id(self) -> None:
        """Test that builtin templates have proper node IDs."""
        builtin_info = get_template_by_name("schema.html")
        assert builtin_info is not None

        placeholder = HugoTemplate(
            file_path=Path(f"<builtin>/{builtin_info.path}"),
            template_type=TemplateType.PARTIAL,
            dependencies=[],
            source="builtin",
        )

        # Node ID should be the file path as string
        assert placeholder.node_id == "<builtin>/_partials/schema.html"
