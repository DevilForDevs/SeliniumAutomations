

import json
import requests


URL = (
    "https://www.hotstar.com/api/internal/bff/v2/pages/978/spaces/12545/widgets/90986/widgets/168?content_id=693&page_enum=detail&season_content_id=694&season_id=694&wti_name=EpisodeNavigation"
)



# Read the token from your local environment.
USER_TOKEN = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJ7XCJoSWRcIjpcIjJjYzY4MTI2NzNhYjRlMzA4MmJjMjIzNzhlZTAzMzYyXCIsXCJwSWRcIjpcImFiYTU3YjMxMDQ1YzRkOTFhMzE4ZWU1ZDU3ZDQ3YWRjXCIsXCJkd0hpZFwiOlwiNzY3ZTBmY2ZiODRmYWQ4ZGU0YzU0MTBlYTg2NmU4MzhjMjIwYzcyNjZkODc0ZGI1YjYwMzFjYzg0MDA2M2ZjNlwiLFwiZHdQaWRcIjpcImEyZTZmNzkwZDQzOGRjMGJhM2ZhNTEzMTY3MDczY2EyYWRiN2FkOTllNjYyMjkzNzU5MjRiM2RiMzM1M2I3MWVcIixcIm9sZEhpZFwiOlwiMmNjNjgxMjY3M2FiNGUzMDgyYmMyMjM3OGVlMDMzNjJcIixcIm9sZFBpZFwiOlwiYWJhNTdiMzEwNDVjNGQ5MWEzMThlZTVkNTdkNDdhZGNcIixcImlzUGlpVXNlck1pZ3JhdGVkXCI6ZmFsc2UsXCJuYW1lXCI6XCJ4eFwiLFwicGhvbmVcIjpcIjc2MzI5NzUzNjZcIixcImlwXCI6XCI0Ny4zMS4xMTAuMjMwXCIsXCJjb3VudHJ5Q29kZVwiOlwiaW5cIixcImN1c3RvbWVyVHlwZVwiOlwibnVcIixcInR5cGVcIjpcInBob25lXCIsXCJpc0VtYWlsVmVyaWZpZWRcIjpmYWxzZSxcImlzUGhvbmVWZXJpZmllZFwiOnRydWUsXCJkZXZpY2VJZFwiOlwiMWJiNzY3LTVkYzQ0OC04MTNhOWItNzhmNDI4XCIsXCJwcm9maWxlXCI6XCJBRFVMVFwiLFwidmVyc2lvblwiOlwidjJcIixcInN1YnNjcmlwdGlvbnNcIjp7XCJpblwiOnt9fSxcImVudFwiOlwiQ2hvS0Vnb0FDZzRTQlRVMU9ETTJFZ1UyTkRBME9SSUVPR1JZQVFvTEVna0lDamdCVU5BRldBRUt5Z0VLQlFvRENnRUFFc0FCRWdkaGJtUnliMmxrRWdOcGIzTVNDV0Z1WkhKdmFXUjBkaElHWm1seVpYUjJFZ2RoY0hCc1pYUjJFZ1J5YjJ0MUVnTjNaV0lTQkcxM1pXSVNCM1JwZW1WdWRIWVNCWGRsWW05ekVnWnFhVzl6ZEdJU0NtTm9jbTl0WldOaGMzUVNCSFIyYjNNU0JIQmpkSFlTQTJwcGJ4SUhhbWx2TFd4NVpoSUVlR0p2ZUJJTGNHeGhlWE4wWVhScGIyNFNER3BwYjNCb2IyNWxiR2wwWlJJTlptVmhkSFZ5WlcxdlltbHNaUm9DYzJRYUFtaGtJZ056WkhJcUJuTjBaWEpsYjFnQkVqSUlBUm9BSUFFd0FUb2ZDaHRJYjNSemRHRnlVSEpsYldsMWJTNUpUaTVOYjI1MGFDNHlPVGtRQVVJSEtKRGYzNENTTkE9PVwiLFwiaXNzdWVkQXRcIjoxNzk3MTc4MTA1NjUyLFwibWF0dXJpdHlMZXZlbFwiOlwiQVwiLFwiaW1nXCI6XCIzOFwiLFwiZHBpZFwiOlwiYWJhNTdiMzEwNDVjNGQ5MWEzMThlZTVkNTdkNDdhZGNcIixcInN0XCI6MSxcImRhdGFcIjpcIkNnUUlBRG9BQ2k0SUFFSXFDaWhDTWpZek1XUXhZalkxTm1VMU5HVXhabUkxTTJOa1lqVTVObUppWXprMU9XVmhhRXMxWlhoVUNoSUlBQ0lPZ0FGamlBRUJrQUdDNDdmNjN6ST1cIn0iLCJpc3MiOiJVTSIsImV4cCI6MTc5NzI2NDUwNSwianRpIjoiOWNiOGEyODNhOWRlNDUwYmJiZTZmMThkM2VhNTY0YTUiLCJpYXQiOjE3OTcxNzgxMDUsImFwcElkIjoiIiwidGVuYW50IjoiIiwidmVyc2lvbiI6IjFfMCIsImF1ZCI6InVtX2FjY2VzcyJ9.ZSUZPg_8bLvgmgicL9k849m418AeaF6zWct4wBh9Kh8"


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

collectedEpisodes=[]

from urllib.parse import urljoin

BASE_API = "https://www.hotstar.com/api/internal/bff/"


def main():
    collectedEpisodes = []
    current_url = URL
    page_number = 0

    with requests.Session() as session:
        session.headers.update(HEADERS)

        try:
            while current_url:

                page_number += 1

                print(f"\nFetching page {page_number}...")

                response = session.get(current_url)
                print("Status:", response.status_code)

                response.raise_for_status()

                response_data = response.json()

                widget_data = (
                    response_data["success"]
                    ["widget_wrapper"]
                    ["widget"]
                    ["data"]
                )

                episodes = widget_data["items"]

                print("Episodes received:", len(episodes))

                for index, episode in enumerate(episodes, start=1):

                    playable_data = episode["playable_content"]["data"]

                    tags = playable_data["tags"]
                    title = playable_data["title"]

                    first_two_tags = " ".join(
                        tag["value"] for tag in tags[:2]
                    )

                    final_title = f"{first_two_tags} - {title}"

                    page_url = (
                        playable_data["actions"]
                        ["on_click"][-1]
                        ["page_navigation"]
                        ["page_url"]
                    )

                    collectedEpisodes.append({
                        "title": final_title,
                        "pageUrl": page_url
                    })

                    print(
                        f"[Page {page_number}] "
                        f"[{index}/{len(episodes)}] "
                        f"{final_title}"
                    )

                # Get next page URL
                next_tray_url = widget_data.get("next_tray_url")

                if next_tray_url:
                    current_url = urljoin(
                        BASE_API,
                        next_tray_url.lstrip("/")
                    )
                else:
                    current_url = None

            # Save all episodes after pagination finishes
            with open("episodes.json", "w", encoding="utf-8") as file:
                json.dump(
                    collectedEpisodes,
                    file,
                    indent=4,
                    ensure_ascii=False
                )

            print("\nPagination completed.")
            print("Total episodes:", len(collectedEpisodes))
            print("Saved to episodes.json")

        except requests.exceptions.HTTPError as error:
            print("\nHTTP error:", error)
            print(response.text)

        except requests.exceptions.RequestException as error:
            print("\nRequest failed:", error)

        except (KeyError, IndexError, TypeError) as error:
            print("\nResponse parsing error:", error)


if __name__ == "__main__":
    main()


