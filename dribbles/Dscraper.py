import requests

from urllib.parse import quote
from htmlToJson import fetch
from shotDetail import extract_shot_details


QUERY = input("Enter Dribbble search term: ").strip()
FROM_PAGE = int(input("From page: "))
TO_PAGE = int(input("To page: "))

PER_PAGE = 36

URL = "https://dribbble.com/search/" + quote(QUERY, safe="")

session = requests.Session()

headers = {
    "Accept": "*/*",
    "Referer": URL,
    "X-Requested-With": "XMLHttpRequest",
    "X-Drb-Component": "drb-infinite-scroll",
}

session.headers.update(headers)


schema = {
    "sections": [
        {
            "key": "shots",
            "selector": "body",

            "items": {
                "selector": ".shot2-item",

                "fields": {
                    "id": {
                        "selector": "",
                        "attr": "data-id"
                    },
                    "title": {
                        "selector": "drb-shot-metadata",
                        "attr": "title"
                    },
                    "url": {
                        "selector": "a.js-shot-link",
                        "attr": "href"
                    },
                    "image": {
                        "selector": "drb-thumbnail img",
                        "attr": "data-src"
                    },
                    "thumbnail_alt": {
                        "selector": "drb-thumbnail img",
                        "attr": "alt"
                    },
                    "designer": {
                        "selector": ".shot2-item-details__user-name",
                        "attr": "text"
                    },
                    "designer_url": {
                        "selector": ".shot2-item-details__user-container a[rel='contact']",
                        "attr": "href"
                    },
                    "designer_id": {
                        "selector": ".shot2-item-details__user-container a[data-search-profile-clicked]",
                        "attr": "data-search-profile-clicked"
                    },
                    "likes": {
                        "selector": "[data-shot-like-count]",
                        "attr": "text"
                    },
                    "views": {
                        "selector": ".shot2-item-stats__item:last-child",
                        "attr": "text"
                    }
                }
            }
        }
    ]
}


def extract_page(page):

    print(f"\nExtracting page {page}/{TO_PAGE}")

    params = {
        "page": page,
        "perPage": PER_PAGE
    }

    response = session.get(
        URL,
        params=params,
        timeout=30
    )

    print("Status:", response.status_code)

    response.raise_for_status()

    page_data = response.json()

    results = page_data.get("results", "")

    if not results:
        print("No more results found.")
        return

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Dribbble Search Results</title>
    </head>
    <body>
        {results}
    </body>
    </html>
    """

    extracted = fetch({
        "html": html_content,
        "schema": schema
    })

    shots = extracted["sections"]["shots"]["items"]
    for index, shot in enumerate(shots, start=1):
       print(f"\n[{index}/{len(shots)}] Shot: {shot['title']}")
       extract_shot_details(shot, page, session)
    
# Start extraction
if QUERY and FROM_PAGE > 0 and TO_PAGE >= FROM_PAGE:

    for page in range(FROM_PAGE, TO_PAGE + 1):
        extract_page(page)

else:
    print("Invalid query or page range.")
