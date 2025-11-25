"""
PimidiPort - Real MIDI communication using pimidipy library
"""

from typing import List, Optional, Callable
from dataclasses import dataclass
from pimidipy import (
    PimidiPy,
    NoteOnEvent,
    NoteOffEvent,
    ControlChangeEvent,
    ProgramChangeEvent,
    PitchBendEvent,
    ChannelPressureEvent,
)
from sequencer.core.port import Port, PortDirection, MidiMessage, MidiMessageType

pimidipy = PimidiPy()

@dataclass
class PimidiPortInfo:
    """Information about an available pimidi port"""

    name: str
    device_id: str
    is_input: bool
    is_output: bool
    manufacturer: str = ""
    model: str = ""


class PimidiPort(Port):
    """Real MIDI port implementation using pimidipy"""

    def __init__(self, name: str, direction: PortDirection, device_id: str = None):
        super().__init__(name, direction)
        self.device_id = device_id
        self.pimidi_port = None
        self._message_handlers: List[Callable[[MidiMessage], None]] = []

    def open(self) -> bool:
        """Open the pimidi port"""
        try:
            if self.direction == PortDirection.INPUT:
                self.pimidi_port = pimidipy.open_input(self.device_id)
                self.pimidi_port.add_callback(self._handle_pimidi_message)
            elif self.direction == PortDirection.OUTPUT:
                self.pimidi_port = pimidipy.open_output(self.device_id)
            else:  # BIDIRECTIONAL
                # Create separate input and output ports
                self.pimidi_port = {
                    "input": pimidipy.open_input(self.device_id),
                    "output": pimidipy.open_output(self.device_id),
                }
                self.pimidi_port["input"].add_callback(self._handle_pimidi_message)

            self.is_open = True
            return True

        except Exception as e:
            print(f"Failed to open pimidi port {self.name}: {e}")
            return False

    def close(self) -> bool:
        """Close the pimidi port"""
        try:
            if self.pimidi_port is None:
                return True

            if isinstance(self.pimidi_port, dict):
                # BIDIRECTIONAL - close both ports
                if "input" in self.pimidi_port:
                    self.pimidi_port["input"].close()
                if "output" in self.pimidi_port:
                    self.pimidi_port["output"].close()
            else:
                # Single direction port
                self.pimidi_port.close()

            self.pimidi_port = None
            self.is_open = False
            return True

        except Exception as e:
            print(f"Failed to close pimidi port {self.name}: {e}")
            return False

    def is_available(self) -> bool:
        """Check if the pimidi port is available"""
        try:
            if self.device_id is None:
                return False

            # Try to get port info to check availability
            available_ports = self.get_available_ports()
            return any(port.device_id == self.device_id for port in available_ports)

        except Exception:
            return False

    def send_message(self, message: MidiMessage) -> bool:
        """Send a MIDI message through the pimidi port"""
        if not self.is_open:
            return False

        try:
            # Convert our MidiMessage to pimidi format
            if self.direction in (PortDirection.OUTPUT, PortDirection.BIDIRECTIONAL):
                # Handle BIDIRECTIONAL output
                output_port = (
                    self.pimidi_port["output"]
                    if isinstance(self.pimidi_port, dict)
                    else self.pimidi_port
                )

                if message.message_type == MidiMessageType.NOTE_ON:
                    event = NoteOnEvent(message.channel, message.data1, message.data2)
                elif message.message_type == MidiMessageType.NOTE_OFF:
                    event = NoteOffEvent(message.channel, message.data1, message.data2)
                elif message.message_type == MidiMessageType.CONTROL_CHANGE:
                    event = ControlChangeEvent(
                        message.channel, message.data1, message.data2
                    )
                elif message.message_type == MidiMessageType.PROGRAM_CHANGE:
                    event = ProgramChangeEvent(message.channel, message.data1)
                elif message.message_type == MidiMessageType.PITCH_BEND:
                    # Convert 14-bit pitch bend to pimidi format
                    pitch_value = (message.data2 << 7) | message.data1
                    event = PitchBendEvent(message.channel, pitch_value)
                else:
                    # For other message types, we'd need to implement them
                    print(
                        f"Unsupported message type for pimidi: {message.message_type}"
                    )
                    return False

                output_port.write(event)

                return True

            return False

        except Exception as e:
            print(f"Failed to send message through pimidi port {self.name}: {e}")
            return False

    def _handle_pimidi_message(self, event) -> None:
        """Handle incoming messages from pimidi"""
        try:
            # Convert pimidi event to our MidiMessage format

            if isinstance(event, NoteOnEvent):
                message_type = MidiMessageType.NOTE_ON
                data1, data2 = event.note, event.velocity
            elif isinstance(event, NoteOffEvent):
                message_type = MidiMessageType.NOTE_OFF
                data1, data2 = event.note, event.velocity
            elif isinstance(event, ControlChangeEvent):
                message_type = MidiMessageType.CONTROL_CHANGE
                data1, data2 = event.param, event.value
            elif isinstance(event, ProgramChangeEvent):
                message_type = MidiMessageType.PROGRAM_CHANGE
                data1, data2 = event.program, 0
            elif isinstance(event, PitchBendEvent):
                message_type = MidiMessageType.PITCH_BEND
                # Convert back to 14-bit format
                pitch_value = event.value
                data1 = pitch_value & 0x7F  # Lower 7 bits
                data2 = (pitch_value >> 7) & 0x7F  # Upper 7 bits
            elif isinstance(event, ChannelPressureEvent):
                message_type = MidiMessageType.AFTERTOUCH
                data1, data2 = 0, event.pressure
            else:
                # Unsupported event type
                return

            midi_message = MidiMessage(
                message_type=message_type,
                channel=event.channel,
                data1=data1,
                data2=data2,
                timestamp=0.0,  # Would need real timestamp from pimidi
            )

            # Notify all callbacks
            self._notify_callbacks(midi_message)

        except Exception as e:
            print(f"Error handling pimidi message: {e}")

    @classmethod
    def get_available_ports(cls) -> List[PimidiPortInfo]:
        """Get list of available pimidi ports"""
        try:
            ports = []

            # Get input ports
            input_ports = pimidipy.list_ports(PortDirection.INPUT)
            for port_info in input_ports:
                ports.append(
                    PimidiPortInfo(
                        name=port_info.port_name,
                        device_id=str(port_info.port_id),
                        is_input=True,
                        is_output=False,
                        manufacturer=getattr(port_info, "manufacturer", ""),
                        model=getattr(port_info, "model", ""),
                    )
                )

            # Get output ports
            output_ports = pimidipy.list_ports(PortDirection.OUTPUT)
            for port_info in output_ports:
                existing_port = next(
                    (p for p in ports if p.device_id == str(port_info.port_id)), None
                )
                if existing_port:
                    existing_port.is_output = True
                else:
                    ports.append(
                        PimidiPortInfo(
                            name=port_info.port_name,
                            device_id=str(port_info.port_id),
                            is_input=False,
                            is_output=True,
                            manufacturer=getattr(port_info, "manufacturer", ""),
                            model=getattr(port_info, "model", ""),
                        )
                    )

            return ports

        except Exception as e:
            print(f"Error getting available pimidi ports: {e}")
            return []

    @classmethod
    def create_from_info(
        cls, port_info: PimidiPortInfo, direction: PortDirection
    ) -> "PimidiPort":
        """Create a PimidiPort from PimidiPortInfo"""
        return cls(
            name=port_info.name, direction=direction, device_id=port_info.device_id
        )


class PimidiManager:
    """Manager for pimidi ports and MIDI communication"""

    def __init__(self):
        self.ports: List[PimidiPort] = []
        self.available_ports: List[PimidiPortInfo] = []

    def discover_ports(self) -> List[PimidiPortInfo]:
        """Discover available MIDI ports using pimidi"""
        self.available_ports = PimidiPort.get_available_ports()
        return self.available_ports

    def create_port(
        self, port_info: PimidiPortInfo, direction: PortDirection
    ) -> Optional[PimidiPort]:
        """Create a port from port info"""
        port = PimidiPort.create_from_info(port_info, direction)
        self.ports.append(port)
        return port

    def get_port_by_name(self, name: str) -> Optional[PimidiPort]:
        """Get a port by name"""
        for port in self.ports:
            if port.name == name:
                return port
        return None

    def close_all_ports(self) -> None:
        """Close all open ports"""
        for port in self.ports:
            if port.is_open:
                port.close()

    def __del__(self):
        """Cleanup when manager is destroyed"""
        self.close_all_ports()
