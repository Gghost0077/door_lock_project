import csv

FEATURE_FILE = "features.csv"


def classify_event(rms, duration, zcr): 
    #edge based classifier
    
    if rms < 0.02:
        return "noise"
    
    if rms > 0.065:
        return "lock"
    else:
        return "unlock"
    
    
def main():
    try:
        with open(FEATURE_FILE, newline="") as csvfile:
            reader = csv.DictReader(csvfile)
            
            print("Edge AI classification results:\n")
            
            for row in reader:
                rms = float(row["rms_energy"])
                duration = float(row["duration_seconds"])
                zcr = float(row["zero_crossing_rate"])
                
                classification = classify_event(rms, duration, zcr)
                
                print(
                    f"{row['filename']} - {classification} "
                    f"(RMS={rms:.4f}, duration={duration:.2f}s)"
                )
    except FileNotFoundError:
        print("features.csv not found. Run extract_features.py first")
        
main()