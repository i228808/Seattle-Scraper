import requests
import re
import cv2
from pathlib import Path
from datetime import datetime
import time

STREAM_BASE = "https://61e0c5d388c2e.streamlock.net/live"
URLS_FILE = "camera_stream_urls.txt"
OUTPUT_DIR = Path("camera_dataset")
OUTPUT_DIR.mkdir(exist_ok=True)

INTERVAL = 5      # seconds between rounds (reduced for speed)
DURATION = 300    # total scrape duration in seconds (None = run indefinitely)

def get_stream_url(camera_name: str) -> str:
    """
    Try to get streaming URL, fallback to static image URL if streaming fails.
    """
    try:
        playlist_url = f"{STREAM_BASE}/{camera_name}.stream/playlist.m3u8"
        print(f"[DEBUG] Fetching playlist for {camera_name}: {playlist_url}")
        
        resp = requests.get(playlist_url, timeout=5)  # Reduced timeout
        resp.raise_for_status()
        text = resp.text
        print(f"[DEBUG] Playlist response length: {len(text)} chars")

        # Find first chunklist line in playlist
        m = re.search(r'(chunklist_[^\s]+\.m3u8)', text)
        if not m:
            print(f"[DEBUG] No chunklist pattern found in playlist for {camera_name}")
            raise RuntimeError(f"No chunklist found for {camera_name}")

        chunk = m.group(1)
        chunklist_url = f"{STREAM_BASE}/{camera_name}.stream/{chunk}"
        print(f"[DEBUG] Found chunklist for {camera_name}: {chunklist_url}")
        return chunklist_url, "stream"
        
    except Exception as e:
        print(f"[DEBUG] Streaming failed for {camera_name}: {e}")
        # Fallback to static image URL
        static_url = f"https://www.seattle.gov/trafficcams/images/{camera_name}.jpg?322"
        print(f"[DEBUG] Using fallback static URL for {camera_name}: {static_url}")
        return static_url, "static"

def capture_one_frame(url: str, camera_name: str, url_type: str):
    print(f"[DEBUG] Attempting to capture frame from {camera_name} using {url_type} URL: {url}")
    
    cap = cv2.VideoCapture(url)
    if not cap.isOpened():
        print(f"[WARN] Cannot open {url_type} for {camera_name}")
        return False

    print(f"[DEBUG] {url_type.title()} opened successfully for {camera_name}, reading frame...")
    ret, frame = cap.read()
    cap.release()
    
    if not ret or frame is None:
        print(f"[WARN] Failed to capture frame from {camera_name}")
        return False

    ts = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    save_dir = OUTPUT_DIR / camera_name
    save_dir.mkdir(parents=True, exist_ok=True)
    out_path = save_dir / f"{ts}.jpg"
    
    print(f"[DEBUG] Saving frame to: {out_path}")
    success = cv2.imwrite(str(out_path), frame)
    
    if success:
        print(f"[OK] Saved frame from {camera_name} ({url_type}) -> {out_path}")
    else:
        print(f"[ERROR] Failed to write frame to {out_path}")
    
    return success

def main():
    # Read camera names (derived from ImageUrl) from file
    print(f"[DEBUG] Reading camera URLs from: {URLS_FILE}")
    with open(URLS_FILE, "r", encoding="utf-8") as f:
        camera_names = [line.strip().split('/')[-2].replace('.stream','') for line in f if line.strip()]

    print(f"[DEBUG] Loaded {len(camera_names)} cameras")
    print(f"[DEBUG] First few camera names: {camera_names[:5]}")
    print(f"[DEBUG] Starting scraping loop with {INTERVAL}s interval for {DURATION}s total duration")

    start = time.time()
    round_num = 0
    
    while True:
        round_num += 1
        print(f"\n[DEBUG] === Starting round {round_num} at {datetime.utcnow().strftime('%H:%M:%S')} ===")
        
        for i, cam_name in enumerate(camera_names):
            print(f"[DEBUG] Processing camera {i+1}/{len(camera_names)}: {cam_name}")
            try:
                url, url_type = get_stream_url(cam_name)
                capture_one_frame(url, cam_name, url_type)
            except Exception as e:
                print(f"[ERROR] {cam_name}: {e}")
            
            print(f"[DEBUG] Waiting 0.2s before next camera...")
            time.sleep(0.2)  # Reduced delay

        elapsed = time.time() - start
        print(f"[DEBUG] Round {round_num} completed. Elapsed time: {elapsed:.1f}s")
        
        if DURATION and elapsed > DURATION:
            print(f"[DEBUG] Duration limit ({DURATION}s) reached. Finished scraping.")
            break
            
        print(f"[DEBUG] Waiting {INTERVAL}s before next round...")
        time.sleep(INTERVAL)

if __name__ == "__main__":
        main()
