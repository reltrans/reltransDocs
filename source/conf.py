# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

# -- Project information -----------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#project-information

import sys
import pathlib
SOURCE_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE_DIR))

# Helpers
import helpers.parameters

project = 'Reltrans'
copyright = '2025, Reltrans Developers'
author = 'Reltrans Developers'
release = '2.3'

# -- General configuration ---------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration

extensions = [
    'sphinx.ext.autodoc',
    'sphinx.ext.mathjax',
    'sphinx_design',
    'myst_parser',
    'sphinx_copybutton',
    'myst_nb',
    'sphinx_copybutton',
]

# To enable LaTeX support:
myst_enable_extensions = [
    'colon_fence',
    'dollarmath',
    'amsmath',
]

# Configuring timeouts for the notebook execution:
nb_execution_mode = "cache"
nb_execution_timeout = 120

templates_path = ['_templates']
exclude_patterns = ['_build', 'Thumbs.db', '.DS_Store', 'helpers']

# -- Options for HTML output -------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-html-output

html_theme = 'sphinx_rtd_theme'

html_theme_options = {
    'navigation_with_keys': True,
}

html_sidebars = {
    '**': [
        'about.html',
        #'globaltoc.html',
        'localtoc.html',
        #'navigation.html',
        'searchbox.html',
        #'sourcelink.html',
    ]
}

html_static_path = ['_static']

def write_source(app, sub_path: str, generator: callable):
    # TODO: check the hash of the file to see if it has changed / needs to be
    # recompiled.
    content = generator(app)
    (SOURCE_DIR / sub_path).write_text(content)

def generate_documentation_pages(app):
    write_source(app, "parameters.md", helpers.parameters.generate_document)

def setup(app):
    app.add_css_file('tweak_theme.css')
    app.connect("builder-inited", generate_documentation_pages)

