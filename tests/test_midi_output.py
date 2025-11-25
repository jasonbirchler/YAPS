#!/usr/bin/env python3
"""
MIDI Output Test Script

This script tests MIDI output functionality by:
1. Discovering available MIDI output ports
2. Allowing user to select a port
3. Sending a sequence of test notes
4. Verifying the connection works

Run this script to test that MIDI messages are being sent to your USB MIDI device.
"""

import time
import sys
from typing import List, Optional

# Add src to path for imports
sys.path.insert(0, 'src')

from sequencer.midi.pimidi.port import PimidiPort, PimidiPortInfo, PimidiManager
from sequencer.core.port import PortDirection, MidiMessage, MidiMessageType


def print_midi_ports(ports: List[PimidiPortInfo]) -> None:
    """Print available MIDI ports with numbering"""
    print("\nAvailable MIDI Output Ports:")
    print("-" * 50)
    
    output_ports = [p for p in ports if p.is_output]
    
    if not output_ports:
        print("No MIDI output ports found!")
        return
        
    for i, port in enumerate(output_ports):
        manufacturer = f" ({port.manufacturer})" if port.manufacturer else ""
        model = f" - {port.model}" if port.model else ""
        print(f"{i+1}. {port.name}{manufacturer}{model}")
        print(f"   Device ID: {port.device_id}")
        print(f"   Input: {'Yes' if port.is_input else 'No'}")
        print(f"   Output: {'Yes' if port.is_output else 'No'}")
        print()


def select_port(ports: List[PimidiPortInfo]) -> Optional[PimidiPortInfo]:
    """Allow user to select a MIDI port"""
    output_ports = [p for p in ports if p.is_output]
    
    if not output_ports:
        return None
        
    print_midi_ports(ports)
    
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


def send_test_sequence(port: PimidiPort) -> bool:
    """Send a test sequence of notes"""
    print("\nSending test note sequence...")
    print("This will play a simple ascending chromatic scale")
    
    # Simple test sequence - chromatic scale
    test_notes = [
        (60, 100),  # C4
        (61, 100),  # C#4
        (62, 100),  # D4
        (63, 100),  # D#4
        (64, 100),  # E4
        (65, 100),  # F4
        (66, 100),  # F#4
        (67, 100),  # G4
        (68, 100),  # G#4
        (69, 100),  # A4
        (70, 100),  # A#4
        (71, 100),  # B4
        (72, 0),    # C5 with velocity 0 (note off for C4)
        (60, 0),    # C4 off
    ]
    
    try:
        for note, velocity in test_notes:
            if velocity > 0:
                # Note ON
                message = MidiMessage(
                    message_type=MidiMessageType.NOTE_ON,
                    channel=0,  # MIDI channel 1
                    data1=note,  # Note number
                    data2=velocity,  # Velocity
                    timestamp=time.time()
                )
            else:
                # Note OFF (velocity 0)
                message = MidiMessage(
                    message_type=MidiMessageType.NOTE_OFF,
                    channel=0,
                    data1=note,
                    data2=0,
                    timestamp=time.time()
                )
            
            success = port.send_message(message)
            if not success:
                print(f"Failed to send message for note {note}")
                return False
                
            # Small delay between notes for a nice effect
            time.sleep(0.15)
            
        print("✓ Test sequence completed successfully!")
        return True
        
    except Exception as e:
        print(f"Error sending test sequence: {e}")
        return False


def send_chord_test(port: PimidiPort) -> bool:
    """Send a chord test to verify polyphony"""
    print("\nSending chord test...")
    print("Playing a C major chord (C-E-G)")
    
    try:
        chord_notes = [60, 64, 67]  # C4, E4, G4
        velocity = 80
        
        # Send all note-on messages
        for note in chord_notes:
            message = MidiMessage(
                message_type=MidiMessageType.NOTE_ON,
                channel=0,
                data1=note,
                data2=velocity,
                timestamp=time.time()
            )
            success = port.send_message(message)
            if not success:
                print(f"Failed to send note-on for note {note}")
                return False
        
        print("Playing chord for 2 seconds...")
        time.sleep(2)
        
        # Send all note-off messages
        for note in chord_notes:
            message = MidiMessage(
                message_type=MidiMessageType.NOTE_OFF,
                channel=0,
                data1=note,
                data2=0,
                timestamp=time.time()
            )
            success = port.send_message(message)
            if not success:
                print(f"Failed to send note-off for note {note}")
                return False
        
        print("✓ Chord test completed successfully!")
        return True
        
    except Exception as e:
        print(f"Error sending chord test: {e}")
        return False


def main():
    """Main test function"""
    print("MIDI Output Test Script")
    print("=" * 50)
    print("This script will test MIDI output to your connected USB MIDI device")
    print()
    
    try:
        # Create MIDI manager and discover ports
        manager = PimidiManager()
        print("Discovering MIDI ports...")
        available_ports = manager.discover_ports()
        
        if not available_ports:
            print("❌ No MIDI ports found!")
            print("\nTroubleshooting:")
            print("1. Make sure your USB MIDI device is connected")
            print("2. Check that the device is recognized by your operating system")
            print("3. Verify drivers are installed if required")
            return 1
        
        # Let user select a port
        selected_port_info = select_port(available_ports)
        if not selected_port_info:
            print("No port selected. Exiting.")
            return 0
        
        print(f"\nSelected port: {selected_port_info.name}")
        
        # Create and open the port
        port = manager.create_port(selected_port_info, PortDirection.OUTPUT)
        if not port:
            print("❌ Failed to create port")
            return 1
        
        print("Opening port...")
        if not port.open():
            print("❌ Failed to open port")
            return 1
        
        print("✓ Port opened successfully!")
        
        # Run tests
        print("\n" + "="*50)
        print("Running MIDI output tests...")
        print("="*50)
        
        test1_success = send_test_sequence(port)
        test2_success = send_chord_test(port)
        
        # Close port
        print("\nClosing port...")
        port.close()
        print("✓ Port closed")
        
        # Summary
        print("\n" + "="*50)
        print("TEST SUMMARY")
        print("="*50)
        print(f"Chromatic scale test: {'✓ PASSED' if test1_success else '❌ FAILED'}")
        print(f"Chord test:           {'✓ PASSED' if test2_success else '❌ FAILED'}")
        
        if test1_success and test2_success:
            print("\n🎉 All tests passed! Your MIDI device is working correctly.")
            return 0
        else:
            print("\n⚠️  Some tests failed. Check your MIDI device connection.")
            return 1
            
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        return 1
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
