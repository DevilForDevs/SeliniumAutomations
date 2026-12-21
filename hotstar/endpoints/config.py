import json
import os
import sys

BASE_DIR = (
    os.path.dirname(sys.executable)
    if getattr(sys, "frozen", False)
    else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)
PARENT_DIR = os.path.dirname(BASE_DIR)
DATA_DIR = (
    BASE_DIR if os.path.isfile(os.path.join(BASE_DIR, "episodes.json")) else PARENT_DIR
)
EPISODES_JSON = os.path.join(DATA_DIR, "episodes.json")
TOKEN_FILE = os.path.join(DATA_DIR, "hotstar_token.txt")
OUTPUT_DIR = os.path.join(PARENT_DIR, "episodes")
DEFAULT_WORKERS = 10
MAX_WORKERS = DEFAULT_WORKERS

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

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/159.0.0.0 Safari/537.36"
)


def load_inputs():
    if not os.path.isfile(TOKEN_FILE):
        raise FileNotFoundError(
            f"{TOKEN_FILE} is missing. Place hotstar_token.txt next to "
        )
    with open(TOKEN_FILE, "r", encoding="utf-8") as file:
        user_token = file.read().strip()

    if not user_token:
        raise ValueError("hotstar_token.txt is empty.")
    return user_token


def build_headers(user_token):
    return {
        "Accept": "application/json, text/plain, */*",
        "Accept-Encoding": "identity",
        "Accept-Language": "eng",
        "Origin": "https://www.hotstar.com",
        "Referer": "https://www.hotstar.com/in/shows/",
        "User-Agent": USER_AGENT,
        "sec-ch-ua": (
            '"Google Chrome";v="159", "Not/A)Brand";v="8", "Chromium";v="159"'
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
        "x-hs-usertoken": user_token,
    }
