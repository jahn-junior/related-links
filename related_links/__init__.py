"""Contains the core elements of the related-links extension."""

from related_links import common
from related_links.callback import add_context_links
from sphinx.application import Sphinx
from sphinx.util.typing import ExtensionMetadata


try:
    from ._version import __version__
except ImportError:  # pragma: no cover
    from importlib.metadata import version, PackageNotFoundError

    try:
        __version__ = version("pydantic_kitbash")
    except PackageNotFoundError:
        __version__ = "dev"


def setup(app: Sphinx) -> ExtensionMetadata:
    """Connect the callback function and add custom CSS."""
    app.connect("html-page-context", add_context_links)  # type: ignore[reportUnknownMemberType]
    common.add_css(app, "related-links.css")

    return {
        "version": __version__,
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }


__all__ = ["__version__", "setup"]
