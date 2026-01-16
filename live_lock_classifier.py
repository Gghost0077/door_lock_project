import os
import time
import numpy as np
import sounddevice as sd
from scipy.io.wavfile import write
from scipy.io import wavfile as wav
import librosa
import RPi.GPIO as GPIO
from collections import deque
import requests

SAMPLE_RATE = 44100
RECORD_SECONDS = 7
TRIGGER_THRESHOLD = 0.03
COOLDOWN = 5
SILENCE_THRESHOLD = 0.013
SILENCE_TIME = 1.0
LED_PIN = 17
TEMP_FILE = "temp_live.wav"
REARM_DELAY = 2.0
last_record_end = 0

RMS_SPLIT = 0.065

GPIO.setmode(GPIO.BCM)
GPIO.setup(LED_PIN, GPIO.OUT)
GPIO.output(LED_PIN, GPIO.LOW)

print("Live Door Lock Classifier Started")
print("Listening for sound.... (CTRL+C to stop the program)")

last_trigger_time = 0
is_recording = False
armed = True
silence_start = None


def send_m2m_event(event_type):
    url = "https://webhook.site/e6c9c3cd-eb47-4fc1-ba43-62bee3a4efb6"
    payload = {
        "device": "raspberry_pi_door_sensor",
        "event": event_type
    }
    
    try:
        requests.post(url, json=payload, timeout=2)
        print("M2M event sent to device")
    except Exception as e:
        print("M2M send failed", e)
    

def extract_features(wav_path):
    sample_rate, audio = wav.read(wav_path)
    audio = audio.astype(np.float32)
    
    rms = np.sqrt(np.mean(audio ** 2))
    peak = np.max(np.abs(audio))
    zcr = np.mean(np.abs(np.diff(np.sign(audio)))) / 2
    duration = compute_event_duration(audio, sample_rate, SILENCE_THRESHOLD)
    
    return rms, zcr, peak, duration
    
def compute_event_duration(audio, sample_rate, threshold, frame_size=1024, hop_size=512):
    rms_values = []
    
    for i in range(0, len(audio) - frame_size, hop_size):
        frame = audio[i:i + frame_size]
        rms = np.sqrt(np.mean(frame ** 2))
        rms_values.append(rms)
    
    rms_values = np.array(rms_values) * 2.5
    
    active_frames = rms_values > threshold
    event_duration = np.sum(active_frames) * (hop_size / sample_rate)
    
    return event_duration

def classify_sound(rms, peak, duration):
    if rms > 0.025 and peak > 0.4 and duration > 2.5:
        return "LOCKED"
    else:
        return "UNLOCKED"
    
def record_and_classify():
    global is_recording, last_record_end
    
    print("Recording...")
    GPIO.output(LED_PIN, GPIO.HIGH)
    
    recording = sd.rec(
        int(RECORD_SECONDS * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1
    )
    sd.wait()
    write(TEMP_FILE, SAMPLE_RATE, recording)
    
    rms, zcr, peak, duration = extract_features(TEMP_FILE)
    label = classify_sound(rms, peak, duration)
    print(
        f"RMS={rms:.4f}, "
        f"PEAK={peak:.4f}, "
        f"DURATION={duration:.2f}s, "
    )

    
    GPIO.output(LED_PIN, GPIO.LOW)
    
    print(f"Result: {label.upper()}")
    print(f"RMS={rms:.4f},, ZCR={zcr:.4f}, Peak={peak:.3f}\n")
    send_m2m_event(label)
    
    if label == "lock":
        for _ in range(2):
            GPIO.output(LED_PIN, GPIO.HIGH)
            time.sleep(0.2)
            GPIO.output(LED_PIN, GPIO.LOW)
            time.sleep(0.2)
    else:
        GPIO.output(LED_PIN, GPIO.HIGH)
        time.sleep(0.7)
        GPIO.output(LED_PIN, GPIO.LOW)
    
    is_recording = False
    last_record_end = time.time()
    
def audio_callback(indata, frames, time_info, status):
    global last_trigger_time, is_recording, armed, silence_start, last_record_end
    
    volume_norm = np.linalg.norm(indata) / frames
    current_time = time.time()
    
    if current_time - last_record_end < REARM_DELAY:
        return
    if (
        armed
        and not is_recording
        and volume_norm > TRIGGER_THRESHOLD
    ):
        print(f"Sound detected: {volume_norm:.4f}")
        
        armed = False
        is_recording = True
        silence_start = None
        last_trigger_time = current_time
        
        record_and_classify()
        return
    
    if not armed:
        if volume_norm < SILENCE_THRESHOLD:
            if silence_start is None:
                silence_start = current_time
            elif current_time - silence_start >= SILENCE_TIME:
                print("Silence confirmed - system re-armed")
                armed = True
                silence_start = None
        else:
            silence_start = None


try:
    with sd.InputStream(
        callback=audio_callback,
        channels=1,
        samplerate=SAMPLE_RATE
    ):
        while True:
            time.sleep(0.1)
            
except KeyboardInterrupt:
    print("\nStopped by user")
    
finally:
    GPIO.output(LED_PIN, GPIO.LOW)
    GPIO.cleanup()
    if os.path.exists(TEMP_FILE):
        os.remove(TEMP_FILE)
    print("GPIO Cleaned up safely")

