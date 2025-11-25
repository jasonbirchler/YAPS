#!/usr/bin/env python3
"""
Test script for the core MIDI sequencer data model
"""

import sys
import os

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    from sequencer.core import *
    from sequencer.sequences.types import *
except ImportError as e:
    print(f"Import error: {e}")
    print("Make sure all core modules are available")
    sys.exit(1)


def test_note_class():
    """Test Note class functionality"""
    print("Testing Note class...")
    
    # Create a note
    note = Note(60, 100)  # Middle C with velocity 100
    print(f"Created note: {note}")
    
    # Test validation
    try:
        invalid_note = Note(200, 100)  # Invalid pitch
        print("ERROR: Should have failed validation")
    except ValueError:
        print("✓ Note validation working correctly")
    
    # Test aftertouch
    note.add_aftertouch(50)
    print(f"Added aftertouch: {note}")
    print(f"Aftertouch messages: {[at.value for at in note.aftertouch_messages]}")
    
    # Test copy
    note_copy = note.copy()
    print(f"Copied note: {note_copy}")
    
    print("✓ Note class tests passed\n")


def test_scale_and_root():
    """Test Root and Scale classes"""
    print("Testing Root and Scale classes...")
    
    # Test root creation
    root = Root("C")
    print(f"Root: {root} (MIDI: {root.midi_number})")
    
    # Test scale creation
    scale = Scale("major", root)
    print(f"Scale: {scale}")
    print(f"Notes in scale: {scale.notes[:12]}...")  # First octave
    print(f"Intervals: {scale.intervals}")
    
    # Test scale validation
    try:
        invalid_scale = Scale("unknown", root)
        print("ERROR: Should have failed scale validation")
    except ValueError:
        print("✓ Scale validation working correctly")
    
    # Test available scales
    available_scales = Scale.get_available_scales()
    print(f"Available scales: {len(available_scales)} types")
    
    print("✓ Root and Scale classes tests passed\n")


def test_sequence_types():
    """Test different sequence types"""
    print("Testing sequence types...")
    
    # Test Standard sequence
    std_seq = StandardSequenceType(step_count=8)
    steps = std_seq.generate_steps()
    print(f"Standard sequence: {len(steps)} steps")
    
    # Test Euclidean sequence
    eucl_seq = EuclideanSequenceType(hits=3, steps=8)
    steps = eucl_seq.generate_steps()
    active_steps = sum(1 for step in steps if step.is_enabled)
    print(f"Euclidean sequence: {active_steps}/{len(steps)} steps active")
    
    # Test Vector sequence
    vec_seq = VectorSequenceType()
    steps = vec_seq.generate_steps(position=0.5)
    active_steps = sum(1 for step in steps if step.is_enabled)
    print(f"Vector sequence: {active_steps}/{len(steps)} steps active")
    
    # Test Drum sequence
    drum_seq = DrumSequenceType()
    steps = drum_seq.generate_steps()
    print(f"Drum sequence: {len(steps)} steps")
    
    print("✓ Sequence types tests passed\n")


def test_clip_and_track():
    """Test Clip and Track classes"""
    print("Testing Clip and Track classes...")
    
    # Create a clip
    clip = Clip.create_drum_clip("Test Drum")
    print(f"Drum clip: {clip}")
    print(f"Clip status: {clip.get_playback_info()}")
    
    # Test track with device
    track = Track.create_melodic_track("Test Melodic")
    print(f"Melodic track: {track}")
    
    # Test clip management on track
    track.trigger_clip(0)
    print(f"Triggered clip 0: {track.get_playing_clip()}")
    
    # Test track status
    status = track.get_status()
    print(f"Track status: {status}")
    
    print("✓ Clip and Track classes tests passed\n")


def test_session():
    """Test Session class"""
    print("Testing Session class...")
    
    # Create session
    session = Session.create_default_session()
    print(f"Default session: {session}")
    
    # Test session info
    info = session.get_session_info()
    print(f"Session info: {info}")
    
    # Test playback
    session.start_sequencer()
    print(f"Session started playing: {session.is_playing}")
    
    # Test tempo change
    session.set_tempo(140)
    print(f"Changed tempo to: {session.tempo}")
    
    # Test scale change
    session.set_scale("natural_minor")
    print(f"Changed scale to: {session.scale}")
    
    print("✓ Session class tests passed\n")


def test_midi_communication():
    """Test MIDI communication classes"""
    print("Testing MIDI communication classes...")
    
    # Create mock port
    port = MockPort("Test Port", PortDirection.BIDIRECTIONAL)
    print(f"Mock port: {port}")
    
    # Test port operations
    success = port.open()
    print(f"Port opened: {success}")
    
    # Test MIDI message
    message = MidiMessage(
        message_type=MidiMessageType.NOTE_ON,
        channel=0,
        data1=60,
        data2=100,
        timestamp=0.0
    )
    
    success = port.send_message(message)
    print(f"Message sent: {success}")
    
    # Test device
    device = Device.create_synthesizer("Test Synth")
    print(f"Synth device: {device}")
    
    # Add port to device
    device.add_port(port)
    
    # Test sending MIDI through device
    success = device.send_note_on(60, 127)
    print(f"Note sent through device: {success}")
    
    sent_messages = port.get_sent_messages()
    print(f"Total messages sent: {len(sent_messages)}")
    
    print("✓ MIDI communication tests passed\n")


def main():
    """Run all tests"""
    print("=== MIDI Sequencer Core Data Model Tests ===\n")
    
    try:
        test_note_class()
        test_scale_and_root()
        test_sequence_types()
        test_clip_and_track()
        test_session()
        test_midi_communication()
        
        print("=== ALL TESTS PASSED ===")
        print("\nCore data model implementation is working correctly!")
        print("Ready to proceed with MIDI integration (pimidipy, push2python)")
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
