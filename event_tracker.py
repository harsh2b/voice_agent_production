import time
import os

def listen_to_log():
    log_file = "raw_unity_events.log"
    
    print("==================================================")
    print("🎮 UNITY EVENT TRACKER (Raw JSON Logger)")
    print(f"📡 Watching {log_file}...")
    print("==================================================")
    
    # Create file if it doesn't exist so we don't crash
    if not os.path.exists(log_file):
        with open(log_file, 'w', encoding="utf-8") as f:
            pass

    with open(log_file, "r", encoding="utf-8") as f:
        # Jump to the end of the file so we only see *new* events
        f.seek(0, 2)
        print("\n✅ Watching for new events!\n")
        
        while True:
            line = f.readline()
            if not line:
                time.sleep(0.1)
                continue
            
            print(f"📥 [UNITY EVENT] --> {line.strip()}")

if __name__ == "__main__":
    listen_to_log()
