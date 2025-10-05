import requests
import json
import os
from tqdm import tqdm
from requests_toolbelt.multipart.encoder import MultipartEncoder, MultipartEncoderMonitor

API_URL = "http://127.0.0.1:5000/analyze"


VIDEO_PATH = "dance.mp4" 
def create_upload_monitor(encoder):
    upload_size = encoder.len
    
    # Create the tqdm progress bar
    progress_bar = tqdm(
        total=upload_size,
        unit="B",          # Unit is Bytes
        unit_scale=True,   # Automatically convert to KB, MB
        unit_divisor=1024,
        desc=f"Uploading {os.path.basename(VIDEO_PATH)}"
    )

    def callback(monitor):
        """The function that the monitor calls to update the progress."""
        progress_bar.update(monitor.bytes_read - progress_bar.n)

    return progress_bar, callback

try:
    if not os.path.exists(VIDEO_PATH):
        raise FileNotFoundError
        
    encoder = MultipartEncoder(
        fields={'file': (os.path.basename(VIDEO_PATH), open(VIDEO_PATH, 'rb'), 'video/mp4')}
    )
    
    progress_bar, callback = create_upload_monitor(encoder)
    monitor = MultipartEncoderMonitor(encoder, callback)
    
    print("Starting analysis...")
    
    headers = {'Content-Type': monitor.content_type}
    response = requests.post(API_URL, data=monitor, headers=headers)
    
    progress_bar.close()

    # --- REFINED ERROR HANDLING ---
    if response.status_code == 200:
        print("\nAnalysis successful!")
        print(json.dumps(response.json(), indent=4))
    else:
        print(f"\n--- SERVER CRASHED (Error: {response.status_code}) ---")
        print("--- SERVER'S RAW ERROR MESSAGE ---")
        print(response.text) # Use .text instead of .json()

except FileNotFoundError:
    print(f"Error: The file '{VIDEO_PATH}' was not found.")
except requests.exceptions.ConnectionError:
    print("\nError: Connection refused. Is the server running?")
except Exception as e:
    print(f"An unexpected client-side error occurred: {e}")