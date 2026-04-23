# Phase 1: Captured Hugo Config Output

This directory contains real Hugo command output captured for use in mocked tests.

## Capture Details

- **Date:** 2026-02-23 17:27:57 CET
- **Hugo Version:** hugo v0.156.0+extended+withdeploy darwin/arm64 BuildDate=2026-02-18T16:39:55Z VendorInfo=Homebrew
- **Command:** `hugo config`
- **Working Directory:** `tests/mocks/{scenario_name}/`

## Captured Scenarios

### 1. Basic Module Test
- **Directory:** `tests/mocks/basic_module_test/`
- **Config:** Minimal Hugo config with no modules
- **Files:**
  - `phase1_basic_stdout.txt` - Full Hugo config output
  - `phase1_basic_stderr.txt` - Empty (no errors)
  - `phase1_basic_exitcode.txt` - Exit code: 0

### 2. Module With Replacements
- **Directory:** `tests/mocks/module_with_replacements/`
- **Config:** Minimal Hugo config with no modules (for testing replacement logic)
- **Files:**
  - `phase1_replacements_stdout.txt` - Full Hugo config output
  - `phase1_replacements_stderr.txt` - Empty (no errors)
  - `phase1_replacements_exitcode.txt` - Exit code: 0

### 3. Multiple Modules
- **Directory:** `tests/mocks/multiple_modules/`
- **Config:** Minimal Hugo config with no modules (for testing multiple module resolution)
- **Files:**
  - `phase1_multiple_stdout.txt` - Full Hugo config output
  - `phase1_multiple_stderr.txt` - Empty (no errors)
  - `phase1_multiple_exitcode.txt` - Exit code: 0

## Usage in Tests

These captured outputs are used in `tests/test_module_resolver.py` to mock the `hugo config` command via the `fake_process` fixture. This allows tests to run without requiring Hugo to be installed.

Example usage:
```python
def test_resolve_modules_with_replacements(
    self,
    fake_filesystem: FakeFilesystem,
    fake_process: FakeProcess,
) -> None:
    """Test full resolve_modules() workflow with replacements.
    
    Captured from: tests/mocks/module_with_replacements
    Command: hugo config
    Date: 2026-02-23
    Hugo version: v0.156.0
    """
    # Load captured Hugo output
    captured_output = Path("tests/mocks/captured_data/phase1/phase1_replacements_stdout.txt").read_text()
    
    # Register mock
    fake_process.register(
        ["hugo", "config"],
        stdout=captured_output,
        returncode=0,
    )
    
    # Test code...
```

## Re-capturing Data

If Hugo version changes significantly or config format changes, re-capture with:

```bash
# From project root
cd tests/mocks/basic_module_test
hugo config > /tmp/phase1_basic_stdout.txt 2> /tmp/phase1_basic_stderr.txt
echo $? > /tmp/phase1_basic_exitcode.txt

cd ../module_with_replacements
hugo config > /tmp/phase1_replacements_stdout.txt 2> /tmp/phase1_replacements_stderr.txt
echo $? > /tmp/phase1_replacements_exitcode.txt

cd ../multiple_modules
hugo config > /tmp/phase1_multiple_stdout.txt 2> /tmp/phase1_multiple_stderr.txt
echo $? > /tmp/phase1_multiple_exitcode.txt

# Document capture
echo "Phase 1 captures completed on $(date)" > /tmp/phase1_capture_log.txt
echo "Hugo version: $(hugo version)" >> /tmp/phase1_capture_log.txt

# Copy to permanent location
cp /tmp/phase1_*.txt tests/mocks/captured_data/phase1/
```

## Notes

- The captured output includes the full Hugo configuration with all defaults
- The `cachedir` value in the output is system-specific and will be replaced in tests
- The `workingdir` value is also system-specific and will be replaced in tests
- All three scenarios use minimal configs to avoid module download attempts
