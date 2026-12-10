"""Hugo configuration parser for module integration.

This module provides functionality to parse Hugo configuration files
and extract module import information for dependency analysis.
"""

from __future__ import annotations

import logging
import subprocess
from pathlib import Path
from typing import Any

import toml

from hugo_template_dependencies.error_handling import HugoCommandError

logger = logging.getLogger(__name__)


class HugoConfigParser:
    """Parser for Hugo configuration files.

    This class parses Hugo configuration files and extracts module import
    information for dependency analysis.
    """

    def __init__(self) -> None:
        """Initialize Hugo configuration parser."""
        self.config_files = ["hugo.toml", "config.toml", "config.yaml", "config.yml"]

    def parse_hugo_config(self, project_path: Path) -> dict[str, Any]:
        """Parse Hugo configuration by executing hugo config command.

        Args:
            project_path: Path to Hugo project

        Returns:
            Parsed configuration dictionary

        Raises:
            ValueError: If Hugo command fails or config is invalid

        """
        try:
            # Execute hugo config command in project directory
            result = subprocess.run(
                ["hugo", "config"],  # noqa: S607
                cwd=project_path,
                check=True,
                capture_output=True,
                text=True,
                timeout=30,
            )

            if result.returncode != 0:
                error_msg = f"Failed to execute 'hugo config': {result.stderr}"
                raise ValueError(error_msg)

            # Parse TOML output
            return toml.loads(result.stdout)

        except subprocess.CalledProcessError as e:
            context = {
                "command": e.cmd,
                "returncode": e.returncode,
                "stdout": e.stdout,
                "stderr": e.stderr,
            }
            raise HugoCommandError(
                message="Hugo config command failed",
                command=e.cmd,
                context=context,
            ) from e
        except subprocess.TimeoutExpired as e:
            raise HugoCommandError(
                message="Hugo config command timed out after 30 seconds",
                command=["hugo", "config"],
            ) from e
        except FileNotFoundError as e:
            raise HugoCommandError(
                message="Hugo command not found. Please ensure Hugo is installed and accessible in PATH.",
                command=["hugo", "config"],
            ) from e
        except Exception as e:
            context = {"original_error": str(e), "error_type": type(e).__name__}
            raise HugoCommandError(
                message=f"Unexpected error running Hugo config: {e}",
                command=["hugo", "config"],
                context=context,
            ) from e

    def extract_module_imports(self, config: dict[str, Any]) -> list[dict[str, Any]]:
        """Extract module imports from Hugo configuration.

        Args:
            config: Parsed Hugo configuration dictionary

        Returns:
            List of module import dictionaries

        """
        imports = []

        # Extract module imports from different possible locations
        if "module" in config:
            module_config = config["module"]

            # Handle imports list
            if "imports" in module_config:
                for import_item in module_config["imports"]:
                    if isinstance(import_item, dict):
                        imports.append(import_item)
                    elif isinstance(import_item, list):
                        imports.extend(import_item)

        return imports

    def extract_module_replacements(self, config: dict[str, Any]) -> dict[str, str]:
        """Extract module replacements from Hugo configuration.

        Replacements map remote module paths to local/alternative paths.
        Format: 'github.com/user/module -> ../../..'

        Args:
            config: Parsed Hugo configuration dictionary

        Returns:
            Dictionary mapping original paths to replacement paths

        """
        replacements = {}

        if "module" in config and "replacements" in config["module"]:
            replacement_list = config["module"]["replacements"]

            # Can be a single string or list of strings
            if isinstance(replacement_list, str):
                replacement_list = [replacement_list]

            for replacement in replacement_list:
                if not isinstance(replacement, str):
                    continue

                # Parse format: "original -> replacement"
                if "->" in replacement:
                    parts = replacement.split("->", 1)
                    if len(parts) == 2:  # noqa: PLR2004
                        original = parts[0].strip()
                        replaced = parts[1].strip()
                        replacements[original] = replaced
                        logger.debug("Found replacement: %s -> %s", original, replaced)

        return replacements

    def get_cachedir(self, config: dict[str, Any]) -> Path:
        """Extract cachedir from Hugo configuration.

        Args:
            config: Parsed Hugo configuration dictionary

        Returns:
            Cache directory path

        Raises:
            ValueError: If cache directory cannot be determined

        """
        # Check for explicit cacheDir in config
        if "cachedir" in config:
            cachedir_path = config["cachedir"]
            cache_path = Path(cachedir_path).expanduser()
            logger.debug("Using explicit cachedir from config: %s", cache_path)
            return cache_path

        if "cacheDir" in config:
            cachedir_path = config["cacheDir"]
            cache_path = Path(cachedir_path).expanduser()
            logger.debug("Using explicit cacheDir from config: %s", cache_path)
            return cache_path

        # Check nested caches config
        if "caches" in config:
            caches_config = config["caches"]
            if "cachedir" in caches_config:
                cachedir_path = caches_config["cachedir"]
                cache_path = Path(cachedir_path).expanduser()
                logger.debug("Using cachedir from caches config: %s", cache_path)
                return cache_path

        # Default Hugo cache location
        default_cache = Path.home() / "Library" / "Caches" / "hugo_cache"
        logger.debug("Using default Hugo cache location: %s", default_cache)
        return default_cache

    def resolve_module_path(  # noqa: PLR0912, PLR0915, PLR0911
        self,
        module_import: dict[str, Any],
        project_path: Path,
        cachedir: Path | None = None,
        replacements: dict[str, str] | None = None,
    ) -> Path | None:
        """Resolve module import path to actual file system location.

        Resolution logic:
        1. Check if module has a replacement mapping
        2. If replacement exists:
           - Try as relative path from project (without version)
           - If not found, try cachedir with @version suffix
        3. If no replacement:
           - If version specified: use exact version in cachedir
           - If no version: use latest version from cachedir (semver)

        Args:
            module_import: Module import dictionary with 'path' and optional 'version'
            project_path: Hugo project path
            cachedir: Optional Hugo cache directory
            replacements: Optional module replacement mappings

        Returns:
            Resolved path to module, or None if not found

        """
        module_path_str = module_import.get("path")
        if not module_path_str:
            logger.debug("No 'path' in module import")
            return None

        version = module_import.get("version")
        replacements = replacements or {}

        logger.debug(
            "Resolving module: %s (version: %s)",
            module_path_str,
            version or "none",
        )

        # Check if this module has a replacement
        replacement_path = replacements.get(module_path_str)

        if replacement_path:
            logger.debug(
                "  Found replacement: %s -> %s",
                module_path_str,
                replacement_path,
            )

            # Extract module basename from original path
            # e.g., github.com/finkregh/hugo-theme-component-ical -> hugo-theme-component-ical
            module_basename = (
                module_path_str.split("/")[-1]
                if "/" in module_path_str
                else module_path_str
            )

            # Hugo's replacement format: append module basename to replacement path
            # e.g., ../../.. + hugo-theme-component-ical = ../../../hugo-theme-component-ical
            full_replacement_path = f"{replacement_path}/{module_basename}"
            logger.debug(
                "  Full replacement path (with basename): %s",
                full_replacement_path,
            )

            # Try as relative path (without version)
            relative_path = Path(full_replacement_path)
            if not relative_path.is_absolute():
                resolved_path = (project_path / relative_path).resolve()
                logger.debug("  Trying replacement as relative path: %s", resolved_path)

                if resolved_path.exists():
                    logger.debug(
                        "  ✓ Resolved via replacement (relative): %s",
                        resolved_path,
                    )
                    return resolved_path
                logger.debug(
                    "  ✗ Replacement relative path does not exist: %s",
                    resolved_path,
                )

                # Also try without the basename appended (some configs might use full path in replacement)
                fallback_resolved = (project_path / replacement_path).resolve()
                logger.debug(
                    "  Trying fallback without basename: %s",
                    fallback_resolved,
                )
                if fallback_resolved.exists():
                    logger.debug(
                        "  ✓ Resolved via replacement fallback: %s",
                        fallback_resolved,
                    )
                    return fallback_resolved

            # Replacement path doesn't exist locally, try cachedir with version
            if cachedir and version:
                cache_path = self._resolve_from_cache(
                    module_path=module_path_str,
                    version=version,
                    cachedir=cachedir,
                )
                if cache_path:
                    logger.debug("  ✓ Resolved replacement from cache: %s", cache_path)
                    return cache_path
                logger.debug("  ✗ Replacement not found in cache")

            # Replacement failed - fall through to regular module resolution
        logger.debug(
            "Replacement not resolved locally or in cache: %s -> %s. Attempting regular resolution.",
            module_path_str,
            replacement_path,
        )

        # No replacement - handle as regular module
        # Check if it's a local relative path
        module_path = Path(module_path_str)
        if not module_path.is_absolute() and not self._is_remote_module(
            module_path_str,
        ):
            # Local relative module - check for reverse replacement lookup
            # If module_path_str appears as a VALUE in replacements, append basename from KEY
            reverse_replacement_basename = None
            for original_path, replacement_value in replacements.items():
                if replacement_value == module_path_str:
                    # Found reverse match: extract basename from original_path
                    reverse_replacement_basename = (
                        original_path.split("/")[-1]
                        if "/" in original_path
                        else original_path
                    )
                    logger.debug(
                        "  Found reverse replacement: %s <- %s (basename: %s)",
                        module_path_str,
                        original_path,
                        reverse_replacement_basename,
                    )
                    break

            if reverse_replacement_basename:
                # Append basename to local path
                full_local_path = f"{module_path_str}/{reverse_replacement_basename}"
                logger.debug("  Trying local path with basename: %s", full_local_path)
                resolved_with_basename = (project_path / full_local_path).resolve()

                if resolved_with_basename.exists():
                    logger.debug(
                        "  ✓ Resolved local with basename: %s",
                        resolved_with_basename,
                    )
                    return resolved_with_basename
                logger.debug(
                    "  ✗ Local path with basename does not exist: %s",
                    resolved_with_basename,
                )

            # Try original path without basename
            resolved_path = (project_path / module_path).resolve()
            logger.debug("  Trying as local relative path: %s", resolved_path)

            if resolved_path.exists():
                logger.debug("  ✓ Resolved as local module: %s", resolved_path)
                return resolved_path
            logger.debug("  ✗ Local path does not exist: %s", resolved_path)
            return None

        # Remote module - must use cachedir
        if not cachedir:
            logger.warning(
                "Cannot resolve remote module %s without cachedir",
                module_path_str,
            )
            return None

        # If version specified, use exact version
        if version:
            cache_path = self._resolve_from_cache(module_path_str, version, cachedir)
            if cache_path:
                logger.debug("  ✓ Resolved from cache (exact version): %s", cache_path)
                return cache_path
            logger.warning(
                "  ✗ Module not found in cache: %s@%s",
                module_path_str,
                version,
            )
            return None

        # No version specified - find latest
        cache_path = self._find_latest_in_cache(module_path_str, cachedir)
        if cache_path:
            logger.debug("  ✓ Resolved from cache (latest): %s", cache_path)
            return cache_path
        logger.warning("  ✗ Module not found in cache: %s", module_path_str)
        return None

    def _is_remote_module(self, module_path: str) -> bool:
        """Check if module path looks like a remote module.

        Remote modules typically start with a domain: github.com, gitlab.com, golang.org, etc.
        Local paths start with . or / or don't contain domains.

        Args:
            module_path: Module path string

        Returns:
            True if module appears to be remote

        """
        # Local paths
        if module_path.startswith((".", "/", "~")):
            return False

        # Remote modules contain domain-like structure
        # Must have "/" AND first part must look like domain (contains ".")
        if "/" in module_path:
            first_part = module_path.split("/", maxsplit=1)[0]
            return "." in first_part

        return False

    def _resolve_from_cache(
        self,
        module_path: str,
        version: str,
        cachedir: Path,
    ) -> Path | None:
        """Resolve module from cache with specific version.

        Tries multiple cache formats:
        1. Flat: cache_base/full/module/path@version
        2. Hierarchical: cache_base/domain/rest/of/path@version
        3. Version suffix stripping: Try removing +vendor, +incompatible, etc.

        Args:
            module_path: Module path
            version: Specific version to find
            cachedir: Hugo cache directory or cache base (ends with .../pkg/mod)

        Returns:
            Path to module in cache, or None if not found

        """
        # Check if cachedir is already the full cache base path
        if cachedir.name == "mod" and cachedir.parent.name == "pkg":
            cache_base = cachedir
        else:
            # Add the standard Hugo cache subdirectory structure
            cache_base = cachedir / "modules" / "filecache" / "modules" / "pkg" / "mod"

        if not cache_base.exists():
            logger.debug("  Cache base does not exist: %s", cache_base)
            return None

        # Try exact version match in flat format
        flat_path = cache_base / f"{module_path}@{version}"
        if flat_path.exists():
            logger.debug("  ✓ Found (flat format): %s", flat_path)
            return flat_path

        # Try without version suffix (e.g., v1.0.0+vendor -> v1.0.0)
        base_version = version.split("+", maxsplit=1)[0]
        if base_version != version:
            flat_base_path = cache_base / f"{module_path}@{base_version}"
            if flat_base_path.exists():
                logger.debug("  ✓ Found (flat format, base version): %s", flat_base_path)
                return flat_base_path

        # Try hierarchical format (domain/module@version)
        if "/" in module_path:
            parts = module_path.split("/", 1)  # Split only on first /
            domain = parts[0]
            module_name = parts[1] if len(parts) > 1 else ""

            if module_name:
                hierarchical_path = cache_base / domain / f"{module_name}@{version}"
                if hierarchical_path.exists():
                    logger.debug(
                        "  ✓ Found (hierarchical format): %s",
                        hierarchical_path,
                    )
                    return hierarchical_path

                # Try base version in hierarchical format
                if base_version != version:
                    hierarchical_base = cache_base / domain / f"{module_name}@{base_version}"
                    if hierarchical_base.exists():
                        logger.debug(
                            "  ✓ Found (hierarchical, base version): %s",
                            hierarchical_base,
                        )
                        return hierarchical_base

        # Exact version match failed — if the version looks like a branch name
        # (non-semver), Hugo resolves it to a Go pseudo-version in the cache
        # (e.g., "refactor" → "v0.10.3-0.20260423161051-2a7444d93f21").
        # Fall back to scanning the cache for any matching module directory.
        if not version.startswith("v") or not any(c.isdigit() for c in version):
            logger.debug(
                "  Version '%s' looks like a branch name, falling back to cache scan",
                version,
            )
            return self._scan_cache_for_module(
                cache_base,
                module_path,
                preferred_version=None,
            )

        logger.debug("  ✗ Not found in any cache format")
        return None

    def _find_latest_in_cache(self, module_path: str, cachedir: Path) -> Path | None:
        """Find latest version of module in cache.

        Uses simple lexicographic sorting (reverse) to find "latest".
        For proper semver, would need external library.

        Args:
            module_path: Module path
            cachedir: Hugo cache directory or cache base (ends with .../pkg/mod)

        Returns:
            Path to latest module version, or None if not found

        """
        # Check if cachedir is already the full cache base path
        if cachedir.name == "mod" and cachedir.parent.name == "pkg":
            cache_base = cachedir
        else:
            # Add the standard Hugo cache subdirectory structure
            cache_base = cachedir / "modules" / "filecache" / "modules" / "pkg" / "mod"

        if not cache_base.exists():
            logger.debug("  Cache base does not exist: %s", cache_base)
            return None

        return self._scan_cache_for_module(
            cache_base,
            module_path,
            preferred_version=None,
        )

    def _scan_cache_for_module(  # noqa: PLR0912, PLR0915
        self,
        cache_base: Path,
        module_path_str: str,
        preferred_version: str | None = None,
    ) -> Path | None:
        """Scan cache directory recursively to find matching module.

        Hugo's cache structure can be hierarchical or flat:
        - Hierarchical: domain.com/ → module/path@version/
        - Flat: domain.com/module/path@version/

        Args:
            cache_base: Base cache directory to scan
            module_path_str: Full module path to match (e.g., 'golang.foundata.com/hugo-theme-dev')
            preferred_version: Preferred version if specified, or None for latest

        Returns:
            Path to matching module directory with version, or None if not found

        """
        logger.debug(
            "Scanning cache for module: %s (version: %s)",
            module_path_str,
            preferred_version or "any",
        )
        logger.debug("Cache base directory: %s", cache_base)

        matching_dirs = []

        # Strategy 1: Flat directory format (module/path@version)
        # Strategy 1: Flat directory format (module/path@version)
        try:
            all_entries = list(cache_base.iterdir())
            logger.debug(
                "Scanning %s cache entries for module: %s",
                len(all_entries),
                module_path_str,
            )

            for entry in all_entries:
                if not entry.is_dir():
                    continue

                # Check flat format: full/path@version
                if entry.name.startswith(f"{module_path_str}@"):
                    logger.debug("  ✓ Found flat format match: %s", entry.name)
                    matching_dirs.append(entry)
                    continue

                # Strategy 2: Hierarchical format - check if entry is a domain directory
                if "/" in module_path_str:
                    parts = module_path_str.split("/", 1)
                    domain = parts[0]
                    module_name = parts[1] if len(parts) > 1 else ""

                    # If this entry is the domain directory
                    if entry.name == domain and module_name:
                        logger.debug("  ✓ Found domain directory: %s", entry.name)
                        # Recursively search for module@version directories
                        # Hugo cache can be deeply nested: github.com/org/subdir/module@version
                        try:
                            domain_matches = []
                            # Get the module basename (last component before @version)
                            module_basename = module_name.split("/")[-1]

                            # Use rglob to recursively find directories matching pattern
                            for match in entry.rglob(f"{module_basename}@*"):
                                if match.is_dir():
                                    logger.debug(
                                        "  ✓ Found hierarchical match in domain: %s -> %s",
                                        entry.name,
                                        match.name,
                                    )
                                    matching_dirs.append(match)
                                    domain_matches.append(
                                        str(match.relative_to(cache_base)),
                                    )

                            if not domain_matches:
                                logger.debug(
                                    "    ✗ No matches in domain %s for module %s",
                                    domain,
                                    module_name,
                                )
                        except OSError as e:
                            logger.debug(
                                "    Error scanning domain directory %s: %s",
                                domain,
                                e,
                            )
        except OSError as e:
            logger.warning("Error iterating cache directory: %s", e)
            return None

        if not matching_dirs:
            logger.debug("No matching directories found for %s", module_path_str)
            return None

        logger.debug(
            "Found %s matching directories: %s",
            len(matching_dirs),
            [d.name for d in matching_dirs],
        )

        # If preferred version specified, try to find exact match
        if preferred_version:
            # Try both formats: with and without full module path
            possible_names = [
                f"{module_path_str}@{preferred_version}",  # Flat format
            ]
            if "/" in module_path_str:
                parts = module_path_str.split("/", 1)
                module_name = parts[1] if len(parts) > 1 else ""
                if module_name:
                    possible_names.append(
                        f"{module_name}@{preferred_version}",
                    )  # Hierarchical format

            for dir_path in matching_dirs:
                if dir_path.name in possible_names:
                    logger.debug("Found exact version match: %s", dir_path)
                    return dir_path
            logger.debug(
                "No exact match for version %s, using latest",
                preferred_version,
            )

        # No preferred version or no exact match - select latest version
        # Sort by version string (lexicographic for simplicity, reverse for latest first)
        def extract_version(path: Path) -> str:
            """Extract version from directory name."""
            name = path.name
            if "@" in name:
                return name.split("@")[-1]
            return "0.0.0"  # Fallback

        # Sort in reverse lexicographic order to get latest version first
        try:
            sorted_dirs = sorted(matching_dirs, key=extract_version, reverse=True)
            selected = sorted_dirs[0] if sorted_dirs else None
            if selected:
                logger.debug("Selected module directory: %s", selected)
            return selected
        except (ValueError, AttributeError) as e:
            logger.warning("Error sorting module versions: %s", e)
            # Fallback to first available if sorting fails
            fallback = matching_dirs[0] if matching_dirs else None
            if fallback:
                logger.debug("Using fallback (first available): %s", fallback)
            return fallback

    def validate_module_imports(self, imports: list[dict[str, Any]]) -> list[str]:
        """Validate module imports and return warnings for issues.

        Args:
            imports: List of module import dictionaries

        Returns:
            List of warning messages

        """
        warnings = []
        seen_paths = set()

        for i, import_item in enumerate(imports):
            path = import_item.get("path")
            if not path:
                warnings.append(f"Import {i}: missing path")
                continue

            # Check for duplicate paths
            if path in seen_paths:
                warnings.append(f"Import {i}: duplicate path '{path}'")
            seen_paths.add(path)

            # Check for version conflicts
            version = import_item.get("version")
            if not version:
                warnings.append(f"Import {i}: missing version for '{path}'")

        return warnings

    def extract_themes(self, config: dict[str, Any]) -> list[str]:
        """Extract active themes from Hugo configuration.

        Returns themes in priority order (first = highest priority).
        Handles both single theme (string) and multiple themes (array).

        Args:
            config: Parsed Hugo configuration dictionary

        Returns:
            List of theme names in priority order, empty list if no themes

        """
        themes = []

        # Check for theme configuration
        if "theme" in config:
            theme_config = config["theme"]

            # Handle single theme (string) or multiple themes (array)
            if isinstance(theme_config, str):
                themes = [theme_config]
            elif isinstance(theme_config, list):
                themes = theme_config[:]  # Copy to avoid mutation
            else:
                logger.warning("Unexpected theme config type: %s", type(theme_config))

        logger.debug("Extracted themes: %s", themes)
        return themes

    def get_themes_dir(self, config: dict[str, Any]) -> str:
        """Extract themes directory from Hugo configuration.

        Args:
            config: Parsed Hugo configuration dictionary

        Returns:
            Themes directory path, defaults to 'themes' if not specified

        """
        themes_dir = "themes"  # Hugo default

        # Check for themesdir configuration
        if "themesdir" in config:
            themes_dir = config["themesdir"]
        elif "themesDir" in config:
            themes_dir = config["themesDir"]

        logger.debug("Themes directory: %s", themes_dir)
        return themes_dir
