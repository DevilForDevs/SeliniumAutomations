import json
from urllib.parse import urlparse, urlunparse

with open("hotstar/hotstar_responsejjii.json", "r", encoding="utf-8") as file:
    loaded_data = json.load(file)

mediaAssets = loaded_data["success"]["page"]["spaces"]["player"]["widget_wrappers"][0]["widget"]["data"]["player_config"]["media_asset"]

phone_url = mediaAssets["primary"]["content_url"]
tv_url = mediaAssets["fallback"]["content_url"]

parsed = urlparse(tv_url)
base_url = urlunparse(parsed._replace(query="", fragment="")).rsplit("/", 1)[0]

highest_media_url = f"{base_url}/media-7/index.m3u8"

print("Phone URL:", phone_url)
print("TV URL:", tv_url)
print("Highest media URL:", highest_media_url)