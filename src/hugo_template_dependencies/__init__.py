"""Hugo template dependencies analyzer package."""

from hugo_template_dependencies.builtin_templates import (
    BUILTIN_TEMPLATES,
    BuiltinTemplate,
    get_builtin_templates,
    get_template_by_name,
)

__all__ = [
    "BUILTIN_TEMPLATES",
    "BuiltinTemplate",
    "get_builtin_templates",
    "get_template_by_name",
]
