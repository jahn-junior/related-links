# This file is part of related-links.
#
# Copyright 2025 Canonical Ltd.
#
# This program is free software: you can redistribute it and/or modify it under the
# terms of the GNU Lesser General Public License version 3, as published by the Free
# Software Foundation.
#
# This program is distributed in the hope that it will be useful, but WITHOUT ANY
# WARRANTY; without even the implied warranties of MERCHANTABILITY, SATISFACTORY
# QUALITY, or FITNESS FOR A PARTICULAR PURPOSE. See the GNU Lesser General Public
# License for more details.
#
# You should have received a copy of the GNU Lesser General Public License along with
# this program.  If not, see <http://www.gnu.org/licenses/>.

"""Simple integration tests for related-links extension."""

# Ignore import organization warnings
# ruff: noqa: E402
# ruff: noqa: PLC0415

import sys
from collections.abc import Callable
from pathlib import Path

# Add the extension to the path
sys.path.insert(0, str(Path(__file__).parents[2] / "related_links"))


def test_extension_can_be_imported():
    """Test that the extension can be imported without errors."""
    try:
        import related_links

        assert hasattr(related_links, "setup")
        assert callable(related_links.setup)
    except ImportError as e:
        pytest.fail(f"Failed to import related_links: {e}")


def test_extension_setup_function():
    """Test that the setup function returns correct metadata."""
    from unittest.mock import Mock

    import related_links

    app_mock = Mock()
    app_mock.connect = Mock()

    with patch("related_links.common.add_css") as mock_add_css:
        result = related_links.setup(app_mock)

    assert "version" in result
    assert "parallel_read_safe" in result
    assert "parallel_write_safe" in result
    assert result["parallel_read_safe"] is True
    assert result["parallel_write_safe"] is True


def test_context_functions_work():
    """Test that context functions can be called."""
    from unittest.mock import Mock

    import related_links

    app_mock = Mock()
    pagename = "test"
    templatename = "test.html"
    context: dict[str, str | dict[str, str] | Callable[[str], str]] = {
        "discourse_prefix": ""
    }
    doctree = Mock()

    # Call the setup function
    related_links.add_context_links(app_mock, pagename, templatename, context, doctree)

    # Check that context functions were added
    assert "discourse_links" in context
    assert "related_links" in context
    assert callable(context["discourse_links"])
    assert callable(context["related_links"])

    # Test empty calls
    assert context["discourse_links"]("") == ""
    assert context["related_links"]("") == ""


# Import necessary modules
from unittest.mock import patch

import pytest
