# Phase 2: Template Discovery Test Captured Data

This directory contains real Hugo command output captured for Phase 2 of the Hugo mocking implementation plan.

## Capture Details

- **Date:** 2026-02-24
- **Hugo Version:** v0.156.0+extended+withdeploy darwin/arm64 BuildDate=2026-02-18T16:39:55Z VendorInfo=Homebrew
- **Command:** `hugo config`
- **Purpose:** Theme-based template discovery testing

## Captured Scenarios

### 1. Single Theme (`phase2_single_theme_*.txt`)

**Source:** `tests/mocks/single_theme_test/`

**Configuration:**
```toml
theme = "my-theme"
themesDir = "themes"
```

**Theme Structure:**
```
themes/my-theme/
├── layouts/
│   ├── _default/
│   │   └── baseof.html
│   └── _partials/
│       ├── header.html
│       ├── footer.html
│       └── navigation.html
```

**Key Fields in Output:**
- `theme = ['my-theme']`
- `themesDir = 'themes'`
- `module.imports[0].path = 'my-theme'`

### 2. Multiple Themes (`phase2_multiple_themes_*.txt`)

**Source:** `tests/mocks/multiple_themes_test/`

**Configuration:**
```toml
theme = ["override-theme", "base-theme"]
themesDir = "themes"
```

**Theme Structure:**
```
themes/
├── base-theme/
│   ├── layouts/
│   │   ├── _default/
│   │   │   └── baseof.html
│   │   └── _partials/
│   │       ├── base-header.html
│   │       └── base-footer.html
└── override-theme/
    ├── layouts/
    │   ├── _default/
    │   │   └── single.html
    │   └── _partials/
    │       └── override-content.html
```

**Key Fields in Output:**
- `theme = ['override-theme', 'base-theme']`
- `themesDir = 'themes'`
- `module.imports[0].path = 'override-theme'`
- `module.imports[1].path = 'base-theme'`

**Note:** Hugo's theme cascade means templates from `override-theme` take precedence over `base-theme`.

### 3. Custom ThemesDir (`phase2_custom_dir_*.txt`)

**Source:** `tests/mocks/custom_themes_dir/`

**Configuration:**
```toml
theme = "custom-theme"
themesDir = "custom-themes"
```

**Theme Structure:**
```
custom-themes/custom-theme/
├── layouts/
│   ├── _default/
│   │   ├── baseof.html
│   │   └── single.html
│   └── _partials/
│       └── custom-header.html
```

**Key Fields in Output:**
- `theme = ['custom-theme']`
- `themesDir = 'custom-themes'`
- `module.imports[0].path = 'custom-theme'`

**Note:** Demonstrates Hugo's ability to use a custom directory for themes instead of the default `themes/` directory.

## Files

- `phase2_single_theme_stdout.txt` - Full Hugo config output for single theme scenario
- `phase2_single_theme_stderr.txt` - Standard error (empty)
- `phase2_single_theme_exitcode.txt` - Exit code (0)
- `phase2_multiple_themes_stdout.txt` - Full Hugo config output for multiple themes scenario
- `phase2_multiple_themes_stderr.txt` - Standard error (empty)
- `phase2_multiple_themes_exitcode.txt` - Exit code (0)
- `phase2_custom_dir_stdout.txt` - Full Hugo config output for custom themesDir scenario
- `phase2_custom_dir_stderr.txt` - Standard error (empty)
- `phase2_custom_dir_exitcode.txt` - Exit code (0)
- `phase2_capture_log.txt` - Capture metadata (date, Hugo version)

## Usage in Tests

The captured data is used in [`tests/test_template_discovery.py`](../../../test_template_discovery.py) in the `TestThemeDiscovery` class.

**Example:**

```python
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
    """
    # Setup fake filesystem with theme templates
    project_path = Path("/test/hugo-project")
    fake_filesystem.create_file(
        project_path / "themes" / "my-theme" / "layouts" / "_default" / "baseof.html",
        contents='<!DOCTYPE html><html><body>{{ block "main" . }}{{ end }}</body></html>',
    )
    
    # Mock hugo config with simplified captured data
    hugo_config_output = """baseURL = 'https://example.com'
theme = ['my-theme']
themesDir = 'themes'

[module]
  [[module.imports]]
    path = 'my-theme'
"""
    
    fake_process.register(
        ["hugo", "config"],
        stdout=hugo_config_output,
        returncode=0,
    )
    
    # Test template discovery
    discovery = TemplateDiscovery()
    templates = discovery.discover_templates(project_path)
    
    assert fake_process.call_count(["hugo", "config"]) == 1
    assert len(templates) == 1
```

**Note:** Tests use simplified versions of the captured data (key fields only) embedded directly in the test code to avoid fake filesystem issues. The full captured files are preserved for reference and documentation.

## Re-capturing Data

If Hugo's output format changes or you need to update the captured data:

```bash
# Single theme
cd tests/mocks/single_theme_test
hugo config > ../captured_data/phase2/phase2_single_theme_stdout.txt 2> ../captured_data/phase2/phase2_single_theme_stderr.txt
echo $? > ../captured_data/phase2/phase2_single_theme_exitcode.txt

# Multiple themes
cd ../multiple_themes_test
hugo config > ../captured_data/phase2/phase2_multiple_themes_stdout.txt 2> ../captured_data/phase2/phase2_multiple_themes_stderr.txt
echo $? > ../captured_data/phase2/phase2_multiple_themes_exitcode.txt

# Custom themesDir
cd ../custom_themes_dir
hugo config > ../captured_data/phase2/phase2_custom_dir_stdout.txt 2> ../captured_data/phase2/phase2_custom_dir_stderr.txt
echo $? > ../captured_data/phase2/phase2_custom_dir_exitcode.txt

# Update capture log
cd ../captured_data/phase2
echo "Phase 2 captures completed on $(date)" > phase2_capture_log.txt
echo "Hugo version: $(hugo version)" >> phase2_capture_log.txt
```

## Related Documentation

- [Phase 2 Plan](../../../../plans/phase-2-template-discovery-mocking.md)
- [Main Mocking Plan](../../../../plans/fake-process-hugo-mocking-plan.md)
- [Phase 1 Summary](../phase1/IMPLEMENTATION_SUMMARY.md)
- [Template Discovery Source](../../../../src/hugo_template_dependencies/analyzer/template_discovery.py)
