Cortés-Peña Research Group website
==================================

Source of the `website of the Cortés-Peña Research Group
<https://yoelcortes.github.io/cortespenalab/>`_, the Phenomena-Oriented
Systems Engineering Laboratory at the National University of Singapore.

The website is built with `Sphinx <https://www.sphinx-doc.org>`_ and the
`PyData Sphinx Theme <https://pydata-sphinx-theme.readthedocs.io>`_, the same
theme as the `BioSTEAM <https://biosteam.readthedocs.io>`_ documentation. It
is in dark mode only.

Building the website
--------------------

Install the requirements and build the pages::

    pip install -r requirements.txt
    sphinx-build -b html . _build/html

Then open ``_build/html/index.html`` in a browser.

Editing the website
-------------------

Each page is a text file written in reStructuredText:

* ``index.rst``: home page (Vision)
* ``research.rst``: Research
* ``team.rst``: Team
* ``openings.rst``: Openings

The other files set how the website looks:

* ``conf.py``: theme options and the links in the top bar
* ``_templates/layout.html``: banner of the home page
* ``_static/css/custom.css``: colors, banner, and other styling
* ``images``: all images

Images are made for a dark background. Add ``:class: only-dark`` to every new
image so that the theme does not dim it::

    .. image:: images/new_figure.png
       :class: only-dark
       :align: center

Banner
------

The graph in the banner of the home page (``images/banner.svg``) is created by
``banner.py`` with `Graphviz <https://graphviz.org>`_ and the BioSTEAM
colors. The image is part of the repository, so the script only needs to run
to change the graph::

    python banner.py

The script requires Graphviz and the ``graphviz``, ``scipy``, and
``thermosteam`` Python packages. The ``create_banner`` function has options
for the layout (``'top down'``, ``'grid'``, ``'honeycomb'``, ``'organic'``, or
``'clusters'``), the random seed, the number of nodes, and how interconnected
the graph is. For example:

.. code-block:: python

    from banner import create_banner
    create_banner('organic', seed=4, extra_edges=0.5)

Publishing
----------

The website is published on GitHub Pages. Every push to the ``master`` branch
runs ``.github/workflows/pages.yml``, which builds the website with Sphinx and
publishes it.
