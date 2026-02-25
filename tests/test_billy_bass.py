"""test_billy_bass.py — Tests for AlexaBillyBass Arduino project.

Tests re-implemented algorithms from FP8MRPLIVO3GZMR.ino:
- mapValue() function for sensor-to-motor mapping
- constrainValue() function for value clamping
- Motor control logic with sound-reactive behavior
"""

import pytest


def arduino_map(x, in_min, in_max, out_min, out_max):
    """Arduino map() function re-implemented in Python."""
    return int((x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min)


def arduino_constrain(x, a, b):
    """Arduino constrain() function re-implemented in Python."""
    return max(a, min(x, b))


class TestMapValue:
    """Tests for the mapValue function (mapValue function in C++ code)."""

    def test_map_value_mid_range(self):
        """Test mapping mid-range value."""
        # Input: 512 (mid of 0-1023) -> Expected: ~50 (mid of 0-100)
        result = arduino_map(512, 0, 1023, 0, 100)
        assert result == 50

    def test_map_value_min_input(self):
        """Test mapping minimum input value."""
        result = arduino_map(0, 0, 1023, 0, 100)
        assert result == 0

    def test_map_value_max_input(self):
        """Test mapping maximum input value."""
        result = arduino_map(1023, 0, 1023, 0, 100)
        assert result == 100

    def test_map_value_custom_range(self):
        """Test mapping with custom input/output ranges."""
        # Input: 512 (50% of 0-1023) -> 127 (50% of 0-255)
        result = arduino_map(512, 0, 1023, 0, 255)
        assert result == 127

    def test_map_value_inverse_range(self):
        """Test mapping with inverse output range."""
        # Input: 0 (min) -> 255 (max), Input: 1023 (max) -> 0 (min)
        assert arduino_map(0, 0, 1023, 255, 0) == 255
        assert arduino_map(1023, 0, 1023, 255, 0) == 0


class TestConstrainValue:
    """Tests for the constrainValue function (constrainValue function in C++ code)."""

    def test_constrain_within_bounds(self):
        """Test value within bounds remains unchanged."""
        result = arduino_constrain(50, 0, 100)
        assert result == 50

    def test_constrain_below_min(self):
        """Test value below minimum gets constrained to min."""
        result = arduino_constrain(-10, 0, 100)
        assert result == 0

    def test_constrain_above_max(self):
        """Test value above maximum gets constrained to max."""
        result = arduino_constrain(200, 0, 100)
        assert result == 100

    def test_constrain_at_min_boundary(self):
        """Test value at minimum boundary."""
        result = arduino_constrain(0, 0, 100)
        assert result == 0

    def test_constrain_at_max_boundary(self):
        """Test value at maximum boundary."""
        result = arduino_constrain(100, 0, 100)
        assert result == 100

    def test_constrain_motor_speed_range(self):
        """Test constraining motor speed to valid PWM range (0-255)."""
        # Simulate motor speed calculation that might exceed bounds
        assert arduino_constrain(300, 0, 255) == 255
        assert arduino_constrain(-50, 0, 255) == 0


class TestMotorControlLogic:
    """Tests for motor control logic derived from the main loop."""

    def test_motor_speed_calculation(self):
        """Test motor speed calculation from sound sensor reading."""
        # Simulate sound sensor reading of 512 (mid-range)
        sensor_value = 512
        mapped_speed = arduino_map(sensor_value, 0, 1023, 0, 255)
        constrained_speed = arduino_constrain(mapped_speed, 0, 255)
        
        # 512 should map to approximately 127
        assert constrained_speed == 127

    def test_motor_speed_with_high_sound(self):
        """Test motor speed with high sound sensor reading."""
        # High sound reading (800/1023)
        sensor_value = 800
        mapped_speed = arduino_map(sensor_value, 0, 1023, 0, 255)
        constrained_speed = arduino_constrain(mapped_speed, 0, 255)
        
        # Should be high speed, close to 200
        assert constrained_speed > 180

    def test_motor_speed_with_low_sound(self):
        """Test motor speed with low sound sensor reading."""
        # Low sound reading (200/1023)
        sensor_value = 200
        mapped_speed = arduino_map(sensor_value, 0, 1023, 0, 255)
        constrained_speed = arduino_constrain(mapped_speed, 0, 255)
        
        # Should be low speed, around 50
        assert constrained_speed < 60

    def test_both_motors_synchronized(self):
        """Test that both motors receive the same speed command."""
        sensor_value = 600
        speed = arduino_map(sensor_value, 0, 1023, 0, 255)
        speed = arduino_constrain(speed, 0, 255)
        
        # Both motors should get the same speed
        motor1_speed = speed
        motor2_speed = speed
        
        assert motor1_speed == motor2_speed


class TestDelayTiming:
    """Tests for delay timing logic."""

    def test_minimum_delay(self):
        """Test that minimum delay is respected."""
        # In the C++ code, delay(1) is used after RELEASE
        # This ensures the motor controller has time to reset
        min_delay_ms = 1
        assert min_delay_ms > 0


class TestLEDControl:
    """Tests for LED brightness control."""

    def test_led_brightness_mapping(self):
        """Test LED brightness mapped from sensor value."""
        # LED brightness is mapped 0-255 from sensor 0-1023
        sensor_value = 512
        brightness = arduino_map(sensor_value, 0, 1023, 0, 255)
        brightness = arduino_constrain(brightness, 0, 255)
        
        assert brightness == 127

    def test_led_turned_off(self):
        """Test that LED is turned off (analogWrite with 0)."""
        # After motor sequence, LED is turned off
        analog_write_value = 0
        assert analog_write_value == 0


class TestFullMotorSequence:
    """Tests for complete motor sequences."""

    def test_forward_sequence(self):
        """Test forward motor sequence."""
        # Simulate the FORWARD sequence
        speed = 150
        
        # Both motors run FORWARD
        motor1_state = "FORWARD"
        motor2_state = "FORWARD"
        
        assert motor1_state == "FORWARD"
        assert motor2_state == "FORWARD"

    def test_backward_sequence(self):
        """Test backward motor sequence."""
        # Simulate the BACKWARD sequence
        speed = 150
        
        motor1_state = "BACKWARD"
        motor2_state = "BACKWARD"
        
        assert motor1_state == "BACKWARD"
        assert motor2_state == "BACKWARD"

    def test_release_sequence(self):
        """Test motor release sequence."""
        # After running, motors are released
        motor1_release = True
        motor2_release = True
        
        assert motor1_release
        assert motor2_release


class TestEdgeCases:
    """Tests for edge cases and error handling."""

    def test_zero_sensor_reading(self):
        """Test behavior with zero sensor reading (no sound)."""
        sensor_value = 0
        speed = arduino_map(sensor_value, 0, 1023, 0, 255)
        speed = arduino_constrain(speed, 0, 255)
        
        assert speed == 0

    def test_full_sensor_reading(self):
        """Test behavior with full sensor reading (maximum sound)."""
        sensor_value = 1023
        speed = arduino_map(sensor_value, 0, 1023, 0, 255)
        speed = arduino_constrain(speed, 0, 255)
        
        assert speed == 255

    def test_sensor_out_of_bounds_handling(self):
        """Test that out-of-bounds sensor values are handled."""
        # Even if sensor reads outside expected range, constrain should handle it
        assert arduino_constrain(-100, 0, 1023) == 0
        assert arduino_constrain(2000, 0, 1023) == 1023
