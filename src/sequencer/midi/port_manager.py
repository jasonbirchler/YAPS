"""
Unified MIDI port manager
"""

from typing import List, Dict, Optional, Union, Type, Any
from sequencer.core.port import Port, PortDirection, MidiMessage
from sequencer.midi.midi_port import MidiPort, MidiPortInfo
from sequencer.midi.push2_port import Push2Port, PUSH2PYTHON_AVAILABLE
from sequencer.midi.mock_port import MockPort


class PortManager:
    """Unified manager for all MIDI port types"""
    
    def __init__(self):
        self.ports: Dict[str, Port] = {}
        self.available_midi_ports: List[MidiPortInfo] = []
        self.push2_available = PUSH2PYTHON_AVAILABLE
    
    def discover_ports(self) -> Dict[str, List]:
        """Discover all available MIDI ports"""
        result = {
            "midi": [],
            "push2": []
        }
        
        # Discover MIDI ports
        self.available_midi_ports = MidiPort.get_available_ports()
        result["midi"] = self.available_midi_ports
        
        # Check Push2 availability
        result["push2"] = ["Push 2"] if self.push2_available else []
        
        return result
    
    def create_port(self, port_type: str, **kwargs) -> Optional[Port]:
        """Create a port of the specified type"""
        if port_type == "midi":
            port = self._create_midi_port(**kwargs)
        elif port_type == "push2":
            port = self._create_push2_port(**kwargs)
        elif port_type == "mock":
            port = self._create_mock_port(**kwargs)
        else:
            return None
        
        if port:
            self.ports[port.name] = port
        
        return port
    
    def _create_midi_port(self, name: str, direction: PortDirection, device_id: str = None) -> Optional[MidiPort]:
        """Create a MIDI port"""
        try:
            port = MidiPort(name, direction, device_id)
            return port
        except Exception as e:
            print(f"Failed to create MIDI port: {e}")
            return None
    
    def _create_push2_port(self, name: str = "Push 2", direction: PortDirection = PortDirection.BOTH) -> Optional[Push2Port]:
        """Create a Push 2 port"""
        if not PUSH2PYTHON_AVAILABLE:
            print("Push2Python is not available")
            return None
        
        try:
            port = Push2Port(name, direction)
            return port
        except Exception as e:
            print(f"Failed to create Push 2 port: {e}")
            return None
    
    def _create_mock_port(self, name: str = "Mock Port", direction: PortDirection = PortDirection.BOTH) -> MockPort:
        """Create a mock port for testing"""
        return MockPort(name, direction)
    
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
    
    def get_ports_by_type(self, port_type: Type[Port]) -> List[Port]:
        """Get all ports of a specific type"""
        return [p for p in self.ports.values() if isinstance(p, port_type)]
    
    def get_input_ports(self) -> List[Port]:
        """Get all input ports"""
        return [p for p in self.ports.values() if p.direction in (PortDirection.INPUT, PortDirection.BOTH)]
    
    def get_output_ports(self) -> List[Port]:
        """Get all output ports"""
        return [p for p in self.ports.values() if p.direction in (PortDirection.OUTPUT, PortDirection.BOTH)]
    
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
    
    def create_port_from_info(self, port_info: MidiPortInfo, direction: PortDirection) -> Optional[MidiPort]:
        """Create a MIDI port from port info"""
        return self._create_midi_port(
            name=port_info.name, 
            direction=direction, 
            device_id=port_info.device_id
        )
    
    def get_push2_port(self) -> Optional[Push2Port]:
        """Get the Push2 port if available"""
        push2_ports = self.get_ports_by_type(Push2Port)
        return push2_ports[0] if push2_ports else None
    
    def connect_push2(self) -> Optional[Push2Port]:
        """Connect to Push2 and return the port"""
        if not self.push2_available:
            return None
            
        push2_port = self.get_push2_port()
        if push2_port:
            if not push2_port.is_open:
                push2_port.open()
            return push2_port
            
        # Create new Push2 port
        push2_port = self._create_push2_port()
        if push2_port:
            push2_port.open()
        return push2_port
