import os
import sys
sys.path.insert(0, os.path.abspath(".."))

project = "Bangumi API Client"
author = "Nicole"
release = "0.1.0"

extensions = [
    "sphinx.ext.autodoc",
    "sphinx_autodoc_typehints",
]

html_theme = "alabaster"

exclude_patterns = []
