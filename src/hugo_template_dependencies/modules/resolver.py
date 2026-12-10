"""Hugo module resolver for template dependency analysis.

This module provides functionality to resolve Hugo module imports
and discover templates from imported modules.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from hugo_template_dependencies.analyzer.template_discovery import TemplateDiscovery
from hugo_template_dependencies.analyzer.template_parser import HugoTemplateParser
from hugo_template_dependencies.config.parser import HugoConfigParser
from hugo_template_dependencies.graph.hugo_graph import (
    HugoModule,
    HugoTemplate,
)

if TYPE_CHECKING:
    from pathlib import Path

logger = logging.getLogger(__name__)


class HugoModuleResolver:
    """Resolver for Hugo module imports and template discovery.

    This class resolves Hugo module imports and discovers templates
    from imported modules for dependency analysis.
    """

    def __init__(self) -> None:
        """Initialize Hugo module resolver."""
        self.config_parser = HugoConfigParser()
        self.template_discovery = TemplateDiscovery()

    def resolve_modules(
        self,
        project_path: Path,
        config: dict[str, Any] | None = None,
    ) -> list[HugoModule]:
        """Resolve all Hugo module imports for a project.

        Uses Hugo configuration to resolve modules, NOT 'hugo mod graph'.
        Always gets latest versions from cachedir.

        Args:
            project_path: Path to Hugo project
            config: Optional pre-parsed Hugo config (will parse if not provided)

        Returns:
            List of resolved Hugo modules

        """
        # Parse config if not provided
        if config is None:
            try:
                config = self.config_parser.parse_hugo_config(project_path)
            except ValueError as e:
                logger.warning("Could not parse Hugo config: %s", e)
                return []

        # Extract module imports and replacements
        module_imports = self.config_parser.extract_module_imports(config)
        replacements = self.config_parser.extract_module_replacements(config)

        logger.debug("Found %s module imports", len(module_imports))
        logger.debug("Found %s module replacements", len(replacements))

        if not module_imports:
            return []

        # Get cache directory
        try:
            cachedir = self.config_parser.get_cachedir(config)
            logger.debug("Using cachedir: %s", cachedir)
        except ValueError as e:
            logger.warning("Could not get cachedir: %s", e)
            cachedir = None

        # Resolve each module import
        modules = []
        for import_item in module_imports:
            module = self._resolve_module_import(
                import_item,
                project_path,
                cachedir,
                replacements,
            )
            if module:
                modules.append(module)

        logger.debug("Resolved %s modules", len(modules))
        return modules

    def _resolve_module_import(
        self,
        import_item: dict[str, Any],
        project_path: Path,
        cachedir: Path | None,
        replacements: dict[str, str],
    ) -> HugoModule | None:
        """Resolve a single module import.

        Args:
            import_item: Module import dictionary
            project_path: Hugo project path
            cachedir: Hugo cache directory
            replacements: Module replacement mappings

        Returns:
            Resolved Hugo module, or None if resolution fails

        """
        path = import_item.get("path")
        version = import_item.get("version")

        if not path:
            logger.debug("Module import missing 'path' field")
            return None

        logger.debug(
            "Resolving module import: %s (version: %s)",
            path,
            version or "none",
        )

        # Resolve using config parser with replacements
        resolved_path = self.config_parser.resolve_module_path(
            import_item,
            project_path,
            cachedir,
            replacements,
        )

        if not resolved_path:
            logger.warning("Config parser returned None for module: %s", path)
            return None

        if not resolved_path.exists():
            logger.warning(
                "Config parser resolved path does not exist: %s",
                resolved_path,
            )
            return None

        logger.debug("Successfully resolved %s: %s", path, resolved_path)
        return HugoModule(
            path=path,
            version=version,
            resolved_path=resolved_path,
        )

    def discover_module_templates(self, module: HugoModule) -> list[HugoTemplate]:
        """Discover templates in a Hugo module.

        Args:
            module: Hugo module to discover templates in

        Returns:
            List of Hugo templates from the module

        """
        logger.debug("Discovering templates in module: %s", module.path)
        logger.debug("  Resolved path: %s", module.resolved_path)

        if not module.resolved_path:
            logger.debug("  ✗ No resolved path for module %s", module.path)
            return []

        if not module.resolved_path.exists():
            logger.debug("  ✗ Resolved path does not exist: %s", module.resolved_path)
            return []

        # Look for layouts directory in module
        layouts_path = module.resolved_path / "layouts"
        logger.debug("  Looking for layouts at: %s", layouts_path)

        if not layouts_path.exists():
            logger.debug("  ✗ Layouts directory does not exist: %s", layouts_path)
            return []

        logger.debug("  ✓ Found layouts directory: %s", layouts_path)

        # Discover templates in module layouts
        templates = []
        template_files = list(layouts_path.rglob("*"))
        logger.debug(
            "  Found %s files/dirs in layouts (recursive)",
            len(template_files),
        )

        for template_file in template_files:
            if template_file.is_file() and template_file.suffix in {
                ".html",
                ".xml",
                ".json",
                ".svg",
                ".js",
                ".css",
                ".txt",
                ".rss",
                ".atom",
                ".mjs",
                ".cjs",
            }:
                logger.debug("    Adding template: %s", template_file.name)
                template = HugoTemplate(
                    file_path=template_file,
                    template_type=HugoTemplateParser.determine_template_type(
                        template_file,
                    ),
                    source=module.path,  # Add source information
                )
                templates.append(template)

        logger.debug("  Total templates discovered: %s", len(templates))
        return templates
