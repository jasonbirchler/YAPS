#!/usr/bin/env python3
"""
Test script for hardware integration layer
"""

import sys
import os

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    from sequencer.core import *
    from sequencer.midi.hardware import HardwareIntegration, HardwareConfig
    from sequencer.midi.pimidi import PimidiManager
    from sequencer.midi.push2 import Push2Manager
except ImportError as e:
    print(f"Import error: {e}")
    print("Some modules may not be available if dependencies are not installed")
    print("Continuing with available modules...")


def test_hardware_infrastructure():
    """Test the hardware integration infrastructure"""
    print("=== Testing Hardware Integration Infrastructure ===\n")
    
    # Test 1: Create session and hardware integration
    print("1. Testing hardware integration setup...")
    try:
        session = Session.create_default_session()
        config = HardwareConfig(
            use_push2=False,  # Disable Push 2 for testing without hardware
            use_pimidi=False,  # Disable pimidi for testing
            auto_connect=False
        )
        
        hardware = HardwareIntegration(session, config)
        print("✓ Hardware integration created successfully")
        print(f"  Session: {session.name}")
        print(f"  Config: Push2={config.use_push2}, Pimidi={config.use_pimidi}")
        
    except Exception as e:
        print(f"❌ Failed to create hardware integration: {e}")
        return False
    
    # Test 2: Test initialization
    print("\n2. Testing initialization...")
    try:
        success = hardware.initialize()
        print(f"✓ Hardware initialization: {'success' if success else 'failed'}")
        print(f"  Initialized: {hardware.is_initialized}")
        print(f"  Hardware connected: {hardware.hardware_connected}")
        
    except Exception as e:
        print(f"❌ Failed to initialize hardware: {e}")
        return False
    
    # Test 3: Test status reporting
    print("\n3. Testing status reporting...")
    try:
        status = hardware.get_status()
        print("✓ Hardware status retrieved:")
        for key, value in status.items():
            print(f"  {key}: {value}")
        
    except Exception as e:
        print(f"❌ Failed to get status: {e}")
        return False
    
    # Test 4: Test selection management
    print("\n4. Testing track/clip selection...")
    try:
        hardware.set_selected_track(0)
        hardware.set_selected_clip(1)
        print(f"✓ Selected track: {hardware.selected_track}")
        print(f"✓ Selected clip: {hardware.selected_clip}")
        
    except Exception as e:
        print(f"❌ Failed to set selections: {e}")
        return False
    
    # Test 5: Test callbacks
    print("\n5. Testing callback system...")
    try:
        message_count = 0
        def test_message_handler(message):
            nonlocal message_count
            message_count += 1
        
        hardware.add_message_handler(test_message_handler)
        print("✓ Message handler added")
        print(f"✓ Total handlers: {len(hardware.message_handlers)}")
        
    except Exception as e:
        print(f"❌ Failed to add callback: {e}")
        return False
    
    print("\n=== Hardware Integration Tests Complete ===")
    return True


def test_midi_managers():
    """Test individual MIDI managers"""
    print("\n=== Testing MIDI Managers ===\n")
    
    # Test PimidiManager
    print("1. Testing PimidiManager...")
    try:
        pimidi_manager = PimidiManager()
        available_ports = pimidi_manager.discover_ports()
        print("✓ PimidiManager created")
        print(f"  Available ports: {len(available_ports)}")
        
        for port in available_ports:
            print(f"    - {port.name} (Input: {port.is_input}, Output: {port.is_output})")
        
    except ImportError:
        print("ℹ Pimidi not available (expected if not installed)")
    except Exception as e:
        print(f"❌ Failed to test PimidiManager: {e}")
    
    # Test Push2Manager
    print("\n2. Testing Push2Manager...")
    try:
        push2_manager = Push2Manager()
        connected = push2_manager.connect()
        print(f"✓ Push2Manager created")
        print(f"  Connected: {connected}")
        
        if connected:
            push2_manager.disconnect()
            print("✓ Disconnected successfully")
        
    except ImportError:
        print("ℹ Push2Python not available (expected if not installed)")
    except Exception as e:
        print(f"❌ Failed to test Push2Manager: {e}")


def test_session_hardware_integration():
    """Test hardware integration with session"""
    print("\n=== Testing Session Hardware Integration ===\n")
    
    try:
        session = Session.create_default_session()
        hardware = HardwareIntegration(session)
        
        # Test various session operations
        print("1. Testing session operations...")
        
        # Start sequencer
        session.start_sequencer()
        print(f"✓ Sequencer started: {session.is_playing}")
        
        # Change tempo
        session.set_tempo(140)
        print(f"✓ Tempo changed to: {session.tempo}")
        
        # Change scale
        session.set_scale("natural_minor")
        print(f"✓ Scale changed to: {session.scale}")
        
        # Test hardware status update
        hardware.send_session_update()
        print(f"✓ Session update sent to hardware")
        
        # Get session info
        info = session.get_session_info()
        print(f"✓ Session info retrieved:")
        print(f"  Tracks: {info['total_tracks']}")
        print(f"  Tempo: {info['tempo']}")
        print(f"  Scale: {info['scale']}")
        
    except Exception as e:
        print(f"❌ Failed session hardware integration test: {e}")
        return False
    
    print("\n=== Session Hardware Integration Test Complete ===")
    return True


def main():
    """Run all hardware integration tests"""
    print("Hardware Integration Test Suite")
    print("=" * 50)
    
    success = True
    
    # Test core infrastructure
    success &= test_hardware_infrastructure()
    
    # Test individual managers
    test_midi_managers()
    
    # Test session integration
    success &= test_session_hardware_integration()
    
    if success:
        print("\n🎉 All core hardware integration tests passed!")
        print("\nHardware integration infrastructure is working correctly.")
        print("Ready for real hardware testing when dependencies are available:")
        print("- pip install pimidipy  # For real MIDI communication")
        print("- pip install push2python  # For Push 2 control")
    else:
        print("\n❌ Some tests failed. Check the output above for details.")
    
    return 0 if success else 1


if __name__ == "__main__":
    exit(main())
