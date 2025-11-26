"""
Hardware integration layer - coordinates MIDI communication and Push 2 control
"""

from typing import List, Dict, Any, Callable
from dataclasses import dataclass
from sequencer.midi.port_manager import PortManager
from sequencer.midi.push2_port import Push2Port
from sequencer.midi.midi_port import MidiPort
from sequencer.core.port import MidiMessage, PortDirection
from sequencer.core.session import Session
from sequencer.core.track import Track


@dataclass
class HardwareConfig:
    """Configuration for hardware integration"""
    use_push2: bool = True
    use_pimidi: bool = True
    auto_connect: bool = True
    push2_pad_mode: str = "step_sequencer"  # "step_sequencer", "drum_pad", "melodic"
    midi_input_enabled: bool = True
    midi_output_enabled: bool = True


class HardwareIntegration:
    """Main hardware integration coordinator"""
    
    def __init__(self, session: Session, config: HardwareConfig = None):
        self.session = session
        self.config = config or HardwareConfig()
        
        # Hardware manager
        self.port_manager = PortManager()
        
        # Hardware state
        self.is_initialized = False
        self.hardware_connected = False
        self.push2_connected = False
        
        # Callbacks
        self.message_handlers: List[Callable[[MidiMessage], None]] = []
        self.track_change_callbacks: List[Callable[[int], None]] = []
        self.clip_change_callbacks: List[Callable[[int, int], None]] = []
        self.tempo_change_callbacks: List[Callable[[int], None]] = []
        
        # Current selections
        self.selected_track = 0
        self.selected_clip = 0
        self.current_step = 0
    
    def initialize(self) -> bool:
        """Initialize hardware integration"""
        try:
            # Discover available MIDI ports
            self.port_manager.discover_ports()
            
            # Set up hardware connections
            if self.config.use_push2:
                self._setup_push2_integration()
            
            if self.config.use_pimidi:
                self._setup_pimidi_integration()
            
            self.is_initialized = True
            return True
            
        except Exception as e:
            print(f"Failed to initialize hardware integration: {e}")
            return False
    
    def _setup_push2_integration(self) -> None:
        """Set up Push 2 integration"""
        try:
            # Connect to Push 2
            push2_port = self.port_manager.connect_push2()
            if push2_port:
                self.push2_connected = True
                
                # Set up Push 2 control callbacks
                push2_port.add_message_callback(self._handle_push2_message)
                push2_port.add_pad_callback(self._handle_push2_pad)
                
                print("Push 2 connected successfully")
            else:
                print("Failed to connect to Push 2")
                
        except Exception as e:
            print(f"Error setting up Push 2 integration: {e}")
    
    def _setup_pimidi_integration(self) -> None:
        """Set up MIDI integration"""
        try:
            # Set up generic MIDI ports
            self._setup_midi_ports()
            print("MIDI ports initialized")
            
        except Exception as e:
            print(f"Error setting up MIDI integration: {e}")
    
    def _setup_midi_ports(self) -> None:
        """Set up MIDI ports for session tracks"""
        for track in self.session.tracks:
            if track.device:
                # This would create real MIDI ports for each track's device
                # For now, we'll integrate this with the existing device system
                pass
    
    def connect_hardware(self) -> bool:
        """Connect to all available hardware"""
        try:
            success = True
            
            if self.config.use_push2 and not self.push2_connected:
                push2_port = self.port_manager.connect_push2()
                success &= (push2_port is not None)
                if push2_port:
                    self.push2_connected = True
            
            # Connect other MIDI devices
            if self.config.use_pimidi:
                for track in self.session.tracks:
                    if track.device:
                        # Connect device ports
                        success &= track.connect_device()
            
            self.hardware_connected = success
            return success
            
        except Exception as e:
            print(f"Failed to connect hardware: {e}")
            return False
    
    def disconnect_hardware(self) -> bool:
        """Disconnect from all hardware"""
        try:
            success = True
            
            # Close all ports
            self.port_manager.close_all_ports()
            self.push2_connected = False
            
            # Disconnect MIDI devices
            for track in self.session.tracks:
                if track.device:
                    success &= track.disconnect_device()
            
            self.hardware_connected = False
            return success
            
        except Exception as e:
            print(f"Failed to disconnect hardware: {e}")
            return False
    
    def send_session_update(self) -> None:
        """Send session state to hardware displays"""
        if not self.push2_connected:
            return
        
        try:
            push2_port = self.port_manager.get_push2_port()
            if push2_port:
                self._update_push2_display()
                self._update_push2_leds()
                
        except Exception as e:
            print(f"Failed to send session update to hardware: {e}")
    
    def _update_push2_display(self) -> None:
        """Update Push 2 display with session information"""
        push2_port = self.port_manager.get_push2_port()
        if not push2_port:
            return
        
        # Update display with current session info
        session_info = self.session.get_session_info()
        
        # Line 1: Session name and tempo
        push2_port.set_display_text(0, f"{session_info['name']} {session_info['tempo']} BPM")
        
        # Line 2: Current track and clip
        track = self.session.get_track(self.selected_track)
        if track:
            clip = track.get_clip(self.selected_clip)
            if clip:
                push2_port.set_display_text(1, f"Tr{self.selected_track+1}: {clip.name}")
        
        # Line 3: Scale information
        push2_port.set_display_text(2, f"{session_info['root']} {session_info['scale']}")
        
        # Line 4: Position and status
        position = session_info['current_position']
        status = "PLAY" if session_info['is_playing'] else "STOP"
        push2_port.set_display_text(3, f"{position} {status}")
        
        # Update the display
        push2_port.update_display()
    
    def _update_push2_leds(self) -> None:
        """Update Push 2 LEDs based on session state"""
        push2_port = self.port_manager.get_push2_port()
        if not push2_port:
            return
        
        # Update pad LEDs for step sequencer
        if self.config.push2_pad_mode == "step_sequencer":
            self._update_step_sequencer_leds(push2_port)
        
        # Update transport button LEDs
        self._update_transport_leds(push2_port)
        
        # Update track/clip button LEDs
        self._update_track_leds(push2_port)
    
    def _update_step_sequencer_leds(self, push2_port) -> None:
        """Update pad LEDs for step sequencer mode"""
        track = self.session.get_track(self.selected_track)
        if not track:
            return
        
        sequence = track.get_clip(self.selected_clip).sequence if track.get_clip(self.selected_clip) else None
        if not sequence:
            return
        
        # Set pad LEDs based on sequence steps
        for i, step in enumerate(sequence.steps):
            x = i % 8
            y = i // 8
            
            if y >= 8:  # Only show first 8 rows
                continue
            
            # Color based on step state
            if step.has_data:
                velocity = 127 if step.is_enabled else 64
                push2_port.set_pad_led(x, y, velocity)
            else:
                push2_port.set_pad_led(x, y, 0)  # LED off
        
        # Highlight current step
        if sequence.current_step < len(sequence.steps):
            current_x = sequence.current_step % 8
            current_y = sequence.current_step // 8
            if current_y < 8:
                push2_port.set_pad_led(current_x, current_y, 127)  # Bright for current step
    
    def _update_transport_leds(self, push2_port) -> None:
        """Update transport control LEDs"""
        # Play button LED
        play_led = 127 if self.session.is_playing else 0
        push2_port.set_button_led('play_button', play_led > 0)
        
        # Record button LED
        record_led = 127 if self.session.is_recording else 0
        push2_port.set_button_led('record_button', record_led > 0)
    
    def _update_track_leds(self, push2_port) -> None:
        """Update track/clip selection LEDs"""
        # Track button LEDs
        for i in range(min(8, len(self.session.tracks))):
            button_name = f"track_button_{i}" if i > 0 else "track_button"
            led_value = 127 if i == self.selected_track else 0
            # Note: This would need proper button name mapping
            # push2_port.set_button_led(button_name, led_value > 0)
    
    def _handle_push2_message(self, message: MidiMessage) -> None:
        """Handle messages from Push 2"""
        try:
            # Route message to appropriate handler
            if message.message_type.value.startswith('note'):
                self._handle_push2_note(message)
            elif message.message_type == message.message_type.CONTROL_CHANGE:
                self._handle_push2_control_change(message)
            elif message.message_type == message.message_type.PITCH_BEND:
                self._handle_push2_pitch_bend(message)
            
            # Notify other handlers
            for handler in self.message_handlers:
                try:
                    handler(message)
                except Exception as e:
                    print(f"Error in message handler: {e}")
                    
        except Exception as e:
            print(f"Error handling Push 2 message: {e}")
    
    def _handle_push2_pad(self, x: int, y: int, velocity: int) -> None:
        """Handle Push 2 pad events"""
        if velocity == 0:
            return  # Note off
        
        if self.config.push2_pad_mode == "step_sequencer":
            self._handle_step_sequencer_pad(x, y, velocity)
        elif self.config.push2_pad_mode == "drum_pad":
            self._handle_drum_pad(x, y, velocity)
        elif self.config.push2_pad_mode == "melodic":
            self._handle_melodic_pad(x, y, velocity)
    
    def _handle_step_sequencer_pad(self, x: int, y: int, velocity: int) -> None:
        """Handle pad input for step sequencer mode"""
        track = self.session.get_track(self.selected_track)
        if not track:
            return
        
        clip = track.get_clip(self.selected_clip)
        if not clip:
            return
        
        sequence = clip.sequence
        step_index = y * 8 + x
        
        if step_index < len(sequence.steps):
            # Toggle step on/off
            step = sequence.get_step(step_index)
            if step:
                step.is_enabled = not step.is_enabled
                # Update LED
                self._update_step_sequencer_leds(self.port_manager.get_push2_port())
    
    def _handle_drum_pad(self, x: int, y: int, velocity: int) -> None:
        """Handle pad input for drum pad mode"""
        # Trigger drum note directly
        track = self.session.get_track(self.selected_track)
        if track and track.device:
            note = self._get_drum_note(x, y)
            track.device.send_note_on(note, velocity)
    
    def _handle_melodic_pad(self, x: int, y: int, velocity: int) -> None:
        """Handle pad input for melodic mode"""
        # Play scale note
        track = self.session.get_track(self.selected_track)
        if track and track.device:
            note = self._get_melodic_note(x, y)
            track.device.send_note_on(note, velocity)
    
    def _handle_push2_note(self, message: MidiMessage) -> None:
        """Handle note messages from Push 2"""
        # Route to appropriate track based on MIDI channel or other criteria
        target_track = self.selected_track  # Simplified routing
        track = self.session.get_track(target_track)
        if track and track.device:
            if message.message_type == message.message_type.NOTE_ON:
                track.device.send_note_on(message.data1, message.data2)
            else:
                track.device.send_note_off(message.data1, message.data2)
    
    def _handle_push2_control_change(self, message: MidiMessage) -> None:
        """Handle control change messages from Push 2"""
        # Map encoders to different parameters
        if 21 <= message.data1 <= 28:  # Encoder CCs
            encoder_id = message.data1 - 21
            self._handle_encoder_parameter(encoder_id, message.data2)
    
    def _handle_push2_pitch_bend(self, message: MidiMessage) -> None:
        """Handle pitch bend messages from Push 2"""
        # Map to tempo or other continuous parameter
        pitch_value = (message.data2 << 7) | message.data1
        normalized_value = (pitch_value - 8192) / 8192.0  # -1.0 to 1.0
        
        # Example: adjust tempo
        tempo_change = int(normalized_value * 10)  # +/- 10 BPM
        new_tempo = max(30, min(300, self.session.tempo + tempo_change))
        if new_tempo != self.session.tempo:
            self.session.set_tempo(new_tempo)
            # Notify tempo change callbacks
            for callback in self.tempo_change_callbacks:
                callback(new_tempo)
    
    def _handle_encoder_parameter(self, encoder_id: int, value: int) -> None:
        """Handle parameter changes via encoders"""
        # Map encoders to different session parameters
        if encoder_id == 0:
            # Tempo encoder
            self.session.set_tempo(value)
        elif encoder_id == 1:
            # Volume encoder (selected track)
            track = self.session.get_track(self.selected_track)
            if track:
                volume = value / 127.0
                track.set_volume(volume)
        # Add more parameter mappings as needed
    
    def _get_drum_note(self, x: int, y: int) -> int:
        """Get drum note for pad coordinates"""
        drum_notes = [
            [36, 38, 42, 46, 39, 43, 47, 49],  # Kick, Snare, Hi-hat, etc.
            [36, 38, 42, 46, 39, 43, 47, 49],
            [36, 38, 42, 46, 39, 43, 47, 49],
            [36, 38, 42, 46, 39, 43, 47, 49],
        ]
        
        if 0 <= y < len(drum_notes) and 0 <= x < len(drum_notes[y]):
            return drum_notes[y][x]
        return 36  # Default kick
    
    def _get_melodic_note(self, x: int, y: int) -> int:
        """Get melodic note for pad coordinates"""
        # Scale-based note mapping
        scale_notes = [0, 2, 4, 5, 7, 9, 11, 12]  # Major scale
        
        if 0 <= y < 8 and 0 <= x < len(scale_notes):
            octave = 3 + y  # Different octaves per row
            note = scale_notes[x] + (octave * 12)
            return min(127, note)
        return 60  # Default middle C
    
    # Public interface methods
    def add_message_handler(self, handler: Callable[[MidiMessage], None]) -> None:
        """Add handler for MIDI messages"""
        self.message_handlers.append(handler)
    
    def add_track_change_callback(self, callback: Callable[[int], None]) -> None:
        """Add callback for track changes"""
        self.track_change_callbacks.append(callback)
    
    def add_clip_change_callback(self, callback: Callable[[int, int], None]) -> None:
        """Add callback for clip changes"""
        self.clip_change_callbacks.append(callback)
    
    def add_tempo_change_callback(self, callback: Callable[[int], None]) -> None:
        """Add callback for tempo changes"""
        self.tempo_change_callbacks.append(callback)
    
    def set_selected_track(self, track_index: int) -> None:
        """Set the selected track"""
        if 0 <= track_index < len(self.session.tracks):
            self.selected_track = track_index
            self.send_session_update()
            
            for callback in self.track_change_callbacks:
                callback(track_index)
    
    def set_selected_clip(self, clip_index: int) -> None:
        """Set the selected clip"""
        if 0 <= clip_index < 8:
            self.selected_clip = clip_index
            self.send_session_update()
            
            for callback in self.clip_change_callbacks:
                callback(self.selected_track, clip_index)
    
    def get_status(self) -> Dict[str, Any]:
        """Get hardware integration status"""
        return {
            "is_initialized": self.is_initialized,
            "hardware_connected": self.hardware_connected,
            "push2_connected": self.push2_connected,
            "selected_track": self.selected_track,
            "selected_clip": self.selected_clip,
            "push2_pad_mode": self.config.push2_pad_mode,
            "available_midi_ports": len(self.port_manager.available_midi_ports)
        }
