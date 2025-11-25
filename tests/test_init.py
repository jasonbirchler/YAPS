"""Test package for the project."""

from src import __version__


def test_version():
    """Test that the version is defined."""
    assert __version__ is not None


def test_package_import():
    """Test that the main package can be imported."""
    import src
    assert hasattr(src, "__version__")
