import requests
import json

def fetch_neighborhoods():
    url = "https://web.seattle.gov/Travelers/api/Map/GetAllNeighborhoods"
    resp = requests.get(url)
    resp.raise_for_status()
    # The API returns double-encoded JSON, so we need to parse it twice
    json_string = resp.json()  # First parse gets us a JSON string
    data = json.loads(json_string)  # Second parse gets us the actual list of dictionaries
    return data

def save_display_names(neighborhoods, out_path="neighborhoods.txt"):
    # neighborhoods is likely a list of dicts
    with open(out_path, "w", encoding="utf-8") as f:
        for nb in neighborhoods:
            # try accessing DisplayName key (adjust if JSON uses another key)
            name = nb.get("DisplayName") or nb.get("displayName") or nb.get("Name")
            if name:
                f.write(name + "\n")

def main():
    nb = fetch_neighborhoods()
    print("Fetched {} neighborhoods".format(len(nb)))
    save_display_names(nb)
    print("Saved to file: neighborhoods.txt")

if __name__ == "__main__":
    main()
