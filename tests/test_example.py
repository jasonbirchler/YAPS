"""Tests for the example module."""

from src.example import hello_world, add_numbers


def test_hello_world_default():
    """Test hello_world function with default parameter."""
    result = hello_world()
    assert result == "Hello, World!"


def test_hello_world_with_name():
    """Test hello_world function with custom name."""
    result = hello_world("Python")
    assert result == "Hello, Python!"


def test_add_numbers():
    """Test add_numbers function."""
    result = add_numbers(2, 3)
    assert result == 5


def test_add_numbers_negative():
    """Test add_numbers function with negative numbers."""
    result = add_numbers(-1, 1)
    assert result == 0
