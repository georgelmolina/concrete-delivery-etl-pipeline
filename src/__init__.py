"""Reusable pipeline code for the products project.

Importing this package never touches the filesystem; configuration is loaded
on demand by :mod:`src.config`, so a broken or missing config file surfaces
where it is used rather than at import time.
"""
