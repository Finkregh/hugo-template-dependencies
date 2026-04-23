"""Hugo Builtin Templates Reference.

This module contains a comprehensive list of all Hugo builtin templates
that are available for use with the `partial` function or other template operations.

Generated from Hugo source code at:
- Repository: https://github.com/gohugoio/hugo
- Source: tpl/tplimpl/embedded/templates/
- Version: v0.156.0
- Commit: 9d914726d (release commit)
- Date: 2026-02-22

Templates are organized by category and include both current names and legacy aliases.
"""

from __future__ import annotations

from typing import NamedTuple

__all__ = ["BUILTIN_TEMPLATES", "BuiltinTemplate", "get_builtin_templates"]


class BuiltinTemplate(NamedTuple):
    """Represents a Hugo builtin template.

    Args:
        name: Template name as used in partial calls (e.g., "disqus.html")
        path: Full internal path (e.g., "_partials/disqus.html")
        category: Template category (partials, shortcodes, etc.)
        description: Brief description of template purpose
        legacy_aliases: List of deprecated names that still work

    """

    name: str
    path: str
    category: str
    description: str
    legacy_aliases: list[str]


# Hugo Builtin Templates (v0.156.0)
# Source: https://github.com/gohugoio/hugo/tree/v0.156.0/tpl/tplimpl/embedded/templates
# Generated: 2026-02-22 from v0.156.0 release
BUILTIN_TEMPLATES: list[BuiltinTemplate] = [
    # Partials (_partials/)
    BuiltinTemplate(
        name="disqus.html",
        path="_partials/disqus.html",
        category="partials",
        description="Disqus comments integration",
        legacy_aliases=["_internal/disqus.html"],
    ),
    BuiltinTemplate(
        name="google_analytics.html",
        path="_partials/google_analytics.html",
        category="partials",
        description="Google Analytics tracking code (gtag.js)",
        legacy_aliases=["_internal/google_analytics.html"],
    ),
    BuiltinTemplate(
        name="opengraph.html",
        path="_partials/opengraph.html",
        category="partials",
        description="Open Graph meta tags for social media",
        legacy_aliases=["_internal/opengraph.html"],
    ),
    BuiltinTemplate(
        name="pagination.html",
        path="_partials/pagination.html",
        category="partials",
        description="Pagination navigation links",
        legacy_aliases=["_internal/pagination.html"],
    ),
    BuiltinTemplate(
        name="schema.html",
        path="_partials/schema.html",
        category="partials",
        description="JSON-LD structured data markup",
        legacy_aliases=["_internal/schema.html"],
    ),
    BuiltinTemplate(
        name="twitter_cards.html",
        path="_partials/twitter_cards.html",
        category="partials",
        description="Twitter Cards meta tags",
        legacy_aliases=["_internal/twitter_cards.html"],
    ),
    # Partials Functions (_partials/_funcs/)
    BuiltinTemplate(
        name="get-page-images.html",
        path="_partials/_funcs/get-page-images.html",
        category="partials",
        description="Extract images from page content",
        legacy_aliases=[],
    ),
    # Server Templates (_server/)
    BuiltinTemplate(
        name="error.html",
        path="_server/error.html",
        category="server",
        description="Server error page template",
        legacy_aliases=[],
    ),
    # Shortcodes (_shortcodes/)
    BuiltinTemplate(
        name="1__h_simple_assets.html",
        path="_shortcodes/1__h_simple_assets.html",
        category="shortcodes",
        description="Simple assets handling shortcode",
        legacy_aliases=[],
    ),
    BuiltinTemplate(
        name="comment.html",
        path="_shortcodes/comment.html",
        category="shortcodes",
        description="Comment block shortcode",
        legacy_aliases=[],
    ),
    BuiltinTemplate(
        name="details.html",
        path="_shortcodes/details.html",
        category="shortcodes",
        description="HTML5 details/summary collapsible content",
        legacy_aliases=[],
    ),
    BuiltinTemplate(
        name="figure.html",
        path="_shortcodes/figure.html",
        category="shortcodes",
        description="HTML5 figure element with caption",
        legacy_aliases=["_internal/shortcodes/figure.html"],
    ),
    BuiltinTemplate(
        name="gist.html",
        path="_shortcodes/gist.html",
        category="shortcodes",
        description="GitHub Gist embedding",
        legacy_aliases=["_internal/shortcodes/gist.html"],
    ),
    BuiltinTemplate(
        name="highlight.html",
        path="_shortcodes/highlight.html",
        category="shortcodes",
        description="Code syntax highlighting",
        legacy_aliases=["_internal/shortcodes/highlight.html"],
    ),
    BuiltinTemplate(
        name="instagram.html",
        path="_shortcodes/instagram.html",
        category="shortcodes",
        description="Instagram post embedding",
        legacy_aliases=["_internal/shortcodes/instagram.html"],
    ),
    BuiltinTemplate(
        name="instagram_simple.html",
        path="_shortcodes/instagram_simple.html",
        category="shortcodes",
        description="Instagram simple embedding (privacy-friendly)",
        legacy_aliases=[],
    ),
    BuiltinTemplate(
        name="param.html",
        path="_shortcodes/param.html",
        category="shortcodes",
        description="Parameter value display",
        legacy_aliases=["_internal/shortcodes/param.html"],
    ),
    BuiltinTemplate(
        name="qr.html",
        path="_shortcodes/qr.html",
        category="shortcodes",
        description="QR code generation",
        legacy_aliases=[],
    ),
    BuiltinTemplate(
        name="ref.html",
        path="_shortcodes/ref.html",
        category="shortcodes",
        description="Cross-reference link generation",
        legacy_aliases=["_internal/shortcodes/ref.html"],
    ),
    BuiltinTemplate(
        name="relref.html",
        path="_shortcodes/relref.html",
        category="shortcodes",
        description="Relative cross-reference link generation",
        legacy_aliases=["_internal/shortcodes/relref.html"],
    ),
    BuiltinTemplate(
        name="twitter.html",
        path="_shortcodes/twitter.html",
        category="shortcodes",
        description="Twitter embedding (deprecated, use x.html)",
        legacy_aliases=[
            "_shortcodes/tweet.html",
            "_internal/shortcodes/twitter.html",
            "_internal/shortcodes/tweet.html",
        ],
    ),
    BuiltinTemplate(
        name="twitter_simple.html",
        path="_shortcodes/twitter_simple.html",
        category="shortcodes",
        description="Twitter simple embedding (privacy-friendly, deprecated)",
        legacy_aliases=[],
    ),
    BuiltinTemplate(
        name="vimeo.html",
        path="_shortcodes/vimeo.html",
        category="shortcodes",
        description="Vimeo video embedding",
        legacy_aliases=["_internal/shortcodes/vimeo.html"],
    ),
    BuiltinTemplate(
        name="vimeo_simple.html",
        path="_shortcodes/vimeo_simple.html",
        category="shortcodes",
        description="Vimeo simple embedding (privacy-friendly)",
        legacy_aliases=[],
    ),
    BuiltinTemplate(
        name="x.html",
        path="_shortcodes/x.html",
        category="shortcodes",
        description="X (formerly Twitter) post embedding",
        legacy_aliases=["_internal/shortcodes/x.html"],
    ),
    BuiltinTemplate(
        name="x_simple.html",
        path="_shortcodes/x_simple.html",
        category="shortcodes",
        description="X (formerly Twitter) simple embedding (privacy-friendly)",
        legacy_aliases=[],
    ),
    BuiltinTemplate(
        name="youtube.html",
        path="_shortcodes/youtube.html",
        category="shortcodes",
        description="YouTube video embedding",
        legacy_aliases=["_internal/shortcodes/youtube.html"],
    ),
    # Markup Rendering Hooks (_markup/)
    BuiltinTemplate(
        name="render-codeblock-goat.html",
        path="_markup/render-codeblock-goat.html",
        category="markup",
        description="GoAT ASCII diagram rendering hook",
        legacy_aliases=[],
    ),
    BuiltinTemplate(
        name="render-image.html",
        path="_markup/render-image.html",
        category="markup",
        description="Image rendering hook",
        legacy_aliases=["_markup/image.html"],
    ),
    BuiltinTemplate(
        name="render-link.html",
        path="_markup/render-link.html",
        category="markup",
        description="Link rendering hook",
        legacy_aliases=["_markup/link.html"],
    ),
    BuiltinTemplate(
        name="render-table.html",
        path="_markup/render-table.html",
        category="markup",
        description="Table rendering hook",
        legacy_aliases=[],
    ),
    # Root Level Templates
    BuiltinTemplate(
        name="alias.html",
        path="alias.html",
        category="layouts",
        description="Alias redirect template",
        legacy_aliases=[],
    ),
    BuiltinTemplate(
        name="robots.txt",
        path="robots.txt",
        category="layouts",
        description="Robots.txt template",
        legacy_aliases=[],
    ),
    BuiltinTemplate(
        name="rss.xml",
        path="rss.xml",
        category="layouts",
        description="RSS feed template",
        legacy_aliases=[],
    ),
    BuiltinTemplate(
        name="sitemap.xml",
        path="sitemap.xml",
        category="layouts",
        description="Sitemap template",
        legacy_aliases=[],
    ),
    BuiltinTemplate(
        name="sitemapindex.xml",
        path="sitemapindex.xml",
        category="layouts",
        description="Sitemap index template",
        legacy_aliases=[],
    ),
]


def get_builtin_templates(category: str | None = None) -> list[BuiltinTemplate]:
    """Get builtin templates, optionally filtered by category.

    Args:
        category: Filter by category (partials, shortcodes, markup, server, layouts)

    Returns:
        List of BuiltinTemplate objects

    Example:
        >>> partials = get_builtin_templates("partials")
        >>> all_templates = get_builtin_templates()

    """
    if category is None:
        return BUILTIN_TEMPLATES.copy()

    return [t for t in BUILTIN_TEMPLATES if t.category == category]


def get_template_by_name(name: str) -> BuiltinTemplate | None:
    """Get a builtin template by name or alias.

    Args:
        name: Template name or legacy alias

    Returns:
        BuiltinTemplate if found, None otherwise

    Example:
        >>> template = get_template_by_name("disqus.html")
        >>> legacy = get_template_by_name("_internal/disqus.html")  # Same template

    """
    # Check by primary name
    for template in BUILTIN_TEMPLATES:
        if template.name == name:
            return template

    # Check by legacy aliases
    for template in BUILTIN_TEMPLATES:
        if name in template.legacy_aliases:
            return template

    return None
