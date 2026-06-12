# Door Lock Sound Classifier (Edge AI on Raspberry Pi)

A real-time audio classification system that listens for door lock and unlock sounds, distinguishing them from background noise using signal-processing features — running live on a Raspberry Pi with LED feedback.

## How It Works

1. **Recording** – `event_based_recording.py` listens for sound events and records short audio clips when triggered
2. **Feature extraction** – `extract_features.py` processes recorded audio files and computes signal features: RMS energy, peak amplitude, duration, and zero-crossing rate, saving them to `features.csv`
3. **Classification** – `edge_classifier.py` applies a lightweight rule-based classifier to label each event as `lock`, `unlock`, or `noise` based on its RMS energy
4. **Live operation** – `live_lock_classifier.py` runs the full pipeline in real time on a Raspberry Pi, recording audio, extracting features on the fly, classifying the event, and triggering an LED (via GPIO) to indicate the result

## Features

- End-to-end pipeline: recording → feature extraction → classification → hardware feedback
- Signal-processing based classification (no heavy ML model required — fast and lightweight enough for edge devices)
- Real-time operation on Raspberry Pi using GPIO for LED output
- Configurable thresholds for triggering, silence detection, and classification

## Tech Stack

- Python
- `numpy`, `scipy`, `librosa`, `soundfile`, `sounddevice` for audio processing
- `RPi.GPIO` for hardware control on Raspberry Pi

## Project Structure

```
door_events/              # Recorded audio event clips
event_based_recording.py  # Records audio when triggered
extract_features.py       # Extracts signal features into features.csv
edge_classifier.py         # Rule-based classifier using extracted features
live_lock_classifier.py    # Real-time pipeline on Raspberry Pi with LED output
sound_level_led.py          # LED feedback based on sound level
```

## Getting Started

1. Clone the repository onto a Raspberry Pi (or any machine with a microphone for testing)
2. Install dependencies:
   ```
   pip install numpy scipy librosa soundfile sounddevice RPi.GPIO requests
   ```
3. Run `event_based_recording.py` to collect sample audio events (lock/unlock/noise)
4. Run `extract_features.py` to build the features dataset
5. Run `edge_classifier.py` to test classification on recorded samples, or `live_lock_classifier.py` for real-time classification with LED feedback
