# hugo-template-dependencies

[![Release](https://img.shields.io/github/v/release/finkregh/hugo-template-dependencies)](https://img.shields.io/github/v/release/finkregh/hugo-template-dependencies)
[![Build status](https://img.shields.io/github/actions/workflow/status/finkregh/hugo-template-dependencies/main.yml?branch=main)](https://github.com/finkregh/hugo-template-dependencies/actions/workflows/main.yml?query=branch%3Amain)
[![codecov](https://codecov.io/gh/finkregh/hugo-template-dependencies/branch/main/graph/badge.svg)](https://codecov.io/gh/finkregh/hugo-template-dependencies)
[![License](https://img.shields.io/github/license/finkregh/hugo-template-dependencies)](https://img.shields.io/github/license/finkregh/hugo-template-dependencies)

**Analyze and visualize Hugo template dependencies** - A modern Python CLI tool for mapping relationships between Hugo templates, partials, shortcodes, and modules.

- **GitHub repository**: <https://github.com/finkregh/hugo-template-dependencies/>
- **Documentation**: <https://finkregh.github.io/hugo-template-dependencies/>

## What It Does

This tool analyzes Hugo static site projects to:

- 🔍 **Discover** all template files (layouts, partials, shortcodes, blocks)
- 📊 **Map dependencies** between templates using `partial`, `template`, and `block` calls
- 🏗️ **Analyze Hugo modules** and their template dependencies
- 📈 **Visualize** relationships in multiple formats (Tree, JSON, Mermaid, DOT/Graphviz)
- ⚠️ **Detect issues** like missing partials, deprecated `_internal` templates, circular dependencies

## Quick Start

### Installation

```bash
# Install from PyPI
pip install hugo-template-dependencies

# Or with uv (recommended)
uv add hugo-template-dependencies
```

### Basic Usage

```bash
# Analyze current Hugo project and show tree view
hugo-template-dependencies analyze

# Analyze specific project with JSON output
hugo-template-dependencies analyze /path/to/hugo-site --format json

# Generate Mermaid diagram and save to file
hugo-template-dependencies analyze --format mermaid --output-file dependencies.mmd

# Quiet analysis with DOT output for Graphviz
hugo-template-dependencies analyze --quiet --format dot --output-file deps.dot
```

## Example Analysis

Given a simple Hugo project structure:

```
layouts/
├── _default/
│   └── single.html
├── _partials/
│   ├── header.html
│   └── article/
│       ├── content.html
│       └── footer.html
└── index.html
```

With `single.html` containing:
```html
{{ define "main" }}
<article class="post">
    {{ partial "header.html" . }}
    <div class="content">
        {{ partial "article/content.html" . }}
    </div>
    {{ partial "article/footer.html" . }}
</article>
{{ end }}
```

### Tree Output
```
📁 Hugo Project: my-hugo-site
├── 📂 layouts/
│   ├── 📄 single.html
│   └── 📄 index.html
├── 📂 partials/
│   ├── 📄 header.html
│   ├── 📄 article/content.html
│   └── 📄 article/footer.html
```

### JSON Output (excerpt)
```json
{
  "metadata": {
    "project_path": "/path/to/my-hugo-site",
    "analysis_date": "2026-02-21T10:30:00Z",
    "template_count": 5,
    "dependency_count": 3
  },
  "templates": [
    {
      "path": "layouts/_default/single.html",
      "type": "single",
      "dependencies": [
        {
          "type": "partial",
          "target": "header.html",
          "line_number": 3,
          "context": "{{ partial \"header.html\" . }}"
        }
      ]
    }
  ]
}
```

### Mermaid Output
```mermaid
graph TD
    A["📄 single.html"] --> B["📄 header.html"]
    A --> C["📄 article/content.html"]
    A --> D["📄 article/footer.html"]

    classDef template fill:#e1f5fe
    classDef partial fill:#f3e5f5

    class A template
    class B,C,D partial
```

### Real-World Example: Hugo Documentation Site

Analysis of [gohugoio/hugoDocs](https://github.com/gohugoio/hugoDocs) — 84 templates, 48 dependencies:

```mermaid
graph TD
    builtin_single["single.html"]:::template
    builtin_home["home.html"]:::template
    builtin_list["list.html"]:::template
    builtin_404["404.html"]:::template
    builtin_list.rss["list.rss.xml"]:::template
    builtin_baseof["baseof.html"]:::template
    builtin_markup_render_link["_markup/render-link.html"]:::template
    builtin_markup_render_codeblock["_markup/render-codeblock.html"]:::template
    builtin_markup_render_blockquote["_markup/render-blockquote.html"]:::template
    builtin_markup_render_table["_markup/render-table.html"]:::template
    builtin_markup_render_passthrough["_markup/render-passthrough.html"]:::template
    builtin_shortcodes_per_lang_config_keys["_shortcodes/per-lang-config-keys.html"]
    builtin_shortcodes_code_toggle["_shortcodes/code-toggle.html"]
    builtin_shortcodes_chroma_lexers["_shortcodes/chroma-lexers.html"]
    builtin_shortcodes_img["_shortcodes/img.html"]
    builtin_shortcodes_imgproc["_shortcodes/imgproc.html"]
    builtin_shortcodes_datatable["_shortcodes/datatable.html"]
    builtin_shortcodes_include["_shortcodes/include.html"]
    builtin_shortcodes_new_in["_shortcodes/new-in.html"]
    builtin_shortcodes_glossary["_shortcodes/glossary.html"]
    builtin_shortcodes_glossary_term["_shortcodes/glossary-term.html"]
    builtin_shortcodes_deprecated_in["_shortcodes/deprecated-in.html"]
    builtin_shortcodes_syntax_highlighting_styles["_shortcodes/syntax-highlighting-styles.html"]
    builtin_shortcodes_module_mounts_note["_shortcodes/module-mounts-note.html"]
    builtin_shortcodes_list_pages_in_section["_shortcodes/list-pages-in-section.html"]
    builtin_shortcodes_quick_reference["_shortcodes/quick-reference.html"]
    builtin_shortcodes_root_configuration_keys["_shortcodes/root-configuration-keys.html"]
    builtin_shortcodes_eturl["_shortcodes/eturl.html"]
    builtin_shortcodes_newtemplatesystem["_shortcodes/newtemplatesystem.html"]
    builtin_shortcodes_hl["_shortcodes/hl.html"]
    builtin_partials_docs_functions_signatures["_partials/docs/functions-signatures.html"]:::partial
    builtin_partials_docs_functions_return_type["_partials/docs/functions-return-type.html"]:::partial
    builtin_partials_docs_functions_aliases["_partials/docs/functions-aliases.html"]:::partial
    builtin_partials_opengraph_opengraph["_partials/opengraph/opengraph.html"]:::partial
    builtin_partials_opengraph_get_featured_image["_partials/opengraph/get-featured-image.html"]:::partial
    builtin_partials_layouts_toc["_partials/layouts/toc.html"]:::partial
    builtin_partials_layouts_explorer["_partials/layouts/explorer.html"]:::partial
    builtin_partials_layouts_breadcrumbs["_partials/layouts/breadcrumbs.html"]:::partial
    builtin_partials_layouts_docsheader["_partials/layouts/docsheader.html"]:::partial
    builtin_partials_layouts_templates["_partials/layouts/templates.html"]:::partial
    builtin_partials_layouts_in_this_section["_partials/layouts/in-this-section.html"]:::partial
    builtin_partials_layouts_related["_partials/layouts/related.html"]:::partial
    builtin_partials_layouts_page_edit["_partials/layouts/page-edit.html"]:::partial
    builtin_partials_layouts_footer["_partials/layouts/footer.html"]:::partial
    builtin_partials_layouts_icons["_partials/layouts/icons.html"]:::partial
    builtin_partials_layouts_date["_partials/layouts/date.html"]:::partial
    builtin_partials_helpers_gtag["_partials/helpers/gtag.html"]:::partial
    builtin_partials_helpers_picture["_partials/helpers/picture.html"]:::partial
    builtin_partials_helpers_linkjs["_partials/helpers/linkjs.html"]:::partial
    builtin_partials_helpers_linkcss["_partials/helpers/linkcss.html"]:::partial
    builtin_partials_helpers_funcs_get_remote_data["_partials/helpers/funcs/get-remote-data.html"]:::partial
    builtin_partials_helpers_funcs_get_github_info["_partials/helpers/funcs/get-github-info.html"]:::partial
    builtin_partials_helpers_funcs_color_from_string["_partials/helpers/funcs/color-from-string.html"]:::partial
    builtin_partials_helpers_validation_validate_keywords["_partials/helpers/validation/validate-keywords.html"]:::partial
    builtin_partials_helpers_debug_list_item_metadata["_partials/helpers/debug/list-item-metadata.html"]:::partial
    builtin_partials_layouts_blocks_alert["_partials/layouts/blocks/alert.html"]:::partial
    builtin_partials_layouts_blocks_modal["_partials/layouts/blocks/modal.html"]:::partial
    builtin_partials_layouts_home_opensource["_partials/layouts/home/opensource.html"]:::partial
    builtin_partials_layouts_home_features["_partials/layouts/home/features.html"]:::partial
    builtin_partials_layouts_home_sponsors["_partials/layouts/home/sponsors.html"]:::partial
    builtin_partials_layouts_search_button["_partials/layouts/search/button.html"]:::partial
    builtin_partials_layouts_search_results["_partials/layouts/search/results.html"]:::partial
    builtin_partials_layouts_search_input["_partials/layouts/search/input.html"]:::partial
    builtin_partials_layouts_search_algolialogo["_partials/layouts/search/algolialogo.html"]:::partial
    builtin_partials_layouts_head_head_js["_partials/layouts/head/head-js.html"]:::partial
    builtin_partials_layouts_head_head["_partials/layouts/head/head.html"]:::partial
    builtin_partials_layouts_hooks_body_end["_partials/layouts/hooks/body-end.html"]:::partial
    builtin_partials_layouts_hooks_body_start["_partials/layouts/hooks/body-start.html"]:::partial
    builtin_partials_layouts_hooks_body_main_start["_partials/layouts/hooks/body-main-start.html"]:::partial
    builtin_partials_layouts_header_mobilemenu["_partials/layouts/header/mobilemenu.html"]:::partial
    builtin_partials_layouts_header_mastodon["_partials/layouts/header/mastodon.html"]:::partial
    builtin_partials_layouts_header_githubstars["_partials/layouts/header/githubstars.html"]:::partial
    builtin_partials_layouts_header_qr["_partials/layouts/header/qr.html"]:::partial
    builtin_partials_layouts_header_theme["_partials/layouts/header/theme.html"]:::partial
    builtin_partials_layouts_header_header["_partials/layouts/header/header.html"]:::partial
    builtin_partials_schema["&lt;builtin&gt;/_partials/schema.html"]:::partial
    builtin_partials_twitter_cards["&lt;builtin&gt;/_partials/twitter_cards.html"]:::partial
    builtin_single -->|includes| builtin_partials_layouts_docsheader
    builtin_single -->|includes| builtin_partials_layouts_date
    builtin_single -->|includes| builtin_partials_helpers_funcs_color_from_string
    builtin_single -->|includes| builtin_partials_docs_functions_signatures
    builtin_single -->|includes| builtin_partials_docs_functions_return_type
    builtin_single -->|includes| builtin_partials_docs_functions_aliases
    builtin_single -->|includes| builtin_partials_layouts_page_edit
    builtin_single -->|includes| builtin_partials_layouts_related
    builtin_single -->|includes| builtin_partials_layouts_toc
    builtin_single -->|includes| builtin_partials_layouts_in_this_section
    builtin_home -->|includes| builtin_partials_layouts_home_opensource
    builtin_home -->|includes| builtin_partials_layouts_home_sponsors
    builtin_home -->|includes| builtin_partials_layouts_home_features
    builtin_home -->|includes| builtin_partials_layouts_search_button
    builtin_list -->|includes| builtin_partials_layouts_docsheader
    builtin_list -->|includes| builtin_partials_layouts_date
    builtin_list -->|includes| builtin_partials_helpers_debug_list_item_metadata
    builtin_baseof -->|includes| builtin_partials_layouts_head_head_js
    builtin_baseof -->|includes| builtin_partials_helpers_linkcss
    builtin_baseof -->|includes| builtin_partials_layouts_head_head
    builtin_baseof -->|includes| builtin_partials_layouts_hooks_body_start
    builtin_baseof -->|includes| builtin_partials_layouts_header_header
    builtin_baseof -->|includes| builtin_partials_layouts_hooks_body_main_start
    builtin_baseof -->|includes| builtin_partials_layouts_icons
    builtin_baseof -->|includes| builtin_partials_layouts_templates
    builtin_baseof -->|includes| builtin_partials_layouts_footer
    builtin_baseof -->|includes| builtin_partials_layouts_hooks_body_end
    builtin_markup_render_link -->|includes| builtin_markup_render_link
    builtin_markup_render_blockquote -->|includes| builtin_partials_layouts_blocks_alert
    builtin_shortcodes_img -->|includes| builtin_shortcodes_img
    builtin_shortcodes_newtemplatesystem -->|includes| builtin_partials_layouts_blocks_alert
    builtin_partials_opengraph_opengraph -->|includes| builtin_partials_opengraph_get_featured_image
    builtin_partials_layouts_toc -->|includes| builtin_partials_layouts_toc
    builtin_partials_layouts_explorer -->|includes| builtin_partials_layouts_explorer
    builtin_partials_layouts_breadcrumbs -->|includes| builtin_partials_layouts_breadcrumbs
    builtin_partials_layouts_docsheader -->|includes| builtin_partials_layouts_breadcrumbs
    builtin_partials_layouts_footer -->|includes| builtin_partials_layouts_home_sponsors
    builtin_partials_layouts_home_opensource -->|includes| builtin_partials_helpers_picture
    builtin_partials_layouts_search_input -->|includes| builtin_partials_layouts_search_button
    builtin_partials_layouts_search_input -->|includes| builtin_partials_layouts_search_results
    builtin_partials_layouts_head_head_js -->|includes| builtin_partials_helpers_linkjs
    builtin_partials_layouts_head_head -->|includes| builtin_partials_opengraph_opengraph
    builtin_partials_layouts_head_head -->|includes| builtin_partials_schema
    builtin_partials_layouts_head_head -->|includes| builtin_partials_twitter_cards
    builtin_partials_layouts_head_head -->|includes| builtin_partials_helpers_gtag
    builtin_partials_layouts_hooks_body_end -->|includes| builtin_partials_helpers_validation_validate_keywords
    builtin_partials_layouts_header_qr -->|includes| builtin_partials_layouts_header_qr
    builtin_partials_layouts_header_qr -->|includes| builtin_partials_layouts_blocks_modal
    builtin_partials_layouts_header_header -->|includes| builtin_partials_layouts_search_input
    builtin_partials_layouts_header_header -->|includes| builtin_partials_layouts_header_theme
    builtin_partials_layouts_header_header -->|includes| builtin_partials_layouts_header_qr
    builtin_partials_layouts_header_header -->|includes| builtin_partials_layouts_header_githubstars
    builtin_partials_layouts_header_header -->|includes| builtin_partials_layouts_header_mastodon
    builtin_partials_layouts_header_header -->|includes| builtin_partials_layouts_header_mobilemenu

    subgraph Legend
        Template:::template
        Partial:::partial
        block:::block
        module:::block
    end

classDef template fill:#00af00,stroke:#01579b,stroke-width:2px
classDef partial fill:#af0000,stroke:#4a148c,stroke-width:2px
classDef block fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
classDef module fill:#fff3e0,stroke:#e65100,stroke-width:2px
```

More examples: [Docsy](examples/example.docsy.mmd) | [Blowfish](examples/example.blowfish.mmd) | [Hugo Docs](examples/example.hugo.mmd)

## Command Line Options

### Core Options

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--format` | `-f` | Output format: `tree`, `json`, `mermaid`, `dot` | `tree` |
| `--output-file` | `-o` | Save output to file | stdout |
| `--include-modules/--no-modules` | | Include Hugo module dependencies | `true` |

### Verbosity Control

| Option | Description |
|--------|-------------|
| `--quiet` / `-q` | Only output the graph (no progress/stats) |
| `--less-verbose` | Reduce output but show some progress |
| `--verbose` / `-v` | Detailed progress and statistics |
| `--debug` / `-d` | Show detailed template processing |
| `--progress/--no-progress` | Control progress bars |

### Advanced Examples

```bash
# Debug analysis with full dependency resolution details
hugo-template-dependencies analyze --debug --verbose

# Generate DOT file and render with Graphviz
hugo-template-dependencies analyze --format dot -o deps.dot
dot -Tpng deps.dot -o dependencies.png

# Analyze only builtin templates (skip Hugo modules)
hugo-template-dependencies analyze --no-modules

# Pipeline-friendly JSON output
hugo-template-dependencies analyze --quiet --format json | jq '.templates[].dependencies'
```

## Output Formats

### 🌳 Tree Format
Human-readable hierarchical view of templates organized by type.

**Best for**: Quick overview, command-line exploration

### 📋 JSON Format
Structured data with complete dependency information, metadata, and statistics.

**Best for**: Programmatic processing, CI/CD integration, detailed analysis

**Schema includes**:
- Template metadata (path, type, source)
- Full dependency chains with line numbers and context
- Error and warning reports
- Project statistics

### 🕸️ Mermaid Format
Diagram markup for creating dependency graphs.

**Best for**: Documentation, visual presentations, GitHub README diagrams

**Features**:
- Color-coded nodes by template type
- Styled edges for different dependency types
- Responsive layout options

### 🔗 DOT Format
Graphviz-compatible directed graph markup.

**Best for**: Complex visualizations, large projects, publication-quality diagrams

**Supports**:
- Clustered layouts by template type
- Custom styling and themes
- Export to PNG, SVG, PDF via Graphviz

## Understanding Dependencies

The tool analyzes several types of Hugo template dependencies:

### Partial Dependencies
```html
{{ partial "header.html" . }}
{{ partial "article/content.html" (dict "style" "compact") }}
```

### Template Dependencies
```html
{{ template "_internal/pagination.html" . }}
{{ template "partials/sidebar.html" . }}
```

### Block Dependencies
```html
{{ block "main" . }}{{ end }}
{{ block "sidebar" . }}{{ end }}
```

### Conditional Dependencies
```html
{{ if .Params.showHeader }}
    {{ partial "header.html" . }}
{{ end }}
```
*Detected as optional dependencies*

## Hugo Module Support

Automatically discovers and analyzes:
- Module configuration from `hugo.toml`/`config.yaml`
- Template dependencies across modules
- Module replacement mappings
- Version-specific template paths

## Hugo Builtin Templates Reference

The package includes a comprehensive reference of Hugo's builtin templates (partials, shortcodes, and default layouts) available for use in any Hugo project.

### Accessing Builtin Templates

```python
from hugo_template_dependencies import get_builtin_templates, get_template_by_name, BUILTIN_TEMPLATES

# Get all builtin templates
all_templates = get_builtin_templates()

# Get templates by category
partials = get_builtin_templates("partials")
shortcodes = get_builtin_templates("shortcodes") 
markup = get_builtin_templates("markup")

# Find specific template (works with legacy names too)
disqus = get_template_by_name("disqus.html")
legacy = get_template_by_name("_internal/disqus.html")  # Same template

# Access the complete list directly
print(f"Hugo has {len(BUILTIN_TEMPLATES)} builtin templates")
```

### Template Categories

| Category | Description | Examples |
|----------|-------------|----------|
| **partials** | Reusable template components | `disqus.html`, `google_analytics.html`, `opengraph.html` |
| **shortcodes** | Content shortcode templates | `figure.html`, `youtube.html`, `gist.html`, `qr.html` |  
| **markup** | Rendering hook templates | `render-image.html`, `render-link.html`, `render-codeblock-goat.html` |
| **server** | Server-side templates | `error.html` |
| **layouts** | Core layout templates | `alias.html`, `sitemap.xml`, `robots.txt` |

### Template Reference Source

The builtin templates list is generated from the official Hugo source code:
- **Source**: [Hugo embedded templates](https://github.com/gohugoio/hugo/tree/v0.156.0/tpl/tplimpl/embedded/templates)
- **Location**: `src/hugo_template_dependencies/builtin_templates.py`
- **Version**: Hugo v0.156.0 (release)
- **Generated**: 2026-02-22 from Hugo commit `9d914726d`
- **Templates**: 36 total (7 partials, 16 shortcodes, 4 markup hooks, 1 server, 8 layouts)

### What's New in v0.156.0

Hugo v0.156.0 introduced several new builtin templates:
- **QR Code**: `qr.html` shortcode for generating QR codes
- **Privacy-friendly embeds**: `*_simple.html` variants for social media (`instagram_simple.html`, `x_simple.html`, etc.)
- **Enhanced markup**: New `render-table.html` and `render-codeblock-goat.html` rendering hooks
- **Details shortcode**: `details.html` for collapsible HTML5 details/summary elements
- **Helper functions**: `get-page-images.html` for extracting page images

Removed in v0.156.0:
- `google_analytics_async.html` (async GA tracking removed)
- `x_cards.html` (X Cards partial consolidated) 
- Most `_default/` templates moved to theme-specific implementations

### Legacy Template Support

The reference includes legacy `_internal/` template names that were deprecated in Hugo v0.146.0+:

```python
# These are equivalent:
new_style = get_template_by_name("disqus.html")
legacy_style = get_template_by_name("_internal/disqus.html")

# Template object includes both current and legacy names:
template = get_template_by_name("disqus.html")
print(f"Current: {template.name}")              # "disqus.html"  
print(f"Legacy: {template.legacy_aliases}")     # ["_internal/disqus.html"]
```

This reference helps with:
- **Dependency analysis**: Understanding what builtin templates exist
- **Migration support**: Mapping deprecated `_internal/` names to current equivalents  
- **Template documentation**: Comprehensive list with descriptions
- **IDE integration**: Autocomplete and validation for Hugo template names

## Error Detection

Identifies common issues:

- **Missing partials**: Referenced but not found
- **Deprecated templates**: `_internal` templates removed in Hugo v0.146.0+
- **Circular dependencies**: Templates that reference each other
- **Invalid paths**: Malformed partial/template paths
- **Module resolution**: Missing or misconfigured modules

## Development

### Setup

```bash
# Clone and set up development environment
git clone https://github.com/finkregh/hugo-template-dependencies.git
cd hugo-template-dependencies
make install
```

### Testing

```bash
# Run all tests
make test

# Run tests with coverage
uv run pytest --cov

# Test specific functionality
uv run pytest tests/unit/test_template_parser.py -v

# Multi-Python testing with nox
make nox-test
```

### Code Quality

```bash
# Run all quality checks
make check

# Individual checks
uv run ruff check          # Linting
uv run ruff format         # Formatting
uv run ty check           # Type checking
uv run pre-commit run -a  # Pre-commit hooks
```

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make changes and add tests
4. Run quality checks: `make check`
5. Submit a pull request

## Requirements

- **Python**: 3.10+
- **Hugo project**: Any version (tool is read-only)
- **Dependencies**: typer, rich, networkx, graphviz

## License

MIT License - see [LICENSE](LICENSE) for details.

---

Repository initiated with [fpgmaas/cookiecutter-uv](https://github.com/fpgmaas/cookiecutter-uv).
