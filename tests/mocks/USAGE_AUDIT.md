# Test Mocks Usage Audit

This document tracks which mock patterns in `tests/mocks/` are actually used in the test suite.

**Audit Date:** 2026-02-23

## Summary

| Mock Pattern            | Used in Tests | Test Files | Status |
| ----------------------- | ------------- | ---------- | ------ |
| `basic_partial_pattern` | ✅ Yes         | 3 files    | Active |
| `nested_partial_chain`  | ✅ Yes         | 1 file     | Active |
| `conditional_partials`  | ✅ Yes         | 1 file     | Active |
| `context_passing`       | ✅ Yes         | 1 file     | Active |
| `cached_partials`       | ✅ Yes         | 1 file     | Active |
| `template_blocks`       | ✅ Yes         | 1 file     | Active |
| `inline_partials`       | ✅ Yes         | 1 file     | Active |
| `function_integration`  | ✅ Yes         | 1 file     | Active |
| `shortcode_templates`   | ✅ Yes         | 1 file     | Active |
| `real_world_complex`    | ✅ Yes         | 1 file     | Active |

## Detailed Usage

### ✅ `basic_partial_pattern` (3 test files)

**Used in:**
1. [`tests/test_template_discovery.py`](../test_template_discovery.py:439-440)
   - `test_discover_templates_with_real_mock()` - Tests template discovery
   
2. [`tests/unit/test_template_classifier.py`](../unit/test_template_classifier.py:76-85)
   - `test_basic_partial_pattern()` - Tests template type classification
   
3. [`tests/integration/test_pipeline_patterns.py`](../integration/test_pipeline_patterns.py:19-64)
   - `test_new_pattern_mock_structures()` - Tests full pipeline analysis
   - Validates: 2 nodes, 1 edge

**Purpose:** Tests basic partial inclusion pattern (`{{ partial "header.html" . }}`)

---

### ✅ `nested_partial_chain` (1 test file)

**Used in:**
1. [`tests/integration/test_pipeline_patterns.py`](../integration/test_pipeline_patterns.py:20-68)
   - `test_new_pattern_mock_structures()` - Tests multi-level partial hierarchy
   - Validates: 5 nodes, 4 edges

**Purpose:** Tests 3-level nested partial chains

---

### ✅ `conditional_partials` (1 test file)

**Used in:**
1. [`tests/integration/test_pipeline_patterns.py`](../integration/test_pipeline_patterns.py:21-72)
   - `test_new_pattern_mock_structures()` - Tests dynamic partial selection
   - Validates: 4 nodes (edges may vary due to conditional logic)

**Purpose:** Tests `templates.Exists` checks and conditional partial loading

---

### ✅ `context_passing` (1 test file)

**Used in:**
1. [`tests/integration/test_pipeline_patterns.py`](../integration/test_pipeline_patterns.py:22-76)
   - `test_new_pattern_mock_structures()` - Tests context and data passing
   - Validates: 3 nodes, 2 edges

**Purpose:** Tests `dict()` context passing and direct data passing to partials

---

### ✅ `cached_partials` (1 test file)

**Used in:**
1. [`tests/integration/test_pipeline_patterns.py`](../integration/test_pipeline_patterns.py:86-132)
   - `test_phase3_advanced_patterns()` - Tests `partialCached` function
   - Validates: 3 nodes (baseof + 2 cached partials)

**Purpose:** Tests `partialCached` caching patterns

---

### ✅ `template_blocks` (1 test file)

**Used in:**
1. [`tests/integration/test_pipeline_patterns.py`](../integration/test_pipeline_patterns.py:87-138)
   - `test_phase3_advanced_patterns()` - Tests block inheritance
   - Validates: 2 nodes (baseof + single)

**Purpose:** Tests `{{ block }}` and `{{ define }}` block inheritance pattern

---

### ✅ `inline_partials` (1 test file)

**Used in:**
1. [`tests/integration/test_pipeline_patterns.py`](../integration/test_pipeline_patterns.py:88-144)
   - `test_phase3_advanced_patterns()` - Tests inline partial definitions
   - Validates: ≥1 node (home.html)

**Purpose:** Tests `{{ define "_partials/..." }}` inline partial syntax

---

### ✅ `function_integration` (1 test file)

**Used in:**
1. [`tests/integration/test_pipeline_patterns.py`](../integration/test_pipeline_patterns.py:89-150)
   - `test_phase3_advanced_patterns()` - Tests Hugo function usage
   - Validates: 3 nodes, ≥2 edges

**Purpose:** Tests `printf`, `dict`, `slice`, `append`, `add` Hugo functions

---

### ✅ `shortcode_templates` (1 test file)

**Used in:**
1. [`tests/integration/test_pipeline_patterns.py`](../integration/test_pipeline_patterns.py:90-158)
   - `test_phase3_advanced_patterns()` - Tests shortcode patterns
   - Validates: 4 nodes (2 shortcodes + 2 partials), ≥2 edges

**Purpose:** Tests `layouts/shortcodes/` directory pattern and shortcode→partial dependencies

---

### ✅ `real_world_complex` (1 test file)

**Used in:**
1. [`tests/integration/test_cli_real_world.py`](../integration/test_cli_real_world.py)
   - `test_analyze_real_world_complex_mermaid()` - Tests mermaid output format
   - `test_analyze_real_world_complex_json()` - Tests JSON output and validates node/edge counts
   - `test_analyze_real_world_complex_dot()` - Tests DOT/Graphviz output format
   - `test_analyze_real_world_complex_verbose()` - Tests verbose mode
   - `test_analyze_real_world_complex_no_modules()` - Tests --no-modules flag
   - Validates: 12 project nodes + builtin templates, ≥11 edges

**Purpose:** Tests realistic Hugo site structure based on Blowfish theme with CLI integration

---

## Test Coverage by Category

### Phase 2 Patterns (Basic Features)
- ✅ `basic_partial_pattern` - Basic partial inclusion
- ✅ `nested_partial_chain` - Multi-level hierarchy
- ✅ `conditional_partials` - Dynamic selection
- ✅ `context_passing` - Data passing

**Coverage:** 4/4 (100%)

### Phase 3 Patterns (Advanced Features)
- ✅ `cached_partials` - Caching patterns
- ✅ `template_blocks` - Block inheritance
- ✅ `inline_partials` - Inline definitions
- ✅ `function_integration` - Hugo functions
- ✅ `shortcode_templates` - Shortcode patterns

**Coverage:** 5/5 (100%)

### Real-World Patterns
- ✅ `real_world_complex` - Realistic structure

**Coverage:** 1/1 (100%)

---

## Recommendations

### High Priority
1. ✅ **COMPLETED: Added tests for `real_world_complex`** in [`tests/integration/test_cli_real_world.py`](../integration/test_cli_real_world.py)
   - 5 comprehensive CLI tests covering all output formats
   - Validates the analyzer works on realistic Hugo sites
   - Tests complex multi-level hierarchies with builtin template resolution

### Medium Priority
2. **Consider adding more test assertions** for existing mocks
   - Verify specific node names (not just counts)
   - Check edge relationships (source→target)
   - Validate template types (TEMPLATE vs PARTIAL vs SHORTCODE)

### Low Priority
3. **Document manual testing procedures** if `real_world_complex` is kept for manual testing
4. **Add performance benchmarks** using `real_world_complex` as a realistic workload

---

## Search Commands Used

```bash
# Find all references to mocks directory
rg 'mocks["/]' tests/ --type py

# Find specific pattern references
rg '(real_world_complex|cached_partials|template_blocks|inline_partials|function_integration|shortcode_templates|nested_partial_chain|conditional_partials|context_passing)' tests/ --type py
```

---

**Last Updated:** 2026-02-23  
**Audited By:** Automated analysis
