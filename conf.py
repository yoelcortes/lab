# Configuration file for the Cortés-Peña Research Group website.
# Uses the same theme as the BioSTEAM documentation (pydata_sphinx_theme).

project = 'Cortés-Peña Research Group'
author = 'Yoel Cortés-Peña'
copyright = '2026, Cortés-Peña Research Group'

extensions = []
templates_path = ['_templates']
exclude_patterns = ['_build', 'Thumbs.db', '.DS_Store', 'README.rst']

html_theme = 'pydata_sphinx_theme'
html_title = '  Cortés-Peña Research Group'
html_favicon = 'images/logo.svg'
html_static_path = ['images', '_static']
html_css_files = ['css/custom.css']
html_show_sourcelink = False

# Dark mode only: dark is the default and the light/dark switcher is removed.
html_context = {'default_mode': 'dark'}

html_theme_options = {
    'logo': {
        'image_light': 'logo.svg',
        'image_dark': 'logo.svg',
        'text': 'Cortés-Peña Research Group',
    },
    'navbar_persistent': [],
    'navbar_end': ['search-button'],
    'header_links_before_dropdown': 6,
    'external_links': [
        {'name': 'BioSTEAM', 'url': 'https://biosteam.readthedocs.io/en/latest/'},
        {'name': 'Publications', 'url': 'https://scholar.google.com/citations?user=rCGrXaMAAAAJ&hl=en'},
    ],
    'secondary_sidebar_items': [],
    'article_header_start': [],
    'show_prev_next': False,
}

# No side navigation: every page is reached from the top bar.
html_sidebars = {'**': []}
