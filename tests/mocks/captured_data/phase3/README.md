# Phase 3: Integration Test Hugo Output Captures

This directory contains **REAL** Hugo command output captured for Phase 3 integration tests.

## Capture Metadata

- **Capture Date:** 2026-02-24
- **Hugo Version:** v0.156.0+extended+withdeploy darwin/arm64 BuildDate=2026-02-18T16:39:55Z VendorInfo=Homebrew
- **Command Used:** `hugo config`
- **Purpose:** Integration tests for CLI and pipeline functionality

## Captured Scenarios

### 1. Real World Complex Project

**Mock Directory:** `tests/mocks/real_world_complex/`

**Description:** A complex real-world Hugo site structure based on the Blowfish theme pattern. Contains nested partials across multiple directories (article/, meta/, analytics/, shared/).

**Files:**
- `phase3_real_world_complex_stdout.txt` - Hugo config output (12,991 bytes)
- `phase3_real_world_complex_stderr.txt` - Empty (no warnings/errors)
- `phase3_real_world_complex_exitcode.txt` - Exit code: 0 (success)

**Test Files Using This Capture:**
- `tests/integration/test_cli_real_world.py::TestCLIRealWorldComplex::test_analyze_real_world_complex_mermaid`
- `tests/integration/test_cli_real_world.py::TestCLIRealWorldComplex::test_analyze_real_world_complex_json`
- `tests/integration/test_cli_real_world.py::TestCLIRealWorldComplex::test_analyze_real_world_complex_dot`
- `tests/integration/test_cli_real_world.py::TestCLIRealWorldComplex::test_analyze_real_world_complex_verbose`
- `tests/integration/test_cli_real_world.py::TestCLIRealWorldComplex::test_analyze_real_world_complex_no_modules`

**Key Configuration:**
- Base URL: https://example.com/
- Language: en-us
- Theme: [] (no external themes)
- Layouts: Project-level layouts only

### 2. Nested Partial Chain

**Mock Directory:** `tests/mocks/nested_partial_chain/`

**Description:** Tests deeply nested partial dependencies where partials call other partials in a chain.

**Files:**
- `phase3_nested_partial_chain_stdout.txt` - Hugo config output (12,963 bytes)
- `phase3_nested_partial_chain_stderr.txt` - Empty (no warnings/errors)
- `phase3_nested_partial_chain_exitcode.txt` - Exit code: 0 (success)

**Test Files Using This Capture:**
- Integration tests that verify nested partial resolution
- Pipeline tests for dependency chain analysis

**Key Configuration:**
- Base URL: https://example.com/
- Language: en-us
- Theme: [] (no external themes)
- Layouts: Project-level layouts with nested partials

### 3. Single Theme Test

**Mock Directory:** `tests/mocks/single_theme_test/`

**Description:** Tests Hugo site with a single theme. Validates theme template discovery and partial resolution from theme directories.

**Files:**
- `phase3_single_theme_stdout.txt` - Hugo config output (12,962 bytes)
- `phase3_single_theme_stderr.txt` - Empty (no warnings/errors)
- `phase3_single_theme_exitcode.txt` - Exit code: 0 (success)

**Test Files Using This Capture:**
- `tests/integration/test_pipeline_core.py` - Pipeline tests with theme support
- `tests/integration/test_pipeline_formats.py` - Format output tests with themes

**Key Configuration:**
- Base URL: https://example.com
- Language: en-us
- Theme: ['my-theme']
- Theme Directory: themes/my-theme/

### 4. Multiple Themes Test

**Mock Directory:** `tests/mocks/multiple_themes_test/`

**Description:** Tests Hugo site with multiple themes in cascade order. Validates theme override behavior and template precedence.

**Files:**
- `phase3_multiple_themes_stdout.txt` - Hugo config output (13,040 bytes)
- `phase3_multiple_themes_stderr.txt` - Empty (no warnings/errors)
- `phase3_multiple_themes_exitcode.txt` - Exit code: 0 (success)

**Test Files Using This Capture:**
- Integration tests for theme cascade behavior
- Tests validating template override precedence

**Key Configuration:**
- Base URL: https://example.com
- Language: en-us
- Theme: ['override-theme', 'base-theme']
- Theme Directories: themes/override-theme/, themes/base-theme/

## Capture Process

All captures were performed using the following methodology:

```bash
# For each mock directory:
cd tests/mocks/<directory_name>
hugo config > /tmp/phase3_<directory_name>_stdout.txt 2> /tmp/phase3_<directory_name>_stderr.txt
echo $? > /tmp/phase3_<directory_name>_exitcode.txt

# Move to permanent location:
mv /tmp/phase3_*.txt tests/mocks/captured_data/phase3/
```

## Hugo Config Output Structure

Each stdout file contains the complete Hugo configuration in TOML format, including:

- **Directory paths:** archetypedir, assetdir, contentdir, datadir, layoutdir, etc.
- **Site settings:** baseurl, languagecode, title, theme
- **Build settings:** environment, defaultoutputformat, publishdir
- **Cache settings:** cachedir location
- **Content settings:** defaultcontentlanguage, summarylength
- **Additional parameters:** From [params] section in hugo.toml

## Usage in Tests

### Loading Captured Data

```python
from pathlib import Path

def test_with_hugo_config(fake_process: FakeProcess) -> None:
    """Test using captured Hugo config output."""
    # Load REAL captured data
    capture_dir = Path("tests/mocks/captured_data/phase3")
    hugo_stdout = (capture_dir / "phase3_real_world_complex_stdout.txt").read_text()
    hugo_stderr = (capture_dir / "phase3_real_world_complex_stderr.txt").read_text()
    hugo_exitcode = int((capture_dir / "phase3_real_world_complex_exitcode.txt").read_text().strip())
    
    # Register with fake_process
    fake_process.register(
        ["hugo", "config"],
        stdout=hugo_stdout,
        stderr=hugo_stderr,
        returncode=hugo_exitcode,
    )
    
    # Run test...
```

### Test Scenarios Covered

1. **CLI Integration Tests:**
   - Analyze command with different output formats (JSON, Mermaid, DOT)
   - Quiet mode vs verbose mode
   - Module resolution with --include-modules flag
   - Error handling and graceful degradation

2. **Pipeline Tests:**
   - Complete analysis pipeline from discovery to output
   - Dependency resolution accuracy
   - Conditional dependency detection
   - Empty project handling

3. **Format Output Tests:**
   - JSON format validation
   - Mermaid diagram generation
   - DOT/Graphviz format
   - CLI integration with subprocess

## Verification

All captured data has been verified:

✅ **Stdout files:** Contain complete Hugo config output in TOML format
✅ **Stderr files:** Empty (no warnings or errors during capture)
✅ **Exit codes:** All 0 (successful execution)
✅ **File sizes:** Range from 12,962 to 13,040 bytes (reasonable config size)
✅ **Content validity:** All files contain valid TOML configuration data

## Notes

- All captures are from **REAL Hugo command execution** - no fabricated data
- Stderr files are empty because Hugo config command produces no warnings for these simple test configurations
- Exit codes are all 0, indicating successful command execution
- The slight variations in file sizes are due to different theme configurations and parameters
- These captures support integration tests that previously required Hugo to be installed
- Tests can now run in CI/CD environments without Hugo binary

## Related Documentation

- [Phase 3 Implementation Plan](../../../plans/phase-3-integration-tests-mocking.md)
- [Hugo Command Mocking Plan](../../../plans/fake-process-hugo-mocking-plan.md)
- [Phase 1 Captures](../phase1/README.md)
- [Phase 2 Captures](../phase2/README.md)
