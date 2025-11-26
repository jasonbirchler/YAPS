"""
Core MIDI port abstractions for sequencer
"""

from enum import Enum
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass

from pimidipy import PortDirection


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
