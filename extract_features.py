print("is runnging the le code")

import os
import numpy as np
import soundfile as sf
import csv
from collections import defaultdict

AUDIO_DIR = "door_events"
OUTPUT_CSV = "features.csv"

def extract_features(filepath):
    
    audio, samplerate = sf.read(filepath)
    
    if audio.ndim > 1:
        audio = audio[:, 0]
    
    
    rms = np.sqrt(np.mean(audio ** 2))
    
    peak = np.max(np.abs(audio))
    
    duration = len(audio) / samplerate
    
    zero_crossings = np.mean(np.abs(np.diff(np.sign(audio)))) / 2
    
    return rms, peak, duration, zero_crossings


def infer_label(filename):
    
    fname = filename.lower()
    
    if fname.startswith("lock"):
        return "lock"
    elif fname.startswith("unlock"):
        return "unlock"
    elif fname.startswith("noise"):
        return "noise"
    else:
        return "unkown"
    
def main():
    if not os.path.exists(AUDIO_DIR):
        print(f"Audio directory '{AUDIO_DIR}' not found")
        return
    
    files = [f for f in os.listdir(AUDIO_DIR) if f.endswith(".wav")]
    print("found files:", files)
    
    if not files:
        print("No WAV files found")
        return
        
    stats = defaultdict(list)
    
    with open(OUTPUT_CSV, mode="w", newline="") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow([
            "filename",
            "rms_energy",
            "peak_amplitude",
            "duration_seconds",
            "zero_crossing_rate",
            "label"
        ])
        
        for filename in files:
            
            path = os.path.join(AUDIO_DIR, filename)
            rms, peak, duration, zcr = extract_features(path)
            label = infer_label(filename)
            
            writer.writerow([
                filename,
                f"{rms:.6f}",
                f"{peak:.6f}",
                f"{duration:.3f}",
                f"{zcr:.6f}",
                label
            ])
            
            stats[label].append({
                "rms": rms,
                "duration": duration,
                "zcr": zcr,
                "peak": peak
            })
            
            
            print(f"processed: {filename}")
            
    print(f"\nFeature extraction complete - {OUTPUT_CSV}")
    
    print("\nAVERAGE FEATURE VALUES")
    
    for label, values in stats.items():
        if not values:
            continue
            
        avg_rms = np.mean([v["rms"] for v in values])
        avg_duration = np.mean([v["duration"] for v in values])
        avg_zcr = np.mean([v["zcr"] for v in values])
        avg_peak = np.mean([v["peak"] for v in values])
        
        print(f"\nClass: {label}")
        print(f" Avg RMS Energy: {avg_rms:.4f}")
        print(f" Avg Peak: {avg_peak:.4f}")
        print(f" Avg Duration: {avg_duration:.2f} s")
        print(f" Avg Zero Crossing Rate: {avg_zcr:.4f}")
    

main()
    
print("reached")
