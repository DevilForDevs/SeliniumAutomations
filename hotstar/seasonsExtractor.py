import json
from urllib.parse import quote, unquote, urljoin, urlsplit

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


def parse_show_url(show_url):
    parsed_url = urlsplit(show_url.strip())
    if parsed_url.scheme.lower() != "https" or parsed_url.hostname not in {
        "hotstar.com",
        "www.hotstar.com",
    }:
        raise ValueError("Enter a valid HTTPS Hotstar show URL.")

    path_parts = [
        unquote(part) for part in parsed_url.path.strip("/").split("/")
    ]
    if (
        len(path_parts) != 4
        or path_parts[:2] != ["in", "shows"]
        or not path_parts[2]
        or not path_parts[3].isdigit()
    ):
        raise ValueError(
            "The URL must have this format: "
            "https://www.hotstar.com/in/shows/show-name/show-id"
        )

    return path_parts[2], path_parts[3]


def build_show_api_url(show_url):
    show_name, show_id = parse_show_url(show_url)
    return (
        f"{BASE_API}v2/slugs/in/shows/"
        f"{quote(show_name, safe='-')}/{quote(show_id, safe='')}"
    )


def _check_not_stopping(stop_event):
    if stop_event and stop_event.is_set():
        raise InterruptedError("The application is shutting down.")


def load_episodes(show_url, season_number, headers, stop_event=None):
    _check_not_stopping(stop_event)
    try:
        season_number = int(season_number)
    except (TypeError, ValueError):
        raise ValueError("Season number must be a positive integer.") from None
    if season_number < 1:
        raise ValueError("Season number must be a positive integer.")

    with requests.Session() as session:
        session.headers.update(headers)
        response = session.get(build_show_api_url(show_url), timeout=30)
        response.raise_for_status()
        _check_not_stopping(stop_event)
        seasons = get_seasons(response.json())

    if season_number > len(seasons):
        raise ValueError(
            f"Season number must be between 1 and {len(seasons)} for this show."
        )
    return downloadEpisodes(seasons[season_number - 1], headers, stop_event)


def downloadEpisodes(season, headers=None, stop_event=None):
    collected_episodes = []
    current_url = urljoin(BASE_API, season["tray_widget_url"].lstrip("/"))
    page_number = 0

    with requests.Session() as session:
        session.headers.update(headers or HEADERS)

        while current_url:
            _check_not_stopping(stop_event)
            page_number += 1
            print(f"\nFetching {season['title']} page {page_number}...")

            response = session.get(current_url, timeout=30)
            print("Status:", response.status_code)
            response.raise_for_status()
            _check_not_stopping(stop_event)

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
