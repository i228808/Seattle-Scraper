import utils.session
import requests
import os
import re
import json

def fetch_cameras(neighborhood: str):
    """
    Fetch camera list for a given neighborhood
    """
    url = "https://web.seattle.gov/Travelers/api/Map/GetCamerasByNeighborhood"
    resp = requests.get(url, params={"neighborhood": neighborhood})
    resp.raise_for_status()
    # The API returns double-encoded JSON, so we need to parse it twice
    json_string = resp.json()  # First parse gets us a JSON string
    data = json.loads(json_string)  # Second parse gets us the actual list of dictionaries
    return data

def trim_image_url(img_url: str) -> str:
    """
    Remove the '.jpg' suffix and anything after it (e.g. query params).
    E.g. "https://…/cam123.jpg?token=…"
    -> "https://…/cam123"
    """
    # One way: split on '.jpg' and keep the part before
    parts = img_url.split(".jpg", 1)
    return parts[0] if parts else img_url

def process_neighborhoods(nb_list, out_path="camera_urls_trimmed.txt"):
    """
    For each neighborhood in nb_list, fetch its cameras, process ImageUrl, write to file.
    """
    with open(out_path, "w", encoding="utf-8") as fout:
        for nb in nb_list:
            nb = nb.strip()
            if not nb:
                continue
            try:
                cams = fetch_cameras(nb)
            except Exception as e:
                print(f"Error fetching cameras for {nb}: {e}")
                continue

            for cam in cams:
                img_url = cam.get("ImageUrl") or cam.get("imageUrl") or cam.get("ImageURL")
                if not img_url:
                    continue
                trimmed = trim_image_url(img_url)
                # Write only the trimmed URL
                fout.write(f"{trimmed}\n")

def load_neighborhoods_from_file(in_path="neighborhoods.txt"):
    """
    Read neighborhood names (one per line) from a file.
    """
    if not os.path.exists(in_path):
        print(f"Input file {in_path} not found.")
        return []
    with open(in_path, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]

def main():
    neighborhoods = load_neighborhoods_from_file("neighborhoods.txt")
    if not neighborhoods:
        print("No neighborhoods to process.")
        return
    print(f"Processing {len(neighborhoods)} neighborhoods...")
    process_neighborhoods(neighborhoods, out_path="camera_urls_trimmed.txt")
    print("Done. Trimmed ImageUrl list written to camera_urls_trimmed.txt")

if __name__ == "__main__":
    main()
