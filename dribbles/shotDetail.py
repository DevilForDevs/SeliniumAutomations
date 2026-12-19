import os
import re
import requests
from urllib.parse import urlsplit, urlunsplit

from urllib.parse import urlparse, unquote
from htmlToJson import fetch


def extract_shot_details(shotItem, pageNo,session):
    url = "https://dribbble.com" + shotItem["url"]

    headers = {
        "Accept": "text/html, */*; q=0.01",
        "Referer": url,
        "Sec-CH-UA": '"Chromium";v="158", "Not.A/Brand";v="24", "Google Chrome";v="158"',
        "Sec-CH-UA-Mobile": "?0",
        "Sec-CH-UA-Platform": '"Windows"',
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36",
        "X-Alt-Referer": "https://dribbble.com/",
        "X-Requested-With": "XMLHttpRequest"
    }

    response = session.get(url, headers=headers, timeout=30)

    if response.status_code != 200:
        print("Request failed:", response.status_code)
        return None

    schema = {
        "sections": [
            {
                "key": "content_blocks",
                "selector": "body",
                "items": {
                    "selector": ".content-block-container",
                    "fields": {
                        "video_url": {
                            "selector": "video",
                            "attr": "src"
                        },
                        "image_url": {
                            "selector": "a[data-photoswipe-image]",
                            "attr": "href"
                        }
                    }
                }
            }
        ]
    }

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Dribbble Shot Details</title>
    </head>
    <body>
        {response.text}
    </body>
    </html>
    """

    urlsToDownload = []

    try:
        data = fetch({
            "html": html_content,
            "schema": schema
        })

        items = data["sections"]["content_blocks"]["items"]
        for item in items:
            for key in ("video_url", "image_url"):
                media_url = item.get(key)

                if media_url and media_url.startswith(("http://", "https://")):
                    clean_url = urlunsplit(urlsplit(media_url)._replace(query=""))
                    urlsToDownload.append(clean_url)

    except Exception as e:
        print("Extraction Error:", e)
        return None

    if not urlsToDownload:
        print("No media URLs found.")
        return []

    # All downloads go into this folder
    download_dir = "dribblesDownload"
    os.makedirs(download_dir, exist_ok=True)

    # Page number prefix
    page_prefix = f"page({pageNo}) shotId({shotItem["id"]})"

    # Safe Windows filename
    title = re.sub(
        r'[<>:"/\\|?*]',
        "_",
        shotItem["title"]
    ).strip(" .")

    # Download all media into the same folder
    for index, media_url in enumerate(urlsToDownload, start=1):

        original_filename = unquote(
            os.path.basename(urlparse(media_url).path)
        )

        if not original_filename:
            original_filename = f"media_{index}"

        # Include page number and shot title to reduce filename collisions
        filename = f"{page_prefix} {title} {original_filename}"

        filepath = os.path.join(download_dir, filename)

        # Skip existing files
        if os.path.exists(filepath):
            print("Already exists:", filepath)
            continue

        try:
            print("Downloading:", filename)

            with session.get(
                media_url,
                stream=True,
                timeout=60
            ) as media_response:

                media_response.raise_for_status()

                with open(filepath, "wb") as file:
                    for chunk in media_response.iter_content(
                        chunk_size=1024 * 64
                    ):
                        if chunk:
                            file.write(chunk)

        except Exception as e:
            print("Download Error:", e)

            if os.path.exists(filepath):
                os.remove(filepath)

    return urlsToDownload