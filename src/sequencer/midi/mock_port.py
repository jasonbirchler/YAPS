"""
MockPort - Mock MIDI port for testing
"""

from typing import List
from sequencer.core.port import Port, MidiMessage, PortDirection


class MockPort(Port):
    """Mock port for testing and development"""
    
    def __init__(self, name: str = "Mock Port", direction: PortDirection = PortDirection.BOTH):
        super().__init__(name, direction)
        self.sent_messages: List[MidiMessage] = []
        self._is_available = True
    
    def open(self) -> bool:
        """Open the mock port"""
        if not self._is_available:
            return False
        self.is_open = True
        return True
    
    def close(self) -> bool:
        """Close the mock port"""
        self.is_open = False
        return True
    
    def is_available(self) -> bool:
        """Check if mock port is available"""
        return self._is_available
    
    def send_message(self, message: MidiMessage) -> bool:
        """Send a message through the mock port"""
        if not self.is_open:
            return False
        
        self.sent_messages.append(message)
        return True
    
    def get_sent_messages(self) -> List[MidiMessage]:
        """Get list of messages sent through this port"""
        return self.sent_messages.copy()
    
    def simulate_incoming_message(self, message: MidiMessage) -> None:
        """Simulate an incoming message (for testing)"""
        self._notify_callbacks(message)
    
    def set_available(self, available: bool) -> None:
        """Set port availability (for testing)"""
        self._is_available = available
