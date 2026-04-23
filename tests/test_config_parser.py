"""Tests for the Hugo config parser module resolution functionality."""

import tempfile
from pathlib import Path

from hugo_template_dependencies.config.parser import HugoConfigParser


class TestHugoConfigParserModuleResolution:
    """Test cases for Hugo config parser module resolution."""

    def setup_method(self) -> None:
        """Set up test instance."""
        self.parser = HugoConfigParser()

    def test_scan_cache_for_module_direct_match(self) -> None:
        """Test finding module with direct path@version match."""
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_dir = Path(temp_dir)

            # Create a direct match: module@version (Hugo uses slashes in directory names)
            module_dir = cache_dir / "golang.foundata.com" / "hugo-theme-dev@v1.0.0"
            module_dir.mkdir(parents=True)

            # Test direct match
            result = self.parser._scan_cache_for_module(
                cache_dir,
                "golang.foundata.com/hugo-theme-dev",
                "v1.0.0",
            )

            assert result == module_dir

    def test_scan_cache_for_module_no_preferred_version(self) -> None:
        """Test finding latest version when no preferred version specified."""
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_dir = Path(temp_dir)

            # Create multiple versions (hierarchical format with slashes)
            domain_dir = cache_dir / "example.com"
            domain_dir.mkdir()
            v1_dir = domain_dir / "theme@v1.0.0"
            v2_dir = domain_dir / "theme@v2.0.0"
            v1_dir.mkdir()
            v2_dir.mkdir()

            result = self.parser._scan_cache_for_module(
                cache_dir,
                "example.com/theme",
                None,
            )

            # Should return the lexicographically latest version (v2.0.0)
            assert result == v2_dir

    def test_scan_cache_for_module_not_found(self) -> None:
        """Test behavior when module is not found."""
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_dir = Path(temp_dir)

            result = self.parser._scan_cache_for_module(
                cache_dir,
                "nonexistent.com/theme",
                "v1.0.0",
            )

            assert result is None

    def test_scan_cache_for_module_version_selection(self) -> None:
        """Test version selection logic with multiple available versions."""
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_dir = Path(temp_dir)

            # Create multiple versions (hierarchical format with slashes)
            domain_dir = cache_dir / "example.com"
            domain_dir.mkdir()

            versions = [
                "theme@v1.0.0",
                "theme@v1.1.0",
                "theme@v2.0.0-beta",
                "theme@v2.0.0",
            ]

            for version in versions:
                (domain_dir / version).mkdir()

            # Test exact version match
            result = self.parser._scan_cache_for_module(
                cache_dir,
                "example.com/theme",
                "v1.1.0",
            )
            assert result is not None
            assert "v1.1.0" in result.name

            # Test latest version (no preferred)
            result = self.parser._scan_cache_for_module(
                cache_dir,
                "example.com/theme",
                None,
            )
            # Should get latest (lexicographically)
            assert result is not None
            assert "v2.0.0" in result.name

    def test_module_resolution_edge_cases(self) -> None:
        """Test edge cases in module resolution."""
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_dir = Path(temp_dir)

            # Case 1: Empty cache directory
            result = self.parser._scan_cache_for_module(
                cache_dir,
                "any/module",
                "v1.0.0",
            )
            assert result is None

            # Case 2: Cache directory with non-module directories
            (cache_dir / "random-dir").mkdir()
            (cache_dir / "another-dir").mkdir()

            result = self.parser._scan_cache_for_module(
                cache_dir,
                "any/module",
                "v1.0.0",
            )
            assert result is None

    def test_resolve_from_cache_branch_name_fallback(self) -> None:
        """Test that branch-name versions fall back to cache scan.

        When Hugo config specifies a branch name as the version (e.g. "refactor"),
        the exact-match lookup fails because Hugo resolves it to a Go pseudo-version
        in the cache (e.g. "v0.10.3-0.20260423161051-2a7444d93f21").
        The fallback should scan the cache and find the module anyway.
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            # Build a cache_base that _resolve_from_cache recognises as already
            # being the full path (parent=pkg, name=mod).
            cache_base = Path(temp_dir) / "pkg" / "mod"
            cache_base.mkdir(parents=True)

            # Simulate the pseudo-version directory Hugo would create
            pseudo_dir = (
                cache_base
                / "github.com"
                / "user"
                / "theme@v0.10.3-0.20260423161051-2a7444d93f21"
            )
            pseudo_dir.mkdir(parents=True)

            # Call with a branch name — should fall back and find the pseudo-version
            result = self.parser._resolve_from_cache(
                "github.com/user/theme",
                "refactor",
                cache_base,
            )

            assert result is not None
            assert result == pseudo_dir

    def test_resolve_from_cache_branch_name_no_match(self) -> None:
        """Test branch-name fallback when no matching module exists in cache."""
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_base = Path(temp_dir) / "pkg" / "mod"
            cache_base.mkdir(parents=True)

            result = self.parser._resolve_from_cache(
                "github.com/user/theme",
                "some-branch",
                cache_base,
            )

            assert result is None

    def test_resolve_from_cache_semver_does_not_trigger_fallback(self) -> None:
        """Test that normal semver versions do NOT trigger the branch-name fallback.

        A semver version like "v1.0.0" that simply isn't found should return None
        rather than scanning for an unrelated version.
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_base = Path(temp_dir) / "pkg" / "mod"
            cache_base.mkdir(parents=True)

            # Put a different version in the cache
            other_dir = (
                cache_base / "github.com" / "user" / "theme@v2.0.0"
            )
            other_dir.mkdir(parents=True)

            # v1.0.0 is semver and not found — should NOT fall back to v2.0.0
            result = self.parser._resolve_from_cache(
                "github.com/user/theme",
                "v1.0.0",
                cache_base,
            )

            assert result is None
