import os
import json
import requests

URL = (
    "https://www.hotstar.com/api/internal/bff/v2/"
    "slugs/in/shows/jiji-maa/15376/"
    "phalguni-stands-against-uttara/1000191151/watch"
)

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

# token from dev tools
USER_TOKEN = ""
if not USER_TOKEN:
    raise RuntimeError("HOTSTAR_USER_TOKEN environment variable is not set.")

HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Accept-Encoding": "identity",
    "Accept-Language": "eng",
    "Origin": "https://www.hotstar.com",
    "Referer": ("https://www.hotstar.com/in/shows/"),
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


def main():
    with requests.Session() as session:
        session.headers.update(HEADERS)

        try:
            response = session.get(URL, params=PARAMS, timeout=30)

            print("Status:", response.status_code)
            print("Content-Type:", response.headers.get("Content-Type"))
            print("Content-Encoding:", response.headers.get("Content-Encoding"))
            print("Final URL:", response.url)

            response.raise_for_status()

            # requests decodes supported compression automatically.
            data = response.json()

            # Print formatted JSON.
            formatted_json = json.dumps(data, indent=4, ensure_ascii=False)

            print("\n========== RESPONSE JSON ==========\n")
            print(formatted_json)

            # Save response to a file.
            output_file = "hotstar_responsejjii.json"

            with open(output_file, "w", encoding="utf-8") as file:
                json.dump(data, file, indent=4, ensure_ascii=False)

            print(f"\nJSON saved to: {output_file}")

        except requests.exceptions.JSONDecodeError:
            print("\nResponse is not valid JSON.")
            print("First 3000 characters:")
            print(response.text[:3000])

        except requests.exceptions.HTTPError as error:
            print("\nHTTP error:", error)
            print(response.text[:3000])

        except requests.exceptions.RequestException as error:
            print("\nRequest failed:", error)


if __name__ == "__main__":
    main()
