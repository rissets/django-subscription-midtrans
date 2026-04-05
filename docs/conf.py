# Sphinx documentation build configuration file

import os
import sys

# Add project root to path for autodoc
sys.path.insert(0, os.path.abspath(".."))

# -- Django setup for autodoc (optional, gracefully skipped on RTD) --
try:
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    import django
    django.setup()
    _django_available = True
except Exception:
    _django_available = False

# -- Project information --
project = "django-subscription-midtrans"
copyright = "2026, rissets"
author = "rissets"
release = "0.1.3"
version = "0.1.3"

# -- General configuration --
extensions = [
    "sphinx.ext.viewcode",
    "sphinx.ext.intersphinx",
    "sphinx.ext.napoleon",
    "sphinxcontrib.mermaid",
    "sphinx_copybutton",
    "myst_parser",
]

# Only enable autodoc when Django is available
if _django_available:
    extensions.insert(0, "sphinx.ext.autodoc")
    extensions.insert(1, "sphinx.ext.autosummary")

templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

# -- Napoleon settings (Google/NumPy docstrings) --
napoleon_google_docstring = True
napoleon_numpy_docstring = True
napoleon_include_init_with_doc = True

# -- Autodoc settings --
autodoc_member_order = "bysource"
autodoc_default_options = {
    "members": True,
    "undoc-members": True,
    "show-inheritance": True,
}

# -- Intersphinx --
intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "django": ("https://docs.djangoproject.com/en/4.2/", "https://docs.djangoproject.com/en/4.2/_objects/"),
    "celery": ("https://docs.celeryq.dev/en/stable/", None),
}

# -- MyST Parser (Markdown support) --
myst_enable_extensions = [
    "colon_fence",
    "deflist",
    "fieldlist",
    "tasklist",
]
source_suffix = {
    ".rst": "restructuredtext",
    ".md": "markdown",
}

# -- Mermaid config --
mermaid_init_js = "mermaid.initialize({startOnLoad:true, theme:'dark'});"

# -- HTML output --
html_theme = "furo"
html_title = "django-subscription-midtrans"
html_static_path = ["_static"]
html_theme_options = {
    "light_css_variables": {
        "color-brand-primary": "#4a90d9",
        "color-brand-content": "#4a90d9",
    },
    "dark_css_variables": {
        "color-brand-primary": "#4a90d9",
        "color-brand-content": "#4a90d9",
    },
    "sidebar_hide_name": False,
    "navigation_with_keys": True,
}
