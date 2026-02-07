# Installation Guide

## System Requirements
- Python 3.7+
- 200 MB free RAM
- 100 MB storage space
- Operating System: Linux, Windows, macOS, or Mobile

## Step-by-Step Installation

### 1. Install Dependencies

```bash
pip install vosk psutil
```

**Optional (for microphone input):**
```bash
pip install pyaudio
```

### 2. Download the Vosk Model

```bash
python stt_prescription.py --download
```

This downloads the Vosk Small EN-US model (~40 MB) and extracts it to the `model/` directory.

**Manual Download (Alternative):**
```bash
wget https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip
unzip vosk-model-small-en-us-0.15.zip
mv vosk-model-small-en-us-0.15 model
```

### 3. Verify Installation

```bash
python demo.py
```

You should see output showing successful test cases.

## Usage

### From Audio File
```bash
python stt_prescription.py --audio your_audio.wav
```

### From Microphone
```bash
python stt_prescription.py --mic --duration 10
```

### View Help
```bash
python stt_prescription.py --help
```

## Troubleshooting

### "Model not found" Error
Run: `python stt_prescription.py --download`

### PyAudio Installation Issues (Windows)
Download wheel from: https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio

### PyAudio Installation Issues (Linux)
```bash
sudo apt-get install portaudio19-dev python3-pyaudio
pip install pyaudio
```

### RAM Usage Too High
- Use smaller model variant
- Close other applications
- Consider model quantization

## Platform-Specific Notes

### Raspberry Pi
```bash
sudo apt-get update
sudo apt-get install python3-pip portaudio19-dev
pip3 install vosk psutil
```

### Android (via Termux)
```bash
pkg install python
pip install vosk
```

### Embedded Systems
Use the Vosk C++ library for better performance and smaller footprint.
