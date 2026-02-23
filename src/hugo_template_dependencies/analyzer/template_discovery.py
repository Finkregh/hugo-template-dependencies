"""Template discovery for Hugo projects.

This module provides functionality to discover Hugo template files
in a project directory and organize them by type.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from hugo_template_dependencies.analyzer.template_parser import HugoTemplateParser
from hugo_template_dependencies.config.parser import HugoConfigParser
from hugo_template_dependencies.graph.hugo_graph import HugoTemplate

if TYPE_CHECKING:
    from pathlib import Path

logger = logging.getLogger(__name__)


class TemplateDiscovery:
    """Discover Hugo template files in a project.

    This class scans a Hugo project directory and finds all template
    files, categorizing them by type and organizing them for analysis.
    """

    def __init__(self) -> None:
        """Initialize template discovery."""
        self.template_extensions = {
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
        }
        self.config_parser = HugoConfigParser()

    def discover_templates(self, project_path: Path, *, include_themes: bool = True) -> list[HugoTemplate]:
        """Discover all template files in a Hugo project.

        Args:
            project_path: Path to Hugo project directory
            include_themes: Whether to include theme templates (default: True)

        Returns:
            List of HugoTemplate objects in resolution priority order:
            1. Project templates (project_path/layouts/)
            2. Theme templates (themes_dir/theme1/layouts/, themes_dir/theme2/layouts/...)

        """
        templates: list[HugoTemplate] = []

        # Discover project templates (highest priority)
        project_templates = self._discover_from_layouts_dir(project_path / "layouts")
        templates.extend(project_templates)
        logger.debug(f"Found {len(project_templates)} project templates")

        # Discover theme templates if enabled
        if include_themes:
            theme_templates = self._discover_theme_templates(project_path)
            templates.extend(theme_templates)
            logger.debug(f"Found {len(theme_templates)} theme templates")

        logger.debug(f"Total templates discovered: {len(templates)}")
        return templates

    def _discover_theme_templates(self, project_path: Path) -> list[HugoTemplate]:
        """Discover templates from theme directories.

        Uses hugo config to determine active themes and themes directory.
        Falls back to auto-detection if hugo config fails.

        Args:
            project_path: Path to Hugo project directory

        Returns:
            List of HugoTemplate objects from themes in priority order

        """
        theme_templates: list[HugoTemplate] = []

        try:
            # Get theme configuration via hugo config
            config = self.config_parser.parse_hugo_config(project_path)
            themes = self.config_parser.extract_themes(config)
            themes_dir = self.config_parser.get_themes_dir(config)

            logger.debug(f"Hugo config themes: {themes}, themes_dir: {themes_dir}")

        except ValueError as e:
            logger.warning(f"Failed to get theme config via hugo command: {e}")
            # Fallback to auto-detection
            themes = self._auto_detect_themes(project_path)
            themes_dir = "themes"
            logger.debug(f"Auto-detected themes: {themes}, themes_dir: {themes_dir}")

        # Discover templates from each theme in priority order
        themes_path = project_path / themes_dir
        if not themes_path.exists():
            logger.debug(f"Themes directory does not exist: {themes_path}")
            return theme_templates

        for theme_name in themes:
            theme_path = themes_path / theme_name
            if theme_path.exists():
                theme_layout_templates = self._discover_from_layouts_dir(theme_path / "layouts")
                theme_templates.extend(theme_layout_templates)
                logger.debug(f"Found {len(theme_layout_templates)} templates in theme '{theme_name}'")
            else:
                logger.warning(f"Theme directory not found: {theme_path}")

        return theme_templates

    def _discover_from_layouts_dir(self, layouts_path: Path) -> list[HugoTemplate]:
        """Discover template files from a layouts directory.

        Args:
            layouts_path: Path to a layouts directory

        Returns:
            List of HugoTemplate objects

        """
        templates: list[HugoTemplate] = []

        if not layouts_path.exists():
            logger.debug(f"Layouts directory does not exist: {layouts_path}")
            return templates

        # Discover all template files
        for template_file in layouts_path.rglob("*"):
            if template_file.is_file() and template_file.suffix in self.template_extensions:
                template = HugoTemplate(
                    file_path=template_file,
                    template_type=HugoTemplateParser.determine_template_type(
                        template_file,
                    ),
                )
                templates.append(template)

        return templates

    def _auto_detect_themes(self, project_path: Path) -> list[str]:
        """Auto-detect themes by scanning themes directory.

        Falls back when hugo config is not available.

        Args:
            project_path: Path to Hugo project directory

        Returns:
            List of detected theme names

        """
        themes: list[str] = []
        themes_path = project_path / "themes"

        if not themes_path.exists():
            logger.debug("No themes directory found for auto-detection")
            return themes

        # Find all subdirectories in themes/ that contain layouts/
        for item in themes_path.iterdir():
            if item.is_dir() and (item / "layouts").exists():
                themes.append(item.name)
                logger.debug(f"Auto-detected theme: {item.name}")

        return sorted(themes)  # Consistent ordering for reproducible results

        # Discover all template files
        for template_file in layouts_path.rglob("*"):
            if template_file.is_file() and template_file.suffix in self.template_extensions:
                template = HugoTemplate(
                    file_path=template_file,
                    template_type=HugoTemplateParser.determine_template_type(
                        template_file,
                    ),
                )
                templates.append(template)

        return templates
