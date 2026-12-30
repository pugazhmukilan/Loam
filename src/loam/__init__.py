"""LOAM — agent foundation CLI."""

from __future__ import annotations

from importlib import metadata

__version__ = "0.1.0"

TAGLINE = "Building the foundation for agent-driven software development."


def package_version() -> str:
    try:
        return metadata.version("loam-foundation")
    except metadata.PackageNotFoundError:
        return __version__
