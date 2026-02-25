"""Mock implementations for Arduino/C embedded functions.

Provides Python re-implementations of Arduino functions for testing.
"""


def arduino_map(x, in_min, in_max, out_min, out_max):
    """Map a value from one range to another.
    
    Arduino equivalent: map(x, in_min, in_max, out_min, out_max)
    """
    return (x - in_min) * (out_max - out_min) // (in_max - in_min) + out_min


def arduino_constrain(x, a, b):
    """Constrain a value to be within a range.
    
    Arduino equivalent: constrain(x, a, b)
    """
    if x < a:
        return a
    elif x > b:
        return b
    return x


class MockUART:
    """Mock UART interface for testing serial communication."""
    
    def __init__(self):
        self.buffer = []
        self.baud_rate = 9600
        self.enabled = True
    
    def begin(self, baud_rate):
        """Initialize UART with specified baud rate."""
        self.baud_rate = baud_rate
        self.buffer = []
    
    def print(self, data):
        """Write data to the buffer."""
        if self.enabled:
            self.buffer.append(str(data))
    
    def println(self, data):
        """Write data with newline to the buffer."""
        if self.enabled:
            self.buffer.append(str(data) + "\n")
    
    def available(self):
        """Return number of bytes available for reading."""
        return len(self.buffer)
    
    def read(self):
        """Read and return a byte from the buffer."""
        if self.buffer:
            return self.buffer.pop(0)
        return -1
    
    def flush(self):
        """Clear the buffer."""
        self.buffer = []
