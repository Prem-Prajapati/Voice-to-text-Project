#!/usr/bin/env python3
"""
Generate sample test audio files for medical prescription STT testing
Uses text-to-speech to create realistic test cases
"""

import subprocess
import sys

# Test cases for medical prescriptions
TEST_CASES = [
    "Paracetamol five hundred milligrams twice daily after food",
    "Amoxicillin two hundred fifty milligrams three times daily before food",
    "Ibuprofen four hundred milligrams once daily with food",
    "Metformin one thousand milligrams twice daily after meals",
]

def create_test_audio_espeak(text, filename):
    """Create audio using espeak (lightweight TTS)"""
    try:
        cmd = [
            "espeak",
            "-w", filename,
            "-s", "150",  # Speed
            "-v", "en-us",  # Voice
            text
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        print(f"✅ Created: {filename}")
        return True
    except FileNotFoundError:
        print("❌ espeak not installed. Install with: sudo apt-get install espeak")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def create_test_audio_pyttsx3(text, filename):
    """Create audio using pyttsx3 (offline Python TTS)"""
    try:
        import pyttsx3
        engine = pyttsx3.init()
        engine.save_to_file(text, filename)
        engine.runAndWait()
        print(f"✅ Created: {filename}")
        return True
    except ImportError:
        print("❌ pyttsx3 not installed. Install with: pip install pyttsx3")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    print("\n" + "="*60)
    print("SAMPLE AUDIO GENERATOR FOR MEDICAL STT")
    print("="*60 + "\n")
    
    print("Creating sample audio files for testing...\n")
    
    for i, text in enumerate(TEST_CASES, 1):
        filename = f"test_sample_{i}.wav"
        print(f"\nTest Case {i}: {text}")
        
        # Try espeak first (better quality)
        if not create_test_audio_espeak(text, filename):
            # Fallback to pyttsx3
            create_test_audio_pyttsx3(text, filename)
    
    print("\n" + "="*60)
    print("To test with generated audio:")
    print("python stt_prescription.py --audio test_sample_1.wav")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
