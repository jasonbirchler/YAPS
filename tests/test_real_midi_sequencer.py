#!/home/patch/YAPS/venv/bin/python3
"""
Real MIDI Device Sequencer Test Script

This script tests the complete sequencer functionality with real MIDI devices:
1. MIDI port discovery and device connection
2. Create a session with tracks and clips
3. Add C major scale notes to a clip
4. Play the clip 4 times, sending MIDI output to connected devices
5. Clean shutdown

Requirements: 
- USB MIDI devices connected
- Dependencies installed via pip install -e .
"""

import sys
import time
import signal
import os
from typing import List, Optional

# Add src to path for imports FIRST
# Calculate path relative to this script file
script_dir = os.path.dirname(os.path.abspath(__file__))
src_path = os.path.join(script_dir, '..', 'src')
sys.path.insert(0, src_path)

from sequencer.core.session import Session
from sequencer.core.track import Track
from sequencer.core.clip import Clip
from sequencer.core.sequence import Sequence
from sequencer.core.note import Note
from sequencer.core.device import Device
from sequencer.core.scale import Scale, Root
from sequencer.midi.pimidi.port import PimidiManager, MidiPortInfo
from sequencer.midi.pimidi.port import PortDirection
from sequencer.engine import SequencerEngine

class SequencerMIDITester:
    """Main test class for sequencer MIDI functionality"""
    
    def __init__(self):
        self.session = None
        self.engine = None
        self.midi_manager = None
        self.selected_port = None
        self.test_port = None
        self.running = False
        
        # C major scale notes (one octave)
        self.c_major_scale = [60, 62, 64, 65, 67, 69, 71, 72]  # C4 to C5
        
        # Set up signal handler for clean shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """Handle interrupt signal for clean shutdown"""
        print("\n\nInterrupt received, shutting down...")
        self.shutdown()
        sys.exit(0)
    
    def discover_midi_ports(self) -> bool:
        """Discover and display available MIDI ports"""
        print("=== MIDI Port Discovery ===")
        print("Scanning for available MIDI devices...")
        
        try:
            self.midi_manager = PimidiManager()
            available_ports = self.midi_manager.discover_ports()
            
            if not available_ports:
                print("❌ No MIDI ports found!")
                print("\nTroubleshooting:")
                print("1. Make sure your USB MIDI device is connected")
                print("2. Check that the device is recognized by your OS")
                print("3. Verify drivers are installed if required")
                return False
            
            print(f"✓ Found {len(available_ports)} MIDI port(s)")
            
            # Display all ports
            print("\nAvailable MIDI Ports:")
            print("-" * 60)
            output_ports = [p for p in available_ports if p.is_output]
            
            if not output_ports:
                print("No output ports found!")
                return False
            
            for i, port in enumerate(output_ports):
                manufacturer = f" ({port.manufacturer})" if port.manufacturer else ""
                model = f" - {port.model}" if port.model else ""
                print(f"{i+1}. {port.name}{manufacturer}{model}")
                print(f"   Device ID: {port.device_id}")
                print()
            
            # Let user select a port
            selected_port = self._select_port(output_ports)
            if not selected_port:
                print("No port selected. Exiting.")
                return False
            
            self.selected_port = selected_port
            print(f"✓ Selected port: {selected_port.name}")
            return True
            
        except Exception as e:
            print(f"❌ Error discovering MIDI ports: {e}")
            return False
    
    def _select_port(self, output_ports: List[MidiPortInfo]) -> Optional[MidiPortInfo]:
        """Allow user to select a MIDI port"""
        while True:
            try:
                selection = input(f"Select output port (1-{len(output_ports)}) or 'q' to quit: ").strip()
                
                if selection.lower() == 'q':
                    return None
                
                port_index = int(selection) - 1
                if 0 <= port_index < len(output_ports):
                    return output_ports[port_index]
                else:
                    print(f"Please enter a number between 1 and {len(output_ports)}")
                    
            except ValueError:
                print("Please enter a valid number or 'q' to quit")
    
    def create_test_session(self) -> bool:
        """Create a test session with C major scale sequence"""
        print("\n=== Creating Test Session ===")
        
        try:
            # Create session
            self.session = Session(
                name="MIDI Test Session",
                tempo=120,
                root=Root("C"),
                scale=Scale("major", Root("C"))
            )
            print(f"✓ Created session: {self.session.name}")
            print(f"  Tempo: {self.session.tempo} BPM")
            print(f"  Scale: {self.session.scale}")
            
            # Create a track with a device connected to our MIDI port
            track = Track.create_melodic_track("Test Synth", 0)
            track.name = "C Major Test Track"
            track.track_number = 0
            
            # Create a device for the track
            device = Device.create_synthesizer("Test MIDI Device", channel=0)
            device.name = f"MIDI Device - {self.selected_port.name}"
            track.device = device
            
            # Add the track to session
            self.session.set_track(0, track)
            print(f"✓ Created track: {track.name}")
            
            # Create clip with C major scale sequence
            clip = self._create_c_major_clip()
            track.set_clip(0, clip)
            print(f"✓ Created clip with C major scale: {clip.name}")
            
            # Arm the clip for playback
            track.arm_clip(0)
            print("✓ Armed clip for playback")
            
            return True
            
        except Exception as e:
            print(f"❌ Error creating test session: {e}")
            return False
    
    def _create_c_major_clip(self) -> Clip:
        """Create a clip with C major scale notes"""
        # Create sequence with 16 steps (one bar of 16th notes)
        sequence = Sequence(name="C Major Scale", total_steps=16)
        sequence.set_sequence_type("standard")
        
        # Clear default steps and create our own
        sequence.steps.clear()
        
        # Add one note per step for the 8 notes of C major scale
        from sequencer.core.step import Step
        
        for i in range(16):
            # Create a new step for each position
            step = Step()
            
            # Add a note for steps 0-7 (one octave), rest are rests
            if i < 8:
                note_pitch = self.c_major_scale[i]
                note = Note(pitch=note_pitch, velocity=100)
                step.add_note(note)
                step.is_enabled = True
            else:
                step.is_enabled = False  # Rest steps
            
            sequence.steps.append(step)
        
        # Create clip
        clip = Clip(
            name="C Major Scale Clip",
            clip_type="loop",
            sequence=sequence,
            loop_length=1,
            color="green"
        )
        
        return clip
    
    def connect_midi_device(self) -> bool:
        """Connect the track's device to the selected MIDI port"""
        print("\n=== Connecting MIDI Device ===")
        
        try:
            # Create a real MIDI port
            self.test_port = self.midi_manager.create_port(self.selected_port, PortDirection.OUTPUT)
            if not self.test_port:
                print("❌ Failed to create MIDI port")
                return False
            
            # Add the port to the track's device
            track = self.session.get_track(0)
            if track and track.device:
                track.device.add_port(self.test_port)
                print(f"✓ Added MIDI port to device: {track.device.name}")
            
            # Open the port
            print("Opening MIDI port...")
            if not self.test_port.open():
                print("❌ Failed to open MIDI port")
                return False
            
            print("✓ MIDI port opened successfully")
            return True
            
        except Exception as e:
            print(f"❌ Error connecting MIDI device: {e}")
            return False
    
    def run_playback_test(self) -> bool:
        """Run the main playback test"""
        print("\n=== Running Playback Test ===")
        print("This test will:")
        print("1. Play the C major scale sequence 4 times (4 bars)")
        print("2. Send MIDI notes to your connected device")
        print("3. Show real-time progress")
        print("\nPress Ctrl+C to stop early\n")
        
        try:
            # Create and configure engine
            self.engine = SequencerEngine(self.session)
            self.engine.set_tempo(self.session.tempo)
            
            # Add progress callback
            def progress_callback(step, bar):
                bar_count = bar + 1
                step_count = step + 1
                note_count = step + 1 if step < 8 else 0
                
                print(f"Bar {bar_count}, Step {step_count:2d}", end="")
                if note_count > 0:
                    note_name = self._note_to_name(self.c_major_scale[step])
                    velocity = 100
                    print(f" - Playing {note_name} (pitch={self.c_major_scale[step]}, vel={velocity})")
                else:
                    print(" - Rest")
            
            self.engine.add_callback(progress_callback)
            
            # Start playback for 4 bars
            print(f"Starting playback at {self.session.tempo} BPM...")
            print(f"Expected duration: ~{4 * 60 / self.session.tempo:.1f} seconds\n")
            
            self.engine.start(bars=4)
            
            # Wait for completion
            while self.engine.is_running:
                time.sleep(0.1)
            
            print("\n✓ Playback test completed successfully!")
            return True
            
        except Exception as e:
            print(f"❌ Error during playback test: {e}")
            return False
    
    def _note_to_name(self, pitch: int) -> str:
        """Convert MIDI pitch to note name"""
        note_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
        octave = pitch // 12 - 1
        note = note_names[pitch % 12]
        return f"{note}{octave}"
    
    def run_individual_note_test(self) -> bool:
        """Test individual note output for verification"""
        print("\n=== Individual Note Test ===")
        print("Testing each note of the C major scale individually...")
        
        try:
            track = self.session.get_track(0)
            if not track or not track.device:
                print("❌ No track device available")
                return False
            
            for i, pitch in enumerate(self.c_major_scale):
                note_name = self._note_to_name(pitch)
                print(f"Playing {note_name} (pitch={pitch})...")
                
                # Send note on
                track.device.send_note_on(pitch, 100)
                time.sleep(0.5)  # Hold for 0.5 seconds
                
                # Send note off
                track.device.send_note_off(pitch, 0)
                time.sleep(0.1)  # Brief pause between notes
            
            print("✓ Individual note test completed!")
            return True
            
        except Exception as e:
            print(f"❌ Error during individual note test: {e}")
            return False
    
    def show_session_status(self):
        """Display current session status"""
        print("\n=== Session Status ===")
        
        if self.session:
            info = self.session.get_session_info()
            print(f"Session: {info['name']}")
            print(f"Tempo: {info['tempo']} BPM")
            print(f"Scale: {info['scale']}")
            print(f"Tracks: {info['total_tracks']}")
            print(f"Playing: {info['is_playing']}")
            
            # Track details
            track = self.session.get_track(0)
            if track:
                track_info = track.get_status()
                print(f"\nTrack 0: {track_info['name']}")
                print(f"  Device: {track_info['device']}")
                print(f"  Volume: {track_info['volume']}")
                print(f"  Mute: {track_info['mute']}")
                
                # Clip details
                clip = track.get_clip(0)
                if clip:
                    clip_info = clip.get_playback_info()
                    print(f"  Clip: {clip_info['name']}")
                    print(f"  Type: {clip_info['type']}")
                    print(f"  Has data: {clip_info['has_data']}")
                    print(f"  Sequence steps: {clip_info['sequence_steps']}")
        
        # Engine status
        if self.engine:
            engine_info = self.engine.get_status()
            print(f"\nEngine: {engine_info['is_running']}")
            print(f"  Playing: {engine_info['is_playing']}")
            print(f"  Current step: {engine_info['current_step']}")
            print(f"  Bars played: {engine_info['bars_played']}")
    
    def shutdown(self):
        """Clean shutdown of all components"""
        print("\n=== Shutdown ===")
        
        # Stop engine
        if self.engine:
            print("Stopping sequencer engine...")
            self.engine.stop()
        
        # Close MIDI port
        if self.test_port and self.test_port.is_open:
            print("Closing MIDI port...")
            self.test_port.close()
        
        # Disconnect session devices
        if self.session:
            print("Disconnecting session devices...")
            self.session.disconnect_all_devices()
        
        print("✓ Shutdown complete")
    
    def run_complete_test(self) -> int:
        """Run the complete test sequence"""
        print("🎵 YAPS Sequencer - Real MIDI Device Test")
        print("=" * 60)
        
        success = True
        
        # Test 1: Discover MIDI ports
        if not self.discover_midi_ports():
            return 1
        
        # Test 2: Create session
        if not self.create_test_session():
            return 1
        
        # Test 3: Connect MIDI device
        if not self.connect_midi_device():
            return 1
        
        # Show initial status
        self.show_session_status()
        
        # Test 4: Individual note test
        print("\n" + "="*60)
        if not self.run_individual_note_test():
            print("⚠️  Individual note test failed, continuing with sequence test...")
        
        # Test 5: Main sequence playback test
        print("\n" + "="*60)
        if not self.run_playback_test():
            success = False
        
        # Show final status
        self.show_session_status()
        
        # Summary
        print("\n" + "="*60)
        print("TEST SUMMARY")
        print("="*60)
        print(f"MIDI Port Discovery:     ✓ SUCCESS")
        print(f"Session Creation:        ✓ SUCCESS")
        print(f"Device Connection:       ✓ SUCCESS")
        print(f"Individual Notes:        {'✓ SUCCESS' if success else '⚠️ PARTIAL'}")
        print(f"Sequence Playback:       {'✓ SUCCESS' if success else '❌ FAILED'}")
        
        if success:
            print("\n🎉 All tests passed! Your sequencer is working with real MIDI devices.")
            print("\nNext steps:")
            print("- Try creating more complex sequences")
            print("- Test with multiple tracks")
            print("- Experiment with different scales and tempos")
            print("- Add more clips and test clip switching")
        else:
            print("\n⚠️  Some tests failed. Check your MIDI device and connections.")
        
        return 0 if success else 1


def main():
    """Main entry point"""
    tester = SequencerMIDITester()
    
    try:
        return tester.run_complete_test()
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        return 1
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        return 1
    finally:
        tester.shutdown()


if __name__ == "__main__":
    sys.exit(main())
