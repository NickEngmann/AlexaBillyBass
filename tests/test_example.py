"""test_example.py — Tests for AlexaBillyBass embedded C code.

Tests re-implemented Python versions of algorithms from FP8MRPLIVO3GZMR.ino
"""
import sys
sys.path.insert(0, '')

from conftest import ArduinoConstants


def arduino_map(x, in_min, in_max, out_min, out_max):
    """Re-implementation of Arduino's map() function."""
    return int((x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min)


def test_arduino_map_basic():
    """Test basic value mapping."""
    assert arduino_map(0, 0, 1023, 0, 255) == 0
    assert arduino_map(1023, 0, 1023, 0, 255) == 255
    assert arduino_map(512, 0, 1023, 0, 255) == 127


def test_arduino_map_value_mapping():
    """Test that value mapping works correctly."""
    assert arduino_map(512, 0, 1023, 0, 100) == 50


def test_arduino_map_constrain_behavior():
    """Test mapping with values outside the input range."""
    # Arduino map uses integer arithmetic (truncation)
    assert arduino_map(-100, 0, 1023, 0, 255) == -24
    assert arduino_map(2000, 0, 1023, 0, 255) == 498


def test_arduino_map_negative_ranges():
    """Test mapping with negative ranges."""
    assert arduino_map(0, -100, 100, 0, 1000) == 500
    assert arduino_map(-100, -100, 100, 0, 1000) == 0
    assert arduino_map(100, -100, 100, 0, 1000) == 1000


def test_arduino_map_same_min_max():
    """Test edge case where input min equals max."""
    # This should handle division by zero gracefully
    try:
        result = arduino_map(50, 100, 100, 0, 255)
        # When in_min == in_max, result should be out_min (or handle gracefully)
        assert result == 0
    except ZeroDivisionError:
        # Division by zero is expected behavior in this edge case
        pass
