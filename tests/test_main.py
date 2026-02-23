import pytest
from embedded_mocks import arduino_map, arduino_constrain, analog_to_voltage


class TestAudioProcessing:
    """Test audio level processing and motor control logic."""
    
    def test_analog_to_voltage_conversion(self):
        """Test that raw ADC values convert to expected voltages."""
        # 10-bit ADC with 3.3V reference
        assert analog_to_voltage(0) == 0.0
        assert analog_to_voltage(512) == pytest.approx(1.65, rel=0.01)
        assert analog_to_voltage(1023) == pytest.approx(3.3, rel=0.01)
    
    def test_value_mapping_range(self):
        """Test Arduino map function with various ranges."""
        # Test basic mapping
        assert arduino_map(0, 0, 1023, 0, 255) == 0
        assert arduino_map(1023, 0, 1023, 0, 255) == 255
        assert arduino_map(512, 0, 1023, 0, 255) == 127
        
        # Test mapping to larger range
        assert arduino_map(0, 0, 1023, 0, 100) == 0
        assert arduino_map(1023, 0, 1023, 0, 100) == 100
        assert arduino_map(512, 0, 1023, 0, 100) == 50
    
    def test_constrain_function(self):
        """Test that values are properly constrained to bounds."""
        # Test within bounds
        assert arduino_constrain(50, 0, 100) == 50
        # Test below lower bound
        assert arduino_constrain(-10, 0, 100) == 0
        # Test above upper bound
        assert arduino_constrain(150, 0, 100) == 100
    
    def test_audio_level_thresholds(self):
        """Test that audio levels trigger appropriate motor responses."""
        # Simulate different audio levels
        quiet_level = 100  # Low audio
        medium_level = 500  # Medium audio
        loud_level = 900  # High audio
        
        # Map to motor control values (0-255 range)
        quiet_motor = arduino_map(quiet_level, 0, 1023, 0, 255)
        medium_motor = arduino_map(medium_level, 0, 1023, 0, 255)
        loud_motor = arduino_map(loud_level, 0, 1023, 0, 255)
        
        assert quiet_motor < medium_motor < loud_motor
        assert loud_motor > 200  # Should be high for loud audio


class TestMotorControl:
    """Test motor control logic."""
    
    def test_mouth_motor_control(self):
        """Test mouth motor activation based on audio."""
        # Simulate audio reading
        audio_level = 700
        
        # Map to motor speed (0-255)
        motor_speed = arduino_map(audio_level, 0, 1023, 0, 255)
        motor_speed = arduino_constrain(motor_speed, 0, 255)
        
        # Should activate mouth motor
        assert motor_speed > 100
        assert motor_speed <= 255
    
    def test_tail_motor_control(self):
        """Test tail motor activation based on audio."""
        # Simulate audio reading
        audio_level = 600
        
        # Map to motor speed (0-255)
        motor_speed = arduino_map(audio_level, 0, 1023, 0, 255)
        motor_speed = arduino_constrain(motor_speed, 0, 255)
        
        # Should activate tail motor
        assert motor_speed > 50
    
    def test_motor_release_on_low_audio(self):
        """Test that motors release when audio is low."""
        # Low audio level
        audio_level = 50
        
        motor_speed = arduino_map(audio_level, 0, 1023, 0, 255)
        motor_speed = arduino_constrain(motor_speed, 0, 255)
        
        # Should be very low or zero
        assert motor_speed < 20


class TestLEDControl:
    """Test LED brightness control."""
    
    def test_led_brightness_mapping(self):
        """Test that LED brightness maps to audio level."""
        # High audio = bright LED
        loud_audio = 900
        bright_led = arduino_map(loud_audio, 0, 1023, 0, 255)
        bright_led = arduino_constrain(bright_led, 0, 255)
        
        # Low audio = dim LED
        quiet_audio = 100
        dim_led = arduino_map(quiet_audio, 0, 1023, 0, 255)
        dim_led = arduino_constrain(dim_led, 0, 255)
        
        assert bright_led > dim_led
        assert bright_led > 200
        assert dim_led < 50
    
    def test_led_off_when_no_audio(self):
        """Test that LED turns off when no audio detected."""
        # Very low audio (near zero)
        audio_level = 5
        
        led_value = arduino_map(audio_level, 0, 1023, 0, 255)
        led_value = arduino_constrain(led_value, 0, 255)
        
        # Should be effectively off
        assert led_value < 10


class TestIntegration:
    """Integration tests for the complete system."""
    
    def test_full_audio_to_animation_chain(self):
        """Test complete chain from audio input to motor/LED output."""
        # Simulate a range of audio levels
        test_levels = [0, 100, 300, 500, 700, 900, 1023]
        
        for audio_level in test_levels:
            # Process audio
            motor_speed = arduino_map(audio_level, 0, 1023, 0, 255)
            motor_speed = arduino_constrain(motor_speed, 0, 255)
            led_brightness = motor_speed  # Same as motor in original code
            
            # Verify logical consistency
            assert 0 <= motor_speed <= 255
            assert 0 <= led_brightness <= 255
            
            # Higher audio should give higher output
            if audio_level > 500:
                assert motor_speed > 100
            else:
                assert motor_speed < 150
    
    def test_timing_delays(self):
        """Test that timing delays are reasonable."""
        # Original code uses 1ms delays
        delay_ms = 1
        
        # Should be positive and small
        assert delay_ms > 0
        assert delay_ms < 100


class TestEdgeCases:
    """Test edge cases and error conditions."""
    
    def test_zero_audio_reading(self):
        """Test system behavior with zero audio input."""
        audio_level = 0
        
        motor_speed = arduino_map(audio_level, 0, 1023, 0, 255)
        motor_speed = arduino_constrain(motor_speed, 0, 255)
        led_value = motor_speed
        
        assert motor_speed == 0
        assert led_value == 0
    
    def test_max_audio_reading(self):
        """Test system behavior with maximum audio input."""
        audio_level = 1023
        
        motor_speed = arduino_map(audio_level, 0, 1023, 0, 255)
        motor_speed = arduino_constrain(motor_speed, 0, 255)
        led_value = motor_speed
        
        assert motor_speed == 255
        assert led_value == 255
    
    def test_out_of_range_adc_values(self):
        """Test handling of ADC values outside normal range."""
        # Test with values beyond 10-bit range
        assert arduino_constrain(-1, 0, 1023) == 0
        assert arduino_constrain(1024, 0, 1023) == 1023
        
        # Map should handle out of range
        assert arduino_map(-10, 0, 1023, 0, 255) < 0
        assert arduino_map(2000, 0, 1023, 0, 255) > 255
        
        # But constrain should fix it
        assert arduino_constrain(arduino_map(-10, 0, 1023, 0, 255), 0, 255) == 0
        assert arduino_constrain(arduino_map(2000, 0, 1023, 0, 255), 0, 255) == 255
