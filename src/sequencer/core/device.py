"""
Device class for representing MIDI devices
"""

from typing import List, Dict, Optional, Any
from dataclasses import dataclass, field
from .port import Port, PortDirection, MidiMessage, MidiMessageType


@dataclass
class CCMap:
    """Represents a CC map for a device"""
    name: str = "Default CC Map"
    cc_sections: List['CCSection'] = field(default_factory=list)
    
    def __post_init__(self):
        """Initialize default CC sections if empty"""
        if not self.cc_sections:
            self.cc_sections = [
                CCSection("Volume", [64]),  # CC 64 = Sustain, using as volume for example
                CCSection("Pan", [10]),     # CC 10 = Pan
                CCSection("Expression", [11]),  # CC 11 = Expression
            ]


@dataclass 
class CCSection:
    """Represents a section of related CCs"""
    name: str
    cc_numbers: List[int]
    
    def __post_init__(self):
        """Validate CC numbers"""
        for cc in self.cc_numbers:
            if not 0 <= cc <= 127:
                raise ValueError(f"CC number must be 0-127, got {cc}")


@dataclass
class Device:
    """Represents a MIDI device with ports and configuration"""
    name: str
    ports: List[Port] = field(default_factory=list)
    midi_channel: int = 0  # 0-15 (MIDI channels 1-16)
    cc_map: CCMap = field(default_factory=CCMap)
    device_type: str = "generic"  # e.g., "synthesizer", "drum_machine", "effect"
    
    # Device properties
    is_enabled: bool = True
    is_connected: bool = False
    manufacturer: str = ""
    model: str = ""
    
    # Routing and filtering
    input_enabled: bool = True
    output_enabled: bool = True
    
    def __post_init__(self):
        """Validate device parameters"""
        if not 0 <= self.midi_channel <= 15:
            raise ValueError(f"MIDI channel must be 0-15, got {self.midi_channel}")
    
    def add_port(self, port: Port) -> None:
        """Add a port to this device"""
        if port not in self.ports:
            self.ports.append(port)
    
    def remove_port(self, port: Port) -> None:
        """Remove a port from this device"""
        if port in self.ports:
            self.ports.remove(port)
    
    def get_input_ports(self) -> List[Port]:
        """Get input ports for this device"""
        return [p for p in self.ports if p.direction in (PortDirection.INPUT, PortDirection.BIDIRECTIONAL)]
    
    def get_output_ports(self) -> List[Port]:
        """Get output ports for this device"""
        return [p for p in self.ports if p.direction in (PortDirection.OUTPUT, PortDirection.BIDIRECTIONAL)]
    
    def connect(self) -> bool:
        """Connect to the device"""
        success = True
        for port in self.ports:
            if not port.open():
                success = False
        self.is_connected = success
        return success
    
    def disconnect(self) -> bool:
        """Disconnect from the device"""
        success = True
        for port in self.ports:
            if not port.close():
                success = False
        self.is_connected = False
        return success
    
    def send_note_on(self, note: int, velocity: int, channel: int = None) -> bool:
        """Send a note on message"""
        if channel is None:
            channel = self.midi_channel
        
        message = MidiMessage(
            message_type=MidiMessageType.NOTE_ON,
            channel=channel,
            data1=note,
            data2=velocity,
            timestamp=0.0
        )
        
        return self._send_message_to_outputs(message)
    
    def send_note_off(self, note: int, velocity: int = 0, channel: int = None) -> bool:
        """Send a note off message"""
        if channel is None:
            channel = self.midi_channel
        
        message = MidiMessage(
            message_type=MidiMessageType.NOTE_OFF,
            channel=channel,
            data1=note,
            data2=velocity,
            timestamp=0.0
        )
        
        return self._send_message_to_outputs(message)
    
    def send_control_change(self, cc_number: int, value: int, channel: int = None) -> bool:
        """Send a control change message"""
        if channel is None:
            channel = self.midi_channel
        
        message = MidiMessage(
            message_type=MidiMessageType.CONTROL_CHANGE,
            channel=channel,
            data1=cc_number,
            data2=value,
            timestamp=0.0
        )
        
        return self._send_message_to_outputs(message)
    
    def send_program_change(self, program: int, channel: int = None) -> bool:
        """Send a program change message"""
        if channel is None:
            channel = self.midi_channel
        
        message = MidiMessage(
            message_type=MidiMessageType.PROGRAM_CHANGE,
            channel=channel,
            data1=program,
            data2=None,
            timestamp=0.0
        )
        
        return self._send_message_to_outputs(message)
    
    def send_pitch_bend(self, value: int, channel: int = None) -> bool:
        """Send a pitch bend message"""
        if channel is None:
            channel = self.midi_channel
        
        message = MidiMessage(
            message_type=MidiMessageType.PITCH_BEND,
            channel=channel,
            data1=value & 0x7F,  # LSB
            data2=(value >> 7) & 0x7F,  # MSB
            timestamp=0.0
        )
        
        return self._send_message_to_outputs(message)
    
    def _send_message_to_outputs(self, message: MidiMessage) -> bool:
        """Send a message to all output ports"""
        if not self.is_enabled or not self.output_enabled:
            return False
        
        success = False
        for port in self.get_output_ports():
            if port.send_message(message):
                success = True
        
        return success
    
    def configure_cc_map(self, cc_map: CCMap) -> None:
        """Configure the CC map for this device"""
        self.cc_map = cc_map
    
    def add_cc_section(self, name: str, cc_numbers: List[int]) -> None:
        """Add a CC section to the device's CC map"""
        section = CCSection(name, cc_numbers)
        self.cc_map.cc_sections.append(section)
    
    def get_cc_sections(self) -> List[CCSection]:
        """Get all CC sections for this device"""
        return self.cc_map.cc_sections.copy()
    
    @classmethod
    def create_synthesizer(cls, name: str, channel: int = 0) -> 'Device':
        """Create a synthesizer device with default configuration"""
        device = Device(
            name=name,
            midi_channel=channel,
            device_type="synthesizer",
            manufacturer="Generic"
        )
        
        # Add typical synthesizer CC map
        cc_map = CCMap(name="Synthesizer CC Map")
        cc_map.cc_sections = [
            CCSection("Filter", [74, 71]),  # Cutoff, Resonance
            CCSection("Envelope", [73, 75, 72]),  # Attack, Decay, Release
            CCSection("LFO", [77, 76]),  # Vibrato, LFO Rate
            CCSection("Master", [7, 10, 11]),  # Volume, Pan, Expression
        ]
        device.configure_cc_map(cc_map)
        
        return device
    
    @classmethod
    def create_drum_machine(cls, name: str) -> 'Device':
        """Create a drum machine device"""
        device = Device(
            name=name,
            midi_channel=9,  # Drum channel by convention
            device_type="drum_machine",
            manufacturer="Generic"
        )
        
        # Drum machines typically don't use CC much, focus on note triggers
        cc_map = CCMap(name="Drum Machine CC Map")
        cc_map.cc_sections = [
            CCSection("Master", [7, 10]),  # Volume, Pan
            CCSection("Effects", [91, 93]),  # Reverb, Chorus
        ]
        device.configure_cc_map(cc_map)
        
        return device
    
    def get_status(self) -> Dict[str, Any]:
        """Get comprehensive device status"""
        return {
            "name": self.name,
            "device_type": self.device_type,
            "manufacturer": self.manufacturer,
            "model": self.model,
            "midi_channel": self.midi_channel + 1,  # Convert to 1-16 for display
            "is_enabled": self.is_enabled,
            "is_connected": self.is_connected,
            "ports": len(self.ports),
            "input_ports": len(self.get_input_ports()),
            "output_ports": len(self.get_output_ports()),
            "cc_sections": len(self.cc_map.cc_sections),
            "input_enabled": self.input_enabled,
            "output_enabled": self.output_enabled,
        }
    
    def __str__(self) -> str:
        """String representation"""
        status = "connected" if self.is_connected else "disconnected"
        return f"Device('{self.name}', ch={self.midi_channel+1}, {status})"
    
    def __repr__(self) -> str:
        """Detailed string representation"""
        return (f"Device(name='{self.name}', type='{self.device_type}', "
                f"channel={self.midi_channel}, ports={len(self.ports)})")
