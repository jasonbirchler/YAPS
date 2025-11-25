#!/usr/bin/env python3
"""
Test script to verify the pimidi port import fix
"""

import sys
import os

# Add src to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_imports():
    """Test that all imports work correctly"""
    try:
        # Test core port imports
        print("Testing core port imports...")
        from sequencer.core.port import Port, PortDirection, MidiMessage, MidiMessageType
        print("✅ Core port imports successful")
        
        # Test that we can create basic objects
        print("\nTesting basic object creation...")
        direction = PortDirection.OUTPUT
        message_type = MidiMessageType.NOTE_ON
        
        print(f"✅ PortDirection.OUTPUT: {direction}")
        print(f"✅ MidiMessageType.NOTE_ON: {message_type}")
        
        # Test PimidiPort class import (without instantiating due to missing pimidipy)
        print("\nTesting PimidiPort class import...")
        from sequencer.midi.pimidi.port import PimidiPort, PimidiManager, PimidiPortInfo
        print("✅ PimidiPort class import successful")
        
        print("\n🎉 All imports working correctly!")
        return True
        
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    success = test_imports()
    sys.exit(0 if success else 1)
