import sounddevice as sd
import numpy as np
from scipy.io.wavfile import write
import RPi.GPIO as GPIO
import time
import os

SAMPLE_RATE = 44100
THRESHOLD = 0.03
RECORD_SECONDS = 7
COOLDOWN = 5
OUTPUT_DIR = "door_events"
LED_PIN = 17
SILENCE_THRESHOLD = 0.013
SILENCE_TIME = 1.0
POST_RECORD_COOLDOWN = 2.0
last_record_end_time = 0



GPIO.setmode(GPIO.BCM)
GPIO.setup(LED_PIN, GPIO.OUT)


os.makedirs(OUTPUT_DIR, exist_ok=True)

print("Event based recording starts now")
print("waiting for loud sound")

is_recording = False

def wait_for_silence():
    
    print("Waiting for silence...")
    silence_start = None
    
    try:
        while True:
            audio = sd.rec(
                int(0.2 * SAMPLE_RATE),
                samplerate=SAMPLE_RATE,
                channels=1
            )
            sd.wait()
            rms = np.sqrt(np.mean(audio**2))
            print(f"Silence RMS: {rms:.4f}")
        
            if rms < SILENCE_THRESHOLD:
                if silence_start is None:
                    silence_start = time.time()
                elif time.time() - silence_start >= SILENCE_TIME:
                    print("Silence confirmed")
                    return
            else:
                silence_start = None
                
    except KeyboardInterrupt:
        print("Silecne wait interrupted by user")
        raise
            
    

def record_with_feedback():
    print("Recording Started")
    
    frames = int(RECORD_SECONDS * SAMPLE_RATE)
    recording = sd.rec(frames, samplerate=SAMPLE_RATE, channels=1)
    
    for remaining in range(RECORD_SECONDS, 0, -1):
        GPIO.output(LED_PIN, GPIO.HIGH)
        print(f"recording... {remaining}s remaingin")
        time.sleep(0.5)
        
    sd.wait()
    
    timestamp = time.strftime("%Y%m%d-%H%M%S")
    filename = f"{OUTPUT_DIR}/event_{timestamp}.wav"
    write(filename, SAMPLE_RATE, recording)
    
    print(f"Recording finished. Saved: {filename}")
    GPIO.output(LED_PIN, GPIO.LOW)
    
    wait_for_silence()
    
    


def audio_callback(indata, frames, time_info, status):
    global is_recording, last_record_end_time
    
    current_time = time.time()
    
    if current_time - last_record_end_time < POST_RECORD_COOLDOWN:
        return
    
    if is_recording:
        return 
    
    volume_norm = np.linalg.norm(indata) / frames
    
    if volume_norm > THRESHOLD:
        print(f"Sound Detected Level: {volume_norm:.3f}")
        is_recording = True
        
        record_with_feedback()
        
        is_recording = False
        last_record_end_time = time.time()
        print("Waiting for next sound")
        
        
        

try: 
    with sd.InputStream(callback=audio_callback, channels=1, samplerate=SAMPLE_RATE):
        
        while True:
            time.sleep(0.1)
        
except KeyboardInterrupt:
    print("\n Program Stopped by user")

finally:
    GPIO.output(LED_PIN, GPIO.LOW)
    GPIO.cleanup()
    print("GPIO cleaned up safely")
