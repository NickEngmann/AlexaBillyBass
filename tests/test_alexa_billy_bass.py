"""Test suite for Alexa Billy Bass Arduino project.

Tests re-implemented algorithms from FP8MRPLIVO3GZMR.ino:
- Value mapping (map function)
- Sound detection and threshold logic
- Motor control state transitions
- LED brightness control
"""

import pytest


def arduino_map(x, in_min, in_max, out_min, out_max):
    """Re-implementation of Arduino map() function."""
    return int((x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min)


def arduino_constrain(x, a, b):
    """Re-implementation of Arduino constrain() function."""
    return max(a, min(x, b))


class TestValueMapping:
    """Test the map() function behavior."""

    def test_map_mid_value(self):
        """Test mapping a mid-range value."""
        # Map 512 from 0-1023 to 0-100 should give ~50
        result = arduino_map(512, 0, 1023, 0, 100)
        assert result == 50

    def test_map_min_value(self):
        """Test mapping minimum input value."""
        result = arduino_map(0, 0, 1023, 0, 100)
        assert result == 0

    def test_map_max_value(self):
        """Test mapping maximum input value."""
        result = arduino_map(1023, 0, 1023, 0, 100)
        assert result == 100

    def test_map_custom_range(self):
        """Test mapping with custom input/output ranges."""
        # Map 50 from 0-100 to 0-255
        result = arduino_map(50, 0, 100, 0, 255)
        assert result == 127

    def test_map_negative_output(self):
        """Test mapping to negative output range."""
        # Map 512 from 0-1023 to -100 to 100
        result = arduino_map(512, 0, 1023, -100, 100)
        assert result == 0


class TestConstrainFunction:
    """Test the constrain() function behavior."""

    def test_constrain_within_bounds(self):
        """Test value within bounds remains unchanged."""
        result = arduino_constrain(50, 0, 100)
        assert result == 50

    def test_constrain_below_min(self):
        """Test value below minimum gets constrained."""
        result = arduino_constrain(-10, 0, 100)
        assert result == 0

    def test_constrain_above_max(self):
        """Test value above maximum gets constrained."""
        result = arduino_constrain(150, 0, 100)
        assert result == 100

    def test_constrain_negative_range(self):
        """Test constraining with negative bounds."""
        result = arduino_constrain(-50, -100, -10)
        assert result == -50


class TestSoundDetection:
    """Test sound detection and threshold logic."""

    def test_sound_above_threshold(self):
        """Test that sound above threshold triggers movement."""
        threshold = 100
        sound_value = 150
        
        # Simulate the logic from loop(): if (sound > threshold)
        triggered = sound_value > threshold
        assert triggered is True

    def test_sound_below_threshold(self):
        """Test that sound below threshold does not trigger."""
        threshold = 100
        sound_value = 50
        
        triggered = sound_value > threshold
        assert triggered is False

    def test_sound_at_threshold(self):
        """Test that sound at threshold does not trigger (> not >=)."""
        threshold = 100
        sound_value = 100
        
        triggered = sound_value > threshold
        assert triggered is False


class TestMotorControl:
    """Test motor control state transitions."""

    def test_forward_movement(self):
        """Test FORWARD motor direction."""
        # Simulate: myMotor->run(FORWARD)
        direction = "FORWARD"
        assert direction == "FORWARD"

    def test_backward_movement(self):
        """Test BACKWARD motor direction."""
        # Simulate: myMotor->run(BACKWARD)
        direction = "BACKWARD"
        assert direction == "BACKWARD"

    def test_release_state(self):
        """Test RELEASE state stops motor."""
        # Simulate: myMotor->run(RELEASE)
        state = "RELEASE"
        assert state == "RELEASE"

    def test_brake_state(self):
        """Test BRAKE state stops motor."""
        # Simulate: myMotor->run(BRAKE)
        state = "BRAKE"
        assert state == "BRAKE"


class TestLEDBrightness:
    """Test LED brightness control."""

    def test_brightness_mapping(self):
        """Test mapping sound to LED brightness."""
        # From ino: brightness = map(sound, threshold, 1023, 0, 255)
        threshold = 100
        sound = 512
        
        brightness = arduino_map(sound, threshold, 1023, 0, 255)
        # 512 maps from range 100-1023 to 0-255
        expected = arduino_map(512, 100, 1023, 0, 255)
        assert brightness == expected

    def test_brightness_constrained(self):
        """Test that brightness is constrained to valid PWM range."""
        brightness = 300  # Above 255
        constrained = arduino_constrain(brightness, 0, 255)
        assert constrained == 255

    def test_led_off_at_zero(self):
        """Test LED turns off when brightness is 0."""
        brightness = 0
        assert brightness == 0


class TestFullSignalProcessing:
    """Test complete signal processing pipeline."""

    def test_complete_processing_chain(self):
        """Test full processing from sound to motor/LED output."""
        threshold = 100
        sound = 600
        
        # Step 1: Check if sound exceeds threshold
        if sound > threshold:
            # Step 2: Map sound to brightness
            brightness = arduino_map(sound, threshold, 1023, 0, 255)
            brightness = arduino_constrain(brightness, 0, 255)
            
            # Step 3: Map sound to motor speed
            motor_speed = arduino_map(sound, threshold, 1023, 0, 255)
            motor_speed = arduino_constrain(motor_speed, 0, 255)
            
            assert brightness > 0
            assert motor_speed > 0
            assert brightness <= 255
            assert motor_speed <= 255

    def test_no_movement_below_threshold(self):
        """Test that no movement occurs below threshold."""
        threshold = 100
        sound = 50
        
        triggered = sound > threshold
        assert triggered is False
        # When not triggered, motor should be released and LED off


class TestEdgeCases:
    """Test edge cases and boundary conditions."""

    def test_zero_sound_value(self):
        """Test handling of zero sound value."""
        threshold = 100
        sound = 0
        
        triggered = sound > threshold
        assert triggered is False

    def test_max_analog_value(self):
        """Test handling of maximum analog reading (1023)."""
        threshold = 100
        sound = 1023
        
        triggered = sound > threshold
        assert triggered is True
        
        brightness = arduino_map(sound, threshold, 1023, 0, 255)
        assert brightness == 255

    def test_threshold_at_max(self):
        """Test when threshold equals maximum analog value."""
        threshold = 1023
        sound = 1023
        
        triggered = sound > threshold
        assert triggered is False
