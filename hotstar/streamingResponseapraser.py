
import os
import json
import subprocess
import m3u8
import requests
from urllib.parse import urlparse, urlunparse,urljoin,urlsplit

import re


with open("episodes.json", "r", encoding="utf-8") as file:
      eiposdesList = json.load(file)
      
episode1Url=eiposdesList[10]["pageUrl"]       
URL = (
    f"https://www.hotstar.com/api/internal/bff{episode1Url}"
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
    "video_codec_non_secure": ["h264"]
}

DRM_PARAMETERS = {
    "hdcp_version": ["HDCP_V2_2"],
    "widevine_security_level": ["SW_SECURE_DECODE"],
    "playready_security_level": []
}

PARAMS = {
    "ulp_id": "693",
    "client_capabilities": json.dumps(CLIENT_CAPABILITIES),
    "drm_parameters": json.dumps(DRM_PARAMETERS),
    "request_features": "consent_supported",
    "lang": "hin"
}

# Read the token from your local environment.
USER_TOKEN = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJ7XCJoSWRcIjpcIjJjYzY4MTI2NzNhYjRlMzA4MmJjMjIzNzhlZTAzMzYyXCIsXCJwSWRcIjpcImFiYTU3YjMxMDQ1YzRkOTFhMzE4ZWU1ZDU3ZDQ3YWRjXCIsXCJkd0hpZFwiOlwiNzY3ZTBmY2ZiODRmYWQ4ZGU0YzU0MTBlYTg2NmU4MzhjMjIwYzcyNjZkODc0ZGI1YjYwMzFjYzg0MDA2M2ZjNlwiLFwiZHdQaWRcIjpcImEyZTZmNzkwZDQzOGRjMGJhM2ZhNTEzMTY3MDczY2EyYWRiN2FkOTllNjYyMjkzNzU5MjRiM2RiMzM1M2I3MWVcIixcIm9sZEhpZFwiOlwiMmNjNjgxMjY3M2FiNGUzMDgyYmMyMjM3OGVlMDMzNjJcIixcIm9sZFBpZFwiOlwiYWJhNTdiMzEwNDVjNGQ5MWEzMThlZTVkNTdkNDdhZGNcIixcImlzUGlpVXNlck1pZ3JhdGVkXCI6ZmFsc2UsXCJuYW1lXCI6XCJ4eFwiLFwicGhvbmVcIjpcIjc2MzI5NzUzNjZcIixcImlwXCI6XCI0Ny4zMS4xMTAuMjMwXCIsXCJjb3VudHJ5Q29kZVwiOlwiaW5cIixcImN1c3RvbWVyVHlwZVwiOlwibnVcIixcInR5cGVcIjpcInBob25lXCIsXCJpc0VtYWlsVmVyaWZpZWRcIjpmYWxzZSxcImlzUGhvbmVWZXJpZmllZFwiOnRydWUsXCJkZXZpY2VJZFwiOlwiMWJiNzY3LTVkYzQ0OC04MTNhOWItNzhmNDI4XCIsXCJwcm9maWxlXCI6XCJBRFVMVFwiLFwidmVyc2lvblwiOlwidjJcIixcInN1YnNjcmlwdGlvbnNcIjp7XCJpblwiOnt9fSxcImVudFwiOlwiQ2hvS0Vnb0FDZzRTQlRVMU9ETTJFZ1UyTkRBME9SSUVPR1JZQVFvTEVna0lDamdCVU5BRldBRUt5Z0VLQlFvRENnRUFFc0FCRWdkaGJtUnliMmxrRWdOcGIzTVNDV0Z1WkhKdmFXUjBkaElHWm1seVpYUjJFZ2RoY0hCc1pYUjJFZ1J5YjJ0MUVnTjNaV0lTQkcxM1pXSVNCM1JwZW1WdWRIWVNCWGRsWW05ekVnWnFhVzl6ZEdJU0NtTm9jbTl0WldOaGMzUVNCSFIyYjNNU0JIQmpkSFlTQTJwcGJ4SUhhbWx2TFd4NVpoSUVlR0p2ZUJJTGNHeGhlWE4wWVhScGIyNFNER3BwYjNCb2IyNWxiR2wwWlJJTlptVmhkSFZ5WlcxdlltbHNaUm9DYzJRYUFtaGtJZ056WkhJcUJuTjBaWEpsYjFnQkVqSUlBUm9BSUFFd0FUb2ZDaHRJYjNSemRHRnlVSEpsYldsMWJTNUpUaTVOYjI1MGFDNHlPVGtRQVVJSEtKRGYzNENTTkE9PVwiLFwiaXNzdWVkQXRcIjoxNzk3MTc4MTA1NjUyLFwibWF0dXJpdHlMZXZlbFwiOlwiQVwiLFwiaW1nXCI6XCIzOFwiLFwiZHBpZFwiOlwiYWJhNTdiMzEwNDVjNGQ5MWEzMThlZTVkNTdkNDdhZGNcIixcInN0XCI6MSxcImRhdGFcIjpcIkNnUUlBRG9BQ2k0SUFFSXFDaWhDTWpZek1XUXhZalkxTm1VMU5HVXhabUkxTTJOa1lqVTVObUppWXprMU9XVmhhRXMxWlhoVUNoSUlBQ0lPZ0FGamlBRUJrQUdDNDdmNjN6ST1cIn0iLCJpc3MiOiJVTSIsImV4cCI6MTc5NzI2NDUwNSwianRpIjoiOWNiOGEyODNhOWRlNDUwYmJiZTZmMThkM2VhNTY0YTUiLCJpYXQiOjE3OTcxNzgxMDUsImFwcElkIjoiIiwidGVuYW50IjoiIiwidmVyc2lvbiI6IjFfMCIsImF1ZCI6InVtX2FjY2VzcyJ9.ZSUZPg_8bLvgmgicL9k849m418AeaF6zWct4wBh9Kh8"

if not USER_TOKEN:
    raise RuntimeError(
        "HOTSTAR_USER_TOKEN environment variable is not set."
    )

HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Accept-Encoding": "identity",
    "Accept-Language": "eng",

    "Origin": "https://www.hotstar.com",
    "Referer": (
        "https://www.hotstar.com/in/shows/"
    ),

    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/159.0.0.0 Safari/537.36"
    ),

    "sec-ch-ua": (
        '"Google Chrome";v="159", '
        '"Not/A)Brand";v="8", '
        '"Chromium";v="159"'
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
    "x-hs-usertoken": USER_TOKEN
}



    

def download_playlist(session, url, filename):
    try:
        response = session.get(url, timeout=30)

        print("Status:", response.status_code)
        print("Content-Type:", response.headers.get("Content-Type"))

        response.raise_for_status()

        with open(filename, "w", encoding="utf-8") as file:
            file.write(response.text)

        print("Playlist saved:", filename)
        return True

    except requests.exceptions.RequestException as error:
        print("Request failed:", error)

    except OSError as error:
        print("File error:", error)

    return False


def download_mp4(url, filename):
    command = [
    "ffmpeg",
    "-y",
    "-i", url,
    filename
    ]
    
    

    try:
        print("Starting FFmpeg download...")

        result = subprocess.run(command)

        if result.returncode == 0:
            print("MP4 saved:", filename)
            return True

        print("FFmpeg failed with code:", result.returncode)

    except FileNotFoundError:
        print("FFmpeg not found. Add FFmpeg to PATH.")

    except OSError as error:
        print("Execution error:", error)

    return False

def main():
    with requests.Session() as session:
        session.headers.update(HEADERS)

        try:
            response = session.get(
                URL,
                params=PARAMS,
                timeout=30
            )
            loaded_data = response.json()

            print("Status:", response.status_code)
            mediaAssets = loaded_data["success"]["page"]["spaces"]["player"]["widget_wrappers"][0]["widget"]["data"]["player_config"]["media_asset"]
            tv_url = mediaAssets["fallback"]["content_url"]
            phone_url = mediaAssets["primary"]["content_url"] 
            # Master playlist URL
            master_url =phone_url
            print(master_url)
            download_mp4(master_url,"episode10.mp4")
            

            # session2 = requests.Session()
            # response = session2.get(master_url, timeout=30)
            # download_playlist(session2,master_url,"master.m3u8")
            # response.raise_for_status()

            # print("Master playlist:", response.status_code)
            # download_playlist(session2,master_url.replace("master-phone.m3u8","media-6/index.m3u8"),"higestResoltionindex.m3u8")
            # download_playlist(session2, master_url.replace("master-phone.m3u8","media-6/segment-0.ts"), "seg100.ts")
          
           
        except requests.exceptions.HTTPError as error:
            print("\nHTTP error:", error)
            print(response.text[:3000])

        except requests.exceptions.RequestException as error:
            print("\nRequest failed:", error)


if __name__ == "__main__":
    main()



