import json
from urllib.parse import urljoin

import requests

BASE_API = "https://www.hotstar.com/api/internal/bff/"

URL = f"{BASE_API}v2/slugs/in/shows/mahadev/12"


# token from web dev tools
USER_TOKEN = ""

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


def get_seasons(data):
    tabs = data["success"]["page"]["spaces"]["tray"]["widget_wrappers"][0]["widget"][
        "data"
    ]["category_picker"]["data"]["tabs"]

    return [
        {
            "title": tab["tab"]["data"]["title"],
            "tray_widget_url": tab["tab"]["data"]["tray_widget_url"],
        }
        for tab in tabs
    ]


def downloadEpisodes(season):
    collected_episodes = []
    current_url = urljoin(BASE_API, season["tray_widget_url"].lstrip("/"))
    page_number = 0

    with requests.Session() as session:
        session.headers.update(HEADERS)

        while current_url:
            page_number += 1
            print(f"\nFetching {season['title']} page {page_number}...")

            response = session.get(current_url, timeout=30)
            print("Status:", response.status_code)
            response.raise_for_status()

            response_data = response.json()
            widget_data = response_data["success"]["widget_wrapper"]["widget"]["data"]
            episodes = widget_data["items"]

            for episode in episodes:
                playable_data = episode["playable_content"]["data"]
                tags = playable_data["tags"]
                episode_title = playable_data["title"]
                episode_name = " ".join(tag["value"] for tag in tags[:2])
                title = (
                    f"{episode_name} - {episode_title}"
                    if episode_name
                    else episode_title
                )
                page_url = playable_data["actions"]["on_click"][-1]["page_navigation"][
                    "page_url"
                ]

                collected_episodes.append(
                    {
                        "title": title,
                        "pageUrl": page_url,
                    }
                )

            next_tray_url = widget_data.get("next_tray_url")
            current_url = (
                urljoin(BASE_API, next_tray_url.lstrip("/")) if next_tray_url else None
            )

    return collected_episodes


def main():
    try:
        with requests.Session() as session:
            session.headers.update(HEADERS)
            response = session.get(URL, timeout=30)

            print("Status:", response.status_code)
            response.raise_for_status()

            data = response.json()
            seasons = get_seasons(data)

        for season in seasons:
            episodes = downloadEpisodes(season)
            output_file = f"{season['title']}.json"
            with open(output_file, "w", encoding="utf-8") as file:
                json.dump(episodes, file, indent=4, ensure_ascii=False)

            print(f"Saved {len(episodes)} episodes to: {output_file}")

    except requests.exceptions.HTTPError as error:
        print("HTTP error:", error)
        if error.response is not None:
            print(error.response.text)

    except requests.exceptions.RequestException as error:
        print("Request failed:", error)

    except (ValueError, KeyError, IndexError, TypeError) as error:
        print("Response parsing error:", error)


if __name__ == "__main__":
    main()
