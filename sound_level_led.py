import sounddevice as sd
import numpy as np
import RPi.GPIO as GPIO
import time

LED_PIN = 17
MIC_DEVICE = 3
SAMPLE_RATE = 44100
BLOCK_DURATION = 0.25
THRESHOLD = 0.02

GPIO.setmode(GPIO.BCM)
GPIO.setup(LED_PIN, GPIO.OUT)
GPIO.output(LED_PIN, GPIO.LOW)

def audio_callback(indata, frames, time_info, status):
    if status:
        print(status)
    
    rms = np.sqrt(np.mean(indata**2))
    print(f"Sound level (RMS): {rms:.4f}")
    
    if rms > THRESHOLD:
        GPIO.output(LED_PIN, GPIO.HIGH)
    else:
        GPIO.output(LED_PIN, GPIO.LOW)
        
try:
    print("Listening for sound... press ctrl +C to stop")
    
    with sd.InputStream(
        device=MIC_DEVICE,
        channels=1,
        samplerate=SAMPLE_RATE,
        blocksize=int(SAMPLE_RATE * BLOCK_DURATION),
        callback=audio_callback
    ):
        while True:
            time.sleep(0.1)
            
except KeyboardInterrupt:
    print("\nStopping program")
    
finally:
    GPIO.output(LED_PIN, GPIO.LOW)
    GPIO.cleanup()
