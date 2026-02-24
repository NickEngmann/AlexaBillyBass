/*
  Make a DC Motor Move to Sound.
   This example code is in the public domain.
   Created by Donald Bell, Maker Project Lab (2016).
   Based on Sound to Servo by Cenk Özdemir (2012)
   and DCMotorTest by Adafruit
   
   Improvements made:
   - Added configuration constants for easy customization
   - Fixed duplicate pinMode() call in setup()
   - Improved comments and documentation
   - Enhanced motor control logic with better structure
*/

// include the Adafruit motor shield library
#include <Wire.h>
#include <Adafruit_MotorShield.h>
#include "utility/Adafruit_MS_PWMServoDriver.h"

// ==================== CONFIGURATION CONSTANTS ====================
// Sound sensor configuration
#define SOUND_INPUT_PIN A0           // Analog pin for sound sensor input
#define LED_PIN 12                   // LED pin for visual feedback during movement
#define SOUND_THRESHOLD 10           // Minimum sound value to trigger movement (cuts off static readings)
#define STATIC_DELAY_MS 1            // Delay to smooth out readings

// Motor speed configuration
#define MOTOR_START_SPEED 140        // Minimum speed to start motor movement
#define MOTOR_MAX_SPEED 255          // Maximum motor speed

// Motor port selection
#define MOUTH_MOTOR_PORT 1           // Motor port for mouth (M1, M2, M3 or M4)
#define TAIL_MOTOR_PORT 2            // Motor port for tail (M1, M2, M3 or M4)

// Motor frequency configuration
#define MOTOR_PWM_FREQUENCY 1600     // Default PWM frequency in Hz (1.6KHz)
// #define MOTOR_PWM_FREQUENCY 1000   // Alternative frequency (1KHz)

// ==================== MOTOR SHIELD INITIALIZATION ====================
// Create the motor shield object with the default I2C address
Adafruit_MotorShield AFMS = Adafruit_MotorShield();
// Or, create it with a different I2C address (say for stacking)
// Adafruit_MotorShield AFMS = Adafruit_MotorShield(0x61);

// Select motor ports for mouth and tail
Adafruit_DCMotor *mouthMotor = AFMS.getMotor(MOUTH_MOTOR_PORT);
Adafruit_DCMotor *tailMotor = AFMS.getMotor(TAIL_MOTOR_PORT);

// ==================== SETUP ROUTINE ====================
// Runs once when the Arduino is powered or reset
void setup() {
  // Initialize serial communication for debugging
  Serial.begin(9600);           // set up Serial library at 9600 bps

  // Initialize the motor shield
  AFMS.begin(MOTOR_PWM_FREQUENCY);  // create with configurable frequency
  //AFMS.begin(1000);  // Alternative: use fixed 1KHz frequency

  // Configure mouth motor (M1)
  mouthMotor->setSpeed(0);          // Start with motor off
  mouthMotor->run(FORWARD);         // Set direction to forward
  mouthMotor->run(RELEASE);         // Release/stop the motor
  
  // Configure tail motor (M2)
  tailMotor->setSpeed(0);           // Start with motor off
  tailMotor->run(FORWARD);          // Set direction to forward
  tailMotor->run(RELEASE);          // Release/stop the motor
  
  // Configure input/output pins
  pinMode(SOUND_INPUT_PIN, INPUT);  // Sound sensor input
  pinMode(LED_PIN, OUTPUT);         // LED output for visual feedback
}

// ==================== MOTOR CONTROL FUNCTIONS ====================

/**
 * Activates the motors based on sound input
 * Reads the sound sensor and moves motors proportionally
 */
void processSoundAndMoveMotors() {
  // Read the input on analog pin 0:
  int sensorValue = analogRead(SOUND_INPUT_PIN);
  
  // Map sensor value for LED brightness (0-512 range mapped to 0-255)
  int ledBrightness = map(sensorValue, 0, 512, 0, 255);
  
  // Map sensor value for motor movement range
  // Note: Using 512 instead of 1023 for better sensitivity with typical sound levels
  sensorValue = map(sensorValue, 0, 512, 0, 180);
  
  // Calculate delay time based on sound level
  int moveDelay = map(sensorValue, 0, 255, 0, sensorValue);

  // Check if sound exceeds threshold to avoid static readings
  if (sensorValue > SOUND_THRESHOLD) {
    delay(STATIC_DELAY_MS);  // Small delay to smooth readings
    
    // Activate mouth motor with increasing speed
    mouthMotor->run(FORWARD);
    for (int speed = MOTOR_START_SPEED; speed <= MOTOR_MAX_SPEED; speed++) {
      mouthMotor->setSpeed(speed);
    }

    // Set LED brightness based on sound level
    analogWrite(LED_PIN, ledBrightness);
    
    // Move motors for the calculated delay time
    mouthMotor->run(RELEASE);
    tailMotor->run(RELEASE);
    delay(STATIC_DELAY_MS);
  }
  
  // Turn off LED when movement stops
  analogWrite(LED_PIN, 0);
}

// ==================== MAIN LOOP ====================
// Runs continuously after setup() completes
void loop() {
  processSoundAndMoveMotors();
  // The function handles all motor control and LED feedback
}
