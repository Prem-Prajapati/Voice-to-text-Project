#!/usr/bin/env python3
"""
Lightweight Offline Speech-to-Text for Medical Prescriptions
Uses Vosk for minimal footprint edge deployment
"""

import os
import sys
import json
import wave
import time
import psutil
from vosk import Model, KaldiRecognizer

# Medical vocabulary for prescription terms
MEDICAL_VOCAB = {
    # Medications
    "paracetamol": "Paracetamol",
    "amoxicillin": "Amoxicillin",
    "ibuprofen": "Ibuprofen",
    "metformin": "Metformin",
    "aspirin": "Aspirin",
    "azithromycin": "Azithromycin",
    "omeprazole": "Omeprazole",
    "cetirizine": "Cetirizine",
    "diclofenac": "Diclofenac",
    "atorvastatin": "Atorvastatin",
    
    # Units
    "milligram": "mg",
    "milligrams": "mg",
    "gram": "g",
    "grams": "g",
    "milliliter": "ml",
    "milliliters": "ml",
    "tablet": "tablet",
    "tablets": "tablets",
    "capsule": "capsule",
    "capsules": "capsules",
    
    # Frequency
    "once daily": "once daily",
    "twice daily": "twice daily",
    "three times daily": "three times daily",
    "four times daily": "four times daily",
    "every day": "daily",
    "per day": "per day",
    
    # Instructions
    "after food": "after food",
    "before food": "before food",
    "with food": "with food",
    "on empty stomach": "on empty stomach",
    "at bedtime": "at bedtime",
    "in the morning": "in the morning",
}

# Number word to digit conversion
NUMBER_WORDS = {
    "one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
    "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10",
    "twenty": "20", "thirty": "30", "forty": "40", "fifty": "50",
    "hundred": "hundred", "thousand": "thousand"
}


def measure_memory():
    """Measure current RAM usage in MB"""
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / 1024 / 1024


def post_process_medical_text(text):
    """
    Apply medical vocabulary corrections and number normalization
    """
    # Convert to lowercase for matching
    processed = text.lower()
    
    # Replace number words with digits
    words = processed.split()
    result_words = []
    i = 0
    
    while i < len(words):
        word = words[i]
        
        # Handle compound numbers like "five hundred"
        if i < len(words) - 1:
            two_word = f"{words[i]} {words[i+1]}"
            if two_word in MEDICAL_VOCAB:
                result_words.append(MEDICAL_VOCAB[two_word])
                i += 2
                continue
        
        # Handle three-word phrases like "three times daily"
        if i < len(words) - 2:
            three_word = f"{words[i]} {words[i+1]} {words[i+2]}"
            if three_word in MEDICAL_VOCAB:
                result_words.append(MEDICAL_VOCAB[three_word])
                i += 3
                continue
        
        # Convert number words
        if word in NUMBER_WORDS:
            result_words.append(NUMBER_WORDS[word])
        elif word in MEDICAL_VOCAB:
            result_words.append(MEDICAL_VOCAB[word])
        else:
            result_words.append(word)
        
        i += 1
    
    # Join and handle special cases
    result = " ".join(result_words)
    
    # Convert "five hundred" -> "500"
    result = result.replace("5 hundred", "500")
    result = result.replace("1 hundred", "100")
    result = result.replace("2 hundred", "200")
    
    return result


def download_vosk_model():
    """Download Vosk small English model if not present"""
    model_path = "model"
    
    if not os.path.exists(model_path):
        print("Downloading Vosk model (40MB)...")
        os.system("wget -q https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip")
        os.system("unzip -q vosk-model-small-en-us-0.15.zip")
        os.system("mv vosk-model-small-en-us-0.15 model")
        os.system("rm vosk-model-small-en-us-0.15.zip")
        print("Model downloaded successfully!")
    
    return model_path


def transcribe_audio(audio_file, model_path="model", show_metrics=True):
    """
    Transcribe audio file using Vosk STT
    
    Args:
        audio_file: Path to WAV file
        model_path: Path to Vosk model directory
        show_metrics: Whether to display performance metrics
    
    Returns:
        Transcribed and processed text
    """
    # Measure cold start time
    start_time = time.time()
    mem_before = measure_memory()
    
    # Load model
    if not os.path.exists(model_path):
        print(f"Error: Model not found at {model_path}")
        print("Run with --download flag to download the model")
        sys.exit(1)
    
    model = Model(model_path)
    cold_start_time = time.time() - start_time
    mem_after_load = measure_memory()
    
    # Open audio file
    wf = wave.open(audio_file, "rb")
    
    if wf.getnchannels() != 1 or wf.getsampwidth() != 2 or wf.getframerate() not in [8000, 16000, 32000, 44100, 48000]:
        print("Audio file must be WAV format mono PCM.")
        sys.exit(1)
    
    # Initialize recognizer
    rec = KaldiRecognizer(model, wf.getframerate())
    rec.SetWords(True)
    
    # Process audio
    transcription_start = time.time()
    results = []
    
    while True:
        data = wf.readframes(4000)
        if len(data) == 0:
            break
        if rec.AcceptWaveform(data):
            result = json.loads(rec.Result())
            if 'text' in result and result['text']:
                results.append(result['text'])
    
    # Get final result
    final_result = json.loads(rec.FinalResult())
    if 'text' in final_result and final_result['text']:
        results.append(final_result['text'])
    
    transcription_time = time.time() - transcription_start
    raw_text = " ".join(results)
    
    # Post-process for medical terminology
    processed_text = post_process_medical_text(raw_text)
    
    # Display metrics
    if show_metrics:
        print("\n" + "="*60)
        print("FOOTPRINT METRICS")
        print("="*60)
        print(f"Model Size:        ~40 MB (Vosk Small EN-US)")
        print(f"RAM Usage:         {mem_after_load:.1f} MB")
        print(f"Cold Start Time:   {cold_start_time:.2f} seconds")
        print(f"Transcription:     {transcription_time:.2f} seconds")
        print("="*60)
        print(f"\nRaw Output:     {raw_text}")
        print(f"Processed:      {processed_text}")
        print("="*60)
    
    return processed_text


def record_from_microphone(duration=10, model_path="model"):
    """
    Record from microphone and transcribe (requires PyAudio)
    """
    try:
        import pyaudio
    except ImportError:
        print("PyAudio not installed. Install with: pip install pyaudio")
        print("Using pre-recorded audio file instead.")
        return None
    
    CHUNK = 8000
    FORMAT = pyaudio.paInt16
    CHANNELS = 1
    RATE = 16000
    
    p = pyaudio.PyAudio()
    
    print(f"\n🎤 Recording for {duration} seconds...")
    print("Speak your prescription now!")
    
    stream = p.open(format=FORMAT,
                    channels=CHANNELS,
                    rate=RATE,
                    input=True,
                    frames_per_buffer=CHUNK)
    
    model = Model(model_path)
    rec = KaldiRecognizer(model, RATE)
    
    start = time.time()
    results = []
    
    while time.time() - start < duration:
        data = stream.read(4000, exception_on_overflow=False)
        if rec.AcceptWaveform(data):
            result = json.loads(rec.Result())
            if 'text' in result and result['text']:
                results.append(result['text'])
                print(f"Heard: {result['text']}")
    
    final_result = json.loads(rec.FinalResult())
    if 'text' in final_result and final_result['text']:
        results.append(final_result['text'])
    
    stream.stop_stream()
    stream.close()
    p.terminate()
    
    raw_text = " ".join(results)
    processed_text = post_process_medical_text(raw_text)
    
    print(f"\n✅ Final Transcription: {processed_text}")
    
    return processed_text


def create_sample_audio():
    """Create a sample audio file for testing"""
    print("\nCreating sample audio file...")
    print("Note: This is a placeholder. Use actual audio recording for real testing.")
    
    # This would need actual TTS or pre-recorded audio
    # For demo purposes, point to a sample file
    print("Please provide a WAV file with medical prescription speech.")
    print("Example: 'Paracetamol five hundred milligrams twice daily after food'")


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Offline Medical Prescription STT')
    parser.add_argument('--audio', type=str, help='Path to WAV audio file')
    parser.add_argument('--download', action='store_true', help='Download Vosk model')
    parser.add_argument('--mic', action='store_true', help='Record from microphone')
    parser.add_argument('--duration', type=int, default=10, help='Recording duration (seconds)')
    
    args = parser.parse_args()
    
    print("\n" + "="*60)
    print("MEDICAL PRESCRIPTION SPEECH-TO-TEXT")
    print("Lightweight Offline Edge AI System")
    print("="*60)
    
    # Download model if requested
    if args.download:
        download_vosk_model()
        return
    
    model_path = "model"
    
    # Check if model exists
    if not os.path.exists(model_path):
        print("\n⚠️  Model not found!")
        print("Please run first: python stt_prescription.py --download")
        sys.exit(1)
    
    # Microphone mode
    if args.mic:
        record_from_microphone(args.duration, model_path)
        return
    
    # File mode
    if args.audio:
        if not os.path.exists(args.audio):
            print(f"Error: Audio file not found: {args.audio}")
            sys.exit(1)
        
        result = transcribe_audio(args.audio, model_path)
        print(f"\n✅ FINAL OUTPUT:\n{result}\n")
    else:
        print("\nUsage:")
        print("  1. Download model:    python stt_prescription.py --download")
        print("  2. Transcribe file:   python stt_prescription.py --audio sample.wav")
        print("  3. Use microphone:    python stt_prescription.py --mic")
        print("\nFor help:             python stt_prescription.py --help")


if __name__ == "__main__":
    main()
