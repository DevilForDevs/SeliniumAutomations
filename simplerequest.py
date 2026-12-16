import json

from htmlToJson import fetch

import requests


URL = "https://dribbble.com/search/datavisualization"



session = requests.Session()



params = {
    "page":1,
    "perPage": 36
}

headers = {
    "Accept": "*/*",
    "Referer": URL,
    "X-Requested-With": "XMLHttpRequest",
    "X-Drb-Component": "drb-infinite-scroll",

}

response = session.get(
    URL,
    params=params,
    headers=headers
)

print("Status:", response.status_code)
print("Content-Type:", response.headers.get("Content-Type"))

response.raise_for_status()

data = response.json()

with open("dribbble_raw.json", "w", encoding="utf-8") as file:
    json.dump(data, file, indent=4, ensure_ascii=False)

results = data["results"]

html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Dribbble Tag Options</title>
    </head>
    <body>
        <h2>Dribbble Tags</h2>
     """+results+"""""
    </body>
    </html>
    """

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

data = fetch({
    "html":html_content,
    "schema": schema
})

shots=data["sections"]["shots"]["items"]
for shot in shots:
    print(shot["url"])


