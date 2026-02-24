"""Test suite for AlexaBillyBass Arduino project.

Tests re-implemented algorithms from FP8MRPLIVO3GZMR.ino:
- arduino_map: maps values from one range to another
- arduino_constrain: constrains values within a range
- analogRead simulation for audio input
- Motor control logic
"""

import pytest


def arduino_map(x, in_min, in_max, out_min, out_max):
    """Re-implementation of Arduino's map function."""
    return (x - in_min) * (out_max - out_min) // (in_max - in_min) + out_min


def arduino_constrain(x, a, b):
    """Re-implementation of Arduino's constrain function."""
    return max(a, min(x, b))


class TestArduinoHelpers:
    """Test Arduino helper functions."""

    def test_arduino_map_basic(self):
        """Test basic value mapping."""
        # Map 512 from 0-1023 to 0-100 should give ~50
        assert arduino_map(512, 0, 1023, 0, 100) == 50

    def test_arduino_map_edge_min(self):
        """Test mapping minimum value."""
        assert arduino_map(0, 0, 1023, 0, 100) == 0

    def test_arduino_map_edge_max(self):
        """Test mapping maximum value."""
        assert arduino_map(1023, 0, 1023, 0, 100) == 100

    def test_arduino_map_range_conversion(self):
        """Test mapping between different ranges."""
        # Map 50 from 0-100 to 0-255 should give ~127
        assert arduino_map(50, 0, 100, 0, 255) == 127

    def test_arduino_constrain_min(self):
        """Test constraining below minimum."""
        assert arduino_constrain(-10, 0, 100) == 0

    def test_arduino_constrain_max(self):
        """Test constraining above maximum."""
        assert arduino_constrain(110, 0, 100) == 100

    def test_arduino_constrain_within_range(self):
        """Test value within range unchanged."""
        assert arduino_constrain(50, 0, 100) == 50


class TestMotorControl:
    """Test motor control logic."""

    def test_motor_speed_mapping(self):
        """Test that audio values map to motor speeds."""
        # Simulate analogRead returning 512 (mid-range)
        analog_value = 512
        # Map to motor speed range (0-255)
        motor_speed = arduino_map(analog_value, 0, 1023, 0, 255)
        assert motor_speed == 127

    def test_motor_speed_constrained(self):
        """Test that motor speeds are constrained properly."""
        # Even if mapped value exceeds 255, it should be constrained
        analog_value = 1023
        motor_speed = arduino_map(analog_value, 0, 1023, 0, 255)
        constrained_speed = arduino_constrain(motor_speed, 0, 255)
        assert constrained_speed == 255

    def test_motor_idle_state(self):
        """Test that motors release when no audio signal."""
        analog_value = 0
        motor_speed = arduino_map(analog_value, 0, 1023, 0, 255)
        assert motor_speed == 0


class TestAudioProcessing:
    """Test audio signal processing."""

    def test_audio_threshold_detection(self):
        """Test detection of audio above threshold."""
        threshold = 100
        audio_values = [50, 100, 150, 200]
        
        # Count how many values exceed threshold
        active_samples = sum(1 for v in audio_values if v > threshold)
        assert active_samples == 2

    def test_audio_range_normalization(self):
        """Test normalizing audio to usable range."""
        # Simulate typical audio range (200-800) normalized to 0-100
        audio_value = 500
        normalized = arduino_map(audio_value, 200, 800, 0, 100)
        assert normalized == 50


class TestLedControl:
    """Test LED indicator logic."""

    def test_led_on_with_signal(self):
        """Test LED turns on when audio detected."""
        analog_value = 500
        threshold = 100
        
        if analog_value > threshold:
            led_brightness = 255
        else:
            led_brightness = 0
            
        assert led_brightness == 255

    def test_led_off_no_signal(self):
        """Test LED stays off when no audio."""
        analog_value = 50
        threshold = 100
        
        if analog_value > threshold:
            led_brightness = 255
        else:
            led_brightness = 0
            
        assert led_brightness == 0


class TestIntegration:
    """Integration tests for the complete system."""

    def test_full_signal_chain(self):
        """Test complete signal chain from audio to motor."""
        # Simulate audio input
        analog_value = 768  # Strong audio signal
        
        # Map to motor speed range
        motor_speed = arduino_map(analog_value, 0, 1023, 0, 255)
        
        # Constrain to valid PWM range
        constrained_speed = arduino_constrain(motor_speed, 0, 255)
        
        # Verify motor gets appropriate speed
        assert constrained_speed == 191

    def test_system_idle_state(self):
        """Test system behavior when idle."""
        # No audio signal
        analog_value = 0
        
        # Motor should be at 0 speed
        motor_speed = arduino_map(analog_value, 0, 1023, 0, 255)
        motor_speed = arduino_constrain(motor_speed, 0, 255)
        
        # LED should be off
        led_brightness = 255 if analog_value > 100 else 0
        
        assert motor_speed == 0
        assert led_brightness == 0
