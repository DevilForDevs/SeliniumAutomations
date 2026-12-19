import json
import requests

URL = "https://www.hotstar.com/api/internal/bff/v2/pages/978/spaces/12545/widgets/90986/widgets/168?content_id=693&page_enum=detail&season_content_id=694&season_id=694&wti_name=EpisodeNavigation"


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


def main():
    with requests.Session() as session:
        session.headers.update(HEADERS)

        try:
            response = session.get(
                URL,
            )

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
            output_file = "hotstar_seasonBrowse.json"

            with open(output_file, "w", encoding="utf-8") as file:
                json.dump(data, file, indent=4, ensure_ascii=False)

        except requests.exceptions.JSONDecodeError:
            print("\nResponse is not valid JSON.")
            print("First 3000 characters:")
            print(response.text[:3000])

        except requests.exceptions.HTTPError as error:
            print("\nHTTP error:", error)
            print(response.text)

        except requests.exceptions.RequestException as error:
            print("\nRequest failed:", error)


if __name__ == "__main__":
    main()
