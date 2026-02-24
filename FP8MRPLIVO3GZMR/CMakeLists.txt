# CMakeLists.txt for AlexaBillyBass
# This file enables building and testing the Arduino project

cmake_minimum_required(VERSION 3.10)
project(AlexaBillyBass)

# Set C++ standard
set(CMAKE_CXX_STANDARD 11)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Add test executable
add_executable(billy_bass_tests
    tests/test_billy_bass.cpp
)

# Enable testing
enable_testing()
add_test(NAME BillyBassTests COMMAND billy_bass_tests)
