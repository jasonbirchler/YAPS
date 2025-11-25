"""
Push2Port - Push 2 specific MIDI communication using push2python
"""

try:
    import push2python
    PUSH2PYTHON_AVAILABLE = True
except ImportError:
    PUSH2PYTHON_AVAILABLE = False
    push2python = None

from typing import List, Optional, Callable, Dict, Any, Tuple
from dataclasses import dataclass
from ..core.port import Port, PortDirection, MidiMessage, MidiMessageType


@dataclass
class Push2ControlInfo:
    """Information about Push 2 control elements"""
    control_id: str
    control_type: str  # "button", "encoder", "touch_strip", "pad"
    x: int = 0
    y: int = 0
    width: int = 1
    height: int = 1


class Push2Port(Port):
    """Push 2 specific port implementation using push2python"""
    
    # Push 2 control mappings
    PAD_GRID_SIZE = (8, 8)
    BUTTON_LAYOUT = {
        # Top button row (stop, track, clip, etc.)
        'stop_button': (0, 0),
        'track_button': (1, 0),
        'clip_button': (2, 0),
        'scene_button': (3, 0),
        'duplicate_button': (4, 0),
        'automation_button': (5, 0),
        'follow_button': (6, 0),
        
        # Transport controls
        'play_button': (8, 0),
        'record_button': (9, 0),
        'fixed_length_button': (10, 0),
        'metronome_button': (11, 0),
        
        # Right side controls
        'tap_tempo_button': (12, 0),
        'undo_button': (13, 0),
        'quantize_button': (14, 0),
    }
    
    # Pad grid for step sequencing
    PAD_LAYOUT = [(x, y) for y in range(8) for x in range(8)]
    
    def __init__(self, name: str = "Push 2", direction: PortDirection = PortDirection.BIDIRECTIONAL):
        super().__init__(name, direction)
        self.push2_controller = None
        self.control_callbacks: Dict[str, Callable] = {}
        self.pad_callbacks: List[Callable[[int, int, int], None]] = []  # x, y, velocity
        self.display_updates_callback: Optional[Callable] = None
        
        if not PUSH2PYTHON_AVAILABLE:
            raise ImportError("push2python is not available. Install it with: pip install push2python")
    
    def open(self) -> bool:
        """Open the Push 2 connection"""
        try:
            # Initialize Push 2 connection
            self.push2_controller = push2python.Push2(
                # Configuration parameters would go here
                use_pad_velocity=True,
                use_polyphonic_aftertouch=True
            )
            
            # Set up message handlers
            self._setup_handlers()
            
            self.is_open = True
            return True
            
        except Exception as e:
            print(f"Failed to open Push 2 connection: {e}")
            return False
    
    def close(self) -> bool:
        """Close the Push 2 connection"""
        try:
            if self.push2_controller:
                self.push2_controller.disconnect()
                self.push2_controller = None
            
            self.is_open = False
            return True
            
        except Exception as e:
            print(f"Failed to close Push 2 connection: {e}")
            return False
    
    def is_available(self) -> bool:
        """Check if Push 2 is available and connected"""
        try:
            if not PUSH2PYTHON_AVAILABLE or not self.push2_controller:
                return False
            
            return self.push2_controller.is_connected()
            
        except Exception:
            return False
    
    def send_message(self, message: MidiMessage) -> bool:
        """Send a MIDI message to Push 2"""
        if not self.is_open or not self.push2_controller:
            return False
        
        try:
            # Handle Push 2 specific message routing
            if self._is_push2_message(message):
                return self._handle_push2_message(message)
            
            # Forward regular MIDI messages to Push 2
            return self.push2_controller.send_midi_message(
                message.message_type.value,
                message.channel,
                message.data1,
                message.data2
            )
            
        except Exception as e:
            print(f"Failed to send message to Push 2: {e}")
            return False
    
    def _setup_handlers(self) -> None:
        """Set up event handlers for Push 2 controls"""
        if not self.push2_controller:
            return
        
        # Set up button handlers
        for button_name, (x, y) in self.BUTTON_LAYOUT.items():
            self.push2_controller.add_button_handler(
                x, y, lambda *args: self._handle_button_press(button_name, args)
            )
        
        # Set up encoder handlers
        self.push2_controller.add_encoder_handler(
            0, 7,  # encoders 0-7
            lambda encoder_id, delta: self._handle_encoder_change(encoder_id, delta)
        )
        
        # Set up pad handlers
        for x in range(self.PAD_GRID_SIZE[0]):
            for y in range(self.PAD_GRID_SIZE[1]):
                self.push2_controller.add_pad_handler(
                    x, y,
                    lambda pad_x, pad_y, velocity: self._handle_pad_press(pad_x, pad_y, velocity)
                )
        
        # Set up touch strip handler
        self.push2_controller.add_touch_strip_handler(
            lambda position, pressure: self._handle_touch_strip(position, pressure)
        )
    
    def _handle_button_press(self, button_name: str, args) -> None:
        """Handle button press events"""
        button_message = MidiMessage(
            message_type=MidiMessageType.NOTE_ON,
            channel=0,
            data1=self._get_button_note(button_name),
            data2=127,
            timestamp=0.0
        )
        self._notify_callbacks(button_message)
    
    def _handle_encoder_change(self, encoder_id: int, delta: int) -> None:
        """Handle encoder rotation events"""
        encoder_message = MidiMessage(
            message_type=MidiMessageType.CONTROL_CHANGE,
            channel=0,
            data1=21 + encoder_id,  # Push 2 encoder CC numbers
            data2=max(0, min(127, 64 + delta)),
            timestamp=0.0
        )
        self._notify_callbacks(encoder_message)
    
    def _handle_pad_press(self, x: int, y: int, velocity: int) -> None:
        """Handle pad press events"""
        pad_note = self._get_pad_note(x, y)
        
        if velocity > 0:
            # Note on
            pad_message = MidiMessage(
                message_type=MidiMessageType.NOTE_ON,
                channel=0,
                data1=pad_note,
                data2=velocity,
                timestamp=0.0
            )
        else:
            # Note off
            pad_message = MidiMessage(
                message_type=MidiMessageType.NOTE_OFF,
                channel=0,
                data1=pad_note,
                data2=0,
                timestamp=0.0
            )
        
        self._notify_callbacks(pad_message)
        
        # Also notify pad-specific callbacks
        for callback in self.pad_callbacks:
            try:
                callback(x, y, velocity)
            except Exception as e:
                print(f"Error in pad callback: {e}")
    
    def _handle_touch_strip(self, position: int, pressure: int) -> None:
        """Handle touch strip events"""
        # Map position to pitch bend and pressure to aftertouch
        pitch_bend_message = MidiMessage(
            message_type=MidiMessageType.PITCH_BEND,
            channel=0,
            data1=position & 0x7F,  # LSB
            data2=(position >> 7) & 0x7F,  # MSB
            timestamp=0.0
        )
        
        aftertouch_message = MidiMessage(
            message_type=MidiMessageType.AFTERTOUCH,
            channel=0,
            data1=pressure,
            data2=None,
            timestamp=0.0
        )
        
        self._notify_callbacks(pitch_bend_message)
        self._notify_callbacks(aftertouch_message)
    
    def _get_button_note(self, button_name: str) -> int:
        """Get MIDI note number for a button"""
        button_notes = {
            'stop_button': 9,
            'track_button': 25,
            'clip_button': 41,
            'scene_button': 57,
            'duplicate_button': 73,
            'automation_button': 89,
            'follow_button': 105,
            'play_button': 10,
            'record_button': 26,
            'fixed_length_button': 42,
            'metronome_button': 58,
            'tap_tempo_button': 74,
            'undo_button': 90,
            'quantize_button': 106,
        }
        return button_notes.get(button_name, 0)
    
    def _get_pad_note(self, x: int, y: int) -> int:
        """Get MIDI note number for a pad"""
        # Push 2 pad layout - different scales per row
        scale_notes = [
            [0, 2, 4, 5, 7, 9, 11, 12],  # C major scale
            [0, 2, 3, 5, 7, 8, 10, 12],  # C minor scale
            [0, 1, 3, 5, 7, 8, 10, 12],  # C phrygian scale
            [0, 2, 4, 6, 7, 9, 11, 12],  # C lydian scale
            [0, 2, 4, 5, 7, 9, 10, 12],  # C mixolydian scale
            [0, 1, 3, 5, 7, 8, 10, 12],  # C locrian scale
            [0, 2, 3, 5, 7, 9, 10, 12],  # C dorian scale
            [36, 38, 40, 41, 43, 45, 47, 48],  # Drum rack (C1-C2)
        ]
        
        if 0 <= y < len(scale_notes) and 0 <= x < len(scale_notes[y]):
            base_note = scale_notes[y][x]
            # Offset by octave based on row
            octave_offset = (3 - y) * 12  # Different octaves per row
            return base_note + octave_offset + 36  # Base note for Push 2
        
        return 36  # Default to C1
    
    def _is_push2_message(self, message: MidiMessage) -> bool:
        """Check if message is meant for Push 2 specific handling"""
        # Messages with specific note ranges or CC numbers for Push 2
        return (
            0 <= message.data1 <= 127 and  # Valid note/CC range
            (message.channel == 0 or message.channel is None)  # Push 2 typically uses channel 0
        )
    
    def _handle_push2_message(self, message: MidiMessage) -> bool:
        """Handle Push 2 specific messages"""
        try:
            if message.message_type == MidiMessageType.NOTE_ON:
                # Update pad LED
                pad_x, pad_y = self._get_pad_coordinates(message.data1)
                if pad_x is not None and pad_y is not None:
                    self.push2_controller.set_pad_led(pad_x, pad_y, message.data2)
                
            elif message.message_type == MidiMessageType.CONTROL_CHANGE:
                # Update encoder LED ring
                if 21 <= message.data1 <= 28:  # Encoder CC numbers
                    encoder_id = message.data1 - 21
                    self.push2_controller.set_encoder_led_ring(encoder_id, message.data2)
                
                # Update button LED
                button_name = self._get_button_by_cc(message.data1)
                if button_name:
                    self.push2_controller.set_button_led(button_name, message.data2 > 0)
            
            return True
            
        except Exception as e:
            print(f"Error handling Push 2 specific message: {e}")
            return False
    
    def _get_pad_coordinates(self, note: int) -> Tuple[Optional[int], Optional[int]]:
        """Get pad coordinates from note number"""
        # Reverse mapping of _get_pad_note
        # This is simplified - real implementation would be more complex
        for x in range(self.PAD_GRID_SIZE[0]):
            for y in range(self.PAD_GRID_SIZE[1]):
                if self._get_pad_note(x, y) == note:
                    return x, y
        return None, None
    
    def _get_button_by_cc(self, cc: int) -> Optional[str]:
        """Get button name from CC number"""
        if cc in range(21, 29):  # Encoder CCs
            return f"encoder_{cc - 21}"
        return None
    
    # Push 2 specific methods
    def set_pad_led(self, x: int, y: int, velocity: int) -> None:
        """Set pad LED color/brightness"""
        if self.push2_controller and self.is_available():
            self.push2_controller.set_pad_led(x, y, velocity)
    
    def set_display_text(self, line: int, text: str) -> None:
        """Set text on Push 2 display"""
        if self.push2_controller and self.is_available():
            self.push2_controller.set_display_text(line, text)
    
    def update_display(self) -> None:
        """Update Push 2 display"""
        if self.push2_controller and self.is_available():
            self.push2_controller.update_display()
    
    def add_pad_callback(self, callback: Callable[[int, int, int], None]) -> None:
        """Add callback for pad events"""
        self.pad_callbacks.append(callback)
    
    def remove_pad_callback(self, callback: Callable[[int, int, int], None]) -> None:
        """Remove pad callback"""
        if callback in self.pad_callbacks:
            self.pad_callbacks.remove(callback)


class Push2Manager:
    """Manager for Push 2 connections and operations"""
    
    def __init__(self):
        self.push2_port: Optional[Push2Port] = None
    
    def connect(self) -> bool:
        """Connect to Push 2"""
        if self.push2_port and self.push2_port.is_available():
            return True
        
        try:
            self.push2_port = Push2Port()
            return self.push2_port.open()
        except Exception as e:
            print(f"Failed to connect to Push 2: {e}")
            return False
    
    def disconnect(self) -> bool:
        """Disconnect from Push 2"""
        if self.push2_port:
            success = self.push2_port.close()
            self.push2_port = None
            return success
        return True
    
    def is_connected(self) -> bool:
        """Check if Push 2 is connected"""
        return self.push2_port is not None and self.push2_port.is_available()
    
    def get_port(self) -> Optional[Push2Port]:
        """Get the Push 2 port instance"""
        return self.push2_port
