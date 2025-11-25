"""
Port class for MIDI input/output communication
"""

from enum import Enum
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass


class PortDirection(Enum):
    """Port direction - INPUT, OUTPUT, or BIDIRECTIONAL"""
    INPUT = "input"
    OUTPUT = "output"
    BIDIRECTIONAL = "bidirectional"


class MidiMessageType(Enum):
    """Types of MIDI messages"""
    NOTE_OFF = "note_off"
    NOTE_ON = "note_on"
    AFTERTOUCH = "aftertouch"
    CONTROL_CHANGE = "control_change"
    PROGRAM_CHANGE = "program_change"
    PITCH_BEND = "pitch_bend"
    MTC_QUARTER_FRAME = "mtc_quarter_frame"
    SONG_POSITION = "song_position"
    SONG_SELECT = "song_select"
    TUNE_REQUEST = "tune_request"
    TIMING_CLOCK = "timing_clock"
    START = "start"
    CONTINUE = "continue"
    STOP = "stop"
    ACTIVE_SENSING = "active_sensing"
    SYSTEM_RESET = "system_reset"


@dataclass
class MidiMessage:
    """Represents a MIDI message"""
    message_type: MidiMessageType
    channel: int  # 0-15 (None for system messages)
    data1: int  # Primary data byte (0-127)
    data2: int  # Secondary data byte (0-127, None if not applicable)
    timestamp: float  # Timestamp in seconds
    raw_data: bytes = None  # Raw MIDI data for system exclusive
    
    def __post_init__(self):
        """Validate message parameters"""
        if self.channel is not None and not 0 <= self.channel <= 15:
            raise ValueError("Channel must be 0-15 or None for system messages")
        if not 0 <= self.data1 <= 127:
            raise ValueError("Data1 must be 0-127")
        if self.data2 is not None and not 0 <= self.data2 <= 127:
            raise ValueError("Data2 must be 0-127 or None")


class Port(ABC):
    """Abstract base class for MIDI ports"""
    
    def __init__(self, name: str, direction: PortDirection):
        self.name = name
        self.direction = direction
        self.is_open = False
        self.message_callbacks: List[Callable[[MidiMessage], None]] = []
    
    @abstractmethod
    def open(self) -> bool:
        """Open the port for communication"""
        pass
    
    @abstractmethod
    def close(self) -> bool:
        """Close the port"""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if the port is available for use"""
        pass
    
    @abstractmethod
    def send_message(self, message: MidiMessage) -> bool:
        """Send a MIDI message"""
        pass
    
    def add_message_callback(self, callback: Callable[[MidiMessage], None]) -> None:
        """Add a callback for incoming messages"""
        self.message_callbacks.append(callback)
    
    def remove_message_callback(self, callback: Callable[[MidiMessage], None]) -> None:
        """Remove a message callback"""
        if callback in self.message_callbacks:
            self.message_callbacks.remove(callback)
    
    def _notify_callbacks(self, message: MidiMessage) -> None:
        """Notify all callbacks of an incoming message"""
        for callback in self.message_callbacks:
            try:
                callback(message)
            except Exception as e:
                # Log error but don't crash
                print(f"Error in MIDI message callback: {e}")
    
    @property
    def status(self) -> Dict[str, Any]:
        """Get port status information"""
        return {
            "name": self.name,
            "direction": self.direction.value,
            "is_open": self.is_open,
            "is_available": self.is_available(),
            "callbacks": len(self.message_callbacks)
        }


class MockPort(Port):
    """Mock port for testing and development"""
    
    def __init__(self, name: str = "Mock Port", direction: PortDirection = PortDirection.BIDIRECTIONAL):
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


class PortManager:
    """Manages multiple MIDI ports"""
    
    def __init__(self):
        self.ports: Dict[str, Port] = {}
        self.discovered_ports: List[str] = []
    
    def discover_ports(self) -> List[str]:
        """Discover available MIDI ports"""
        # This would be implemented with actual MIDI library
        # For now, return empty list to be implemented later
        self.discovered_ports = []
        return self.discovered_ports
    
    def create_port(self, port_name: str, direction: PortDirection, port_type: str = "mock") -> Optional[Port]:
        """Create a new port"""
        if port_type == "mock":
            port = MockPort(port_name, direction)
        else:
            # Other port types would be implemented here
            return None
        
        self.ports[port_name] = port
        return port
    
    def get_port(self, port_name: str) -> Optional[Port]:
        """Get a port by name"""
        return self.ports.get(port_name)
    
    def remove_port(self, port_name: str) -> bool:
        """Remove a port"""
        if port_name in self.ports:
            port = self.ports[port_name]
            if port.is_open:
                port.close()
            del self.ports[port_name]
            return True
        return False
    
    def list_ports(self) -> List[Dict[str, Any]]:
        """Get list of all ports with their status"""
        port_list = []
        for port in self.ports.values():
            port_list.append(port.status)
        return port_list
    
    def get_input_ports(self) -> List[Port]:
        """Get all input ports"""
        return [p for p in self.ports.values() if p.direction in (PortDirection.INPUT, PortDirection.BIDIRECTIONAL)]
    
    def get_output_ports(self) -> List[Port]:
        """Get all output ports"""
        return [p for p in self.ports.values() if p.direction in (PortDirection.OUTPUT, PortDirection.BIDIRECTIONAL)]
    
    def send_to_all_outputs(self, message: MidiMessage) -> int:
        """Send a message to all output ports"""
        sent_count = 0
        for port in self.get_output_ports():
            if port.send_message(message):
                sent_count += 1
        return sent_count
    
    def close_all_ports(self) -> None:
        """Close all open ports"""
        for port in self.ports.values():
            if port.is_open:
                port.close()
