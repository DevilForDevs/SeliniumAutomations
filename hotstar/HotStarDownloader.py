import os
import json
import sys
import m3u8
import requests

BASE_DIR = os.path.dirname(
    sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__)
)

PARENT_DIR = os.path.dirname(BASE_DIR)

EPISODES_JSON = os.path.join(BASE_DIR, "episodes.json")
TOKEN_FILE = os.path.join(BASE_DIR, "hotstar_token.txt")
OUTPUT_DIR = os.path.join(PARENT_DIR, "episodes")

# Check episodes.json
if not os.path.isfile(EPISODES_JSON):
    print(f"[ERROR] {EPISODES_JSON} is missing.")
    print("[ERROR] Please place episodes.json in the script directory.")
    raise SystemExit(1)

with open(EPISODES_JSON, "r", encoding="utf-8") as file:
    episodesList = json.load(file)


CLIENT_CAPABILITIES = {
    "ads": ["non_ssai"],
    "audio_channel": ["stereo"],
    "container": ["fmp4", "fmp4br", "ts"],
    "dvr": ["short"],
    "dynamic_range": ["sdr"],
    "encryption": ["widevine", "plain"],
    "ladder": ["web", "tv", "phone"],
    "package": ["dash", "hls"],
    "resolution": ["sd", "hd", "fhd"],
    "video_codec": ["h264"],
    "video_codec_non_secure": ["h264"],
}

DRM_PARAMETERS = {
    "hdcp_version": ["HDCP_V2_2"],
    "widevine_security_level": ["SW_SECURE_DECODE"],
    "playready_security_level": [],
}

PARAMS = {
    "ulp_id": "693",
    "client_capabilities": json.dumps(CLIENT_CAPABILITIES),
    "drm_parameters": json.dumps(DRM_PARAMETERS),
    "request_features": "consent_supported",
    "lang": "hin",
}

TOKEN_FILE = "hotstar_token.txt"

if not os.path.isfile(TOKEN_FILE):
    print(f"[ERROR] {TOKEN_FILE} is missing.")
    raise SystemExit(1)

with open(TOKEN_FILE, "r", encoding="utf-8") as file:
    USER_TOKEN = file.read().strip()

if not USER_TOKEN:
    print("[ERROR] Hotstar token file is empty.")
    raise SystemExit(1)

HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Accept-Encoding": "identity",
    "Accept-Language": "eng",
    "Origin": "https://www.hotstar.com",
    "Referer": "https://www.hotstar.com/in/shows/",
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/159.0.0.0 Safari/537.36"
    ),
    "sec-ch-ua": (
        '"Google Chrome";v="159", ' '"Not/A)Brand";v="8", ' '"Chromium";v="159"'
    ),
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Windows"',
    "sec-fetch-dest": "empty",
    "sec-fetch-mode": "cors",
    "sec-fetch-site": "same-origin",
    "priority": "u=1, i",
    "x-country-code": "in",
    "x-hs-accept-language": "eng",
    "x-hs-app": "261203000",
    "x-hs-client": (
        "platform:web;app_version:26.12.03.0;"
        "browser:Chrome;schema_version:0.0.1900;"
        "os:Windows;os_version:10;"
        "browser_version:159;network_data:4g"
    ),
    "x-hs-is-retry": "false",
    "x-hs-platform": "web",
    "x-hs-retry-count": "0",
    "x-hs-usertoken": USER_TOKEN,
}


def downloadEpisode(masterUrl, fileName):
    session = requests.Session()

    session.headers.update(
        {
            "User-Agent": HEADERS["User-Agent"],
            "Accept": "*/*",
            "Referer": "https://www.hotstar.com/",
            "Origin": "https://www.hotstar.com",
        }
    )

    try:
        response = session.get(masterUrl, timeout=30)
        response.raise_for_status()

        playlist = m3u8.loads(response.text, uri=response.url)

        print("Master playlist loaded")

        best_stream = max(
            playlist.playlists,
            key=lambda stream: (
                stream.stream_info.resolution[1] if stream.stream_info.resolution else 0
            ),
            default=None,
        )

        if not best_stream:
            print("[ERROR] No child playlists found")
            return

        child_response = session.get(best_stream.absolute_uri, timeout=30)
        child_response.raise_for_status()

        child_playlist = m3u8.loads(child_response.text, uri=child_response.url)

        os.makedirs(OUTPUT_DIR, exist_ok=True)

        output_path = os.path.join(OUTPUT_DIR, fileName + ".ts")

        total = len(child_playlist.segments)

        with open(output_path, "wb") as output_file:
            for index, segment in enumerate(child_playlist.segments, 1):
                segment_response = session.get(segment.absolute_uri, timeout=30)
                segment_response.raise_for_status()

                output_file.write(segment_response.content)

                print(
                    f"\rDownloading: {index}/{total}",
                    end="",
                    flush=True,
                )

        print(f"\n[COMPLETED] {output_path}")

    except requests.RequestException as error:
        print("\n[ERROR] Download failed:", error)

    finally:
        session.close()


def download_episode(episode, index, total, session):

    title = episode["title"]

    URL = "https://www.hotstar.com/api/internal/bff" + episode["pageUrl"]

    print(f"\n[{index}/{total}] Processing: {title}")

    try:
        response = session.get(URL, params=PARAMS, timeout=30)

        response.raise_for_status()

        loaded_data = response.json()

        mediaAssets = loaded_data["success"]["page"]["spaces"]["player"][
            "widget_wrappers"
        ][0]["widget"]["data"]["player_config"]["media_asset"]

        phone_url = mediaAssets["primary"]["content_url"]
        tv_url = mediaAssets["fallback"]["content_url"]

        if not phone_url:
            phone_url = tv_url

        if not phone_url:
            print("[ERROR] No playable URL found")
            return

        downloadEpisode(phone_url, title)

    except (requests.RequestException, KeyError, IndexError, TypeError) as error:
        print(f"[ERROR] {title}: {error}")


def main():

    try:
        start = int(input("From episode number: "))
        end = int(input("To episode number: "))

    except ValueError:
        print("[ERROR] Please enter valid episode numbers.")
        return

    if start < 1 or end < start:
        print("[ERROR] Invalid episode range.")
        return

    if end > len(episodesList):
        print(
            f"[ERROR] Only {len(episodesList)} episodes "
            "are available in episodes.json."
        )
        return

    total = end - start + 1

    print(f"\nEpisodes available: {len(episodesList)}")
    print(f"Download range: {start} to {end}")
    print(f"Total episodes: {total}")

    with requests.Session() as session:
        session.headers.update(HEADERS)

        for index, episode_number in enumerate(range(start, end + 1), 1):
            episode = episodesList[episode_number - 1]

            download_episode(episode, index, total, session)

    print("\n[FINISHED] All requested episodes processed.")


if __name__ == "__main__":
    main()
