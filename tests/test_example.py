"""test_example.py — Tests for Arduino embedded C algorithms."""
import pytest


def arduino_map(x, in_min, in_max, out_min, out_max):
    """Re-implementation of Arduino's map() function."""
    return (x - in_min) * (out_max - out_min) // (in_max - in_min) + out_min


class ArduinoConstants:
    """Arduino-like constants for testing."""
    
    def map(self, x, in_min, in_max, out_min, out_max):
        """Map a value from one range to another."""
        return (x - in_min) * (out_max - out_min) // (in_max - in_min) + out_min


@pytest.fixture
def arduino():
    """Provides Arduino-like constants and helpers for testing re-implemented logic."""
    return ArduinoConstants()


def test_arduino_map_basic():
    """Test that value mapping works correctly."""
    assert arduino_map(512, 0, 1023, 0, 100) == 50


def test_arduino_map_edge_cases():
    """Test edge cases for value mapping."""
    assert arduino_map(0, 0, 1023, 0, 100) == 0
    assert arduino_map(1023, 0, 1023, 0, 100) == 100
    assert arduino_map(256, 0, 1023, 0, 100) == 25


def test_arduino_map_range_conversion():
    """Test different range conversions."""
    assert arduino_map(100, 0, 200, 0, 50) == 25
    assert arduino_map(75, 0, 150, 0, 100) == 50


def test_arduino_constants(arduino):
    """Test Arduino constants fixture."""
    assert arduino.map(512, 0, 1023, 0, 100) == 50
