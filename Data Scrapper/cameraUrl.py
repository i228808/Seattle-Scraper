import requests
import re
import json

STREAM_BASE = "https://61e0c5d388c2e.streamlock.net/live"

def fetch_cameras(neighborhood):
    url = "https://web.seattle.gov/Travelers/api/Map/GetCamerasByNeighborhood"
    resp = requests.get(url, params={"neighborhood": neighborhood})
    resp.raise_for_status()
    # The API returns double-encoded JSON, so we need to parse it twice
    json_string = resp.json()  # First parse gets us a JSON string
    data = json.loads(json_string)  # Second parse gets us the actual list of dictionaries
    return data

def build_stream_url(image_url):
    # Extract camera name from ImageUrl
    # e.g. 24_NW_Market_EW.jpg  ->  24_NW_Market_EW
    m = re.search(r'([^/]+)\.jpg', image_url)
    if not m:
        return None
    cam_name = m.group(1)
    return f"{STREAM_BASE}/{cam_name}.stream/chunklist.m3u8"

def main():
    # Read neighborhood names from file (from previous step)
    with open("neighborhoods.txt", encoding="utf-8") as f:
        neighborhoods = [line.strip() for line in f if line.strip()]

    with open("camera_stream_urls.txt", "w", encoding="utf-8") as out:
        for nb in neighborhoods:
            try:
                cams = fetch_cameras(nb)
            except Exception as e:
                print(f"Error fetching cameras for {nb}: {e}")
                continue

            for cam in cams:
                img_url = cam.get("ImageUrl")
                if not img_url:
                    continue
                stream_url = build_stream_url(img_url)
                if stream_url:
                    out.write(stream_url + "\n")

    print("All stream URLs saved to camera_stream_urls.txt")

if __name__ == "__main__":
    main()
