# Selenium Automations

A collection of Python desktop, browser-automation, scraping, and media-downloader utilities. The repository currently includes tools for browsing HAR network captures, scraping Dribbble and Instagram, working with Hotstar APIs and HLS streams, and opening browser sessions.

## Features

### HAR viewer

- Open `.har` files in a Tkinter desktop interface.
- Filter captured requests by URL prefix.
- Hide common tracking and advertising domains.
- Inspect request and response details.
- Replay a selected request.
- Copy request or response JSON to the clipboard.
- Redact sensitive headers in the replay status view.

Run with:

```powershell
python HarRunner.py
```

or:

```powershell
python TOOLBOX.py
```

### Dribbble tools

- Search Dribbble across a requested page range.
- Extract shot metadata, shot IDs, designer information, likes, views, thumbnails, and media URLs.
- Download original images and videos into `dribblesDownload/`.
- Skip files that have already been downloaded.
- Scrape visible CDN media URLs while scrolling with a Firefox browser profile.
- Open a Firefox Selenium session for manual browsing.

Main scripts:

```text
dribbles/Dscraper.py
dribbles/shotDetail.py
dribbles/driblle.py
dribbles/edgebased.py
dribbles/defaultProfile.py
```

Run the API-based Dribbble downloader from the repository root:

```powershell
python dribbles/Dscraper.py
```

### Instagram

- Open Microsoft Edge with a persistent Selenium profile.
- Let the user sign in manually.
- Scrape post, reel, and TV links by scrolling through a profile.
- Save discovered links to `instagram_links.txt`.

Run with:

```powershell
python instagram/instagram_automate.py
```

### Hotstar

- Query Hotstar internal API endpoints and save formatted JSON responses.
- Extract seasons and paginated episode lists.
- Resolve playable HLS stream URLs.
- Download HLS segments concurrently through a Tkinter GUI.
- Skip already-downloaded episodes.
- Save episode streams as `.ts` files.

Main scripts:

```text
hotstar/hotstar.py
hotstar/hotstarsteamigfetcher.py
hotstar/seasonsExtractor.py
hotstar/hoststarepisodescrapper.py
hotstar/hotstarepidosdescontinuationHandler.py
hotstar/HotStarDownloader.py
```

Run the episode downloader:

```powershell
python hotstar/HotStarDownloader.py
```

![Hotstar episode downloader](screenshots/hotstardownloder.png)
Token is required. To get token follow image below
![Hotstar token guide](screenshots/tokenguide.png)

The downloader remains launched from this script. Endpoint logic, GUI widgets,
and shared path helpers are grouped under `hotstar/endpoints/`, `hotstar/widgets/`,
and `hotstar/utils/`.

Enter a Hotstar show URL such as `https://www.hotstar.com/in/shows/ramayana-dharma-gatha/1271714650`, provide a season number, and choose **Load episodes**. The downloader extracts the show slug and ID from the URL, then loads that season's episodes. Select an episode and choose **Play selected episode** to open its stream URL. MPD streams launch in VLC (which must be installed or available on `PATH`); other stream URLs open in the default browser. It also expects:

- `hotstar_token.txt` containing the authenticated user token.

Downloaded files are written under `episodes/<show-slug>_<show-id>/Season_<number>/` in the repository root, keeping each show's seasons separate.

### HTML extraction

`htmlToJson.py` provides a reusable BeautifulSoup-based extractor. It accepts HTML and a selector schema, then returns globals and nested section/item fields as a Python dictionary, including selector debug details for missing fields.

### Shared utilities

`TOOLBOX.py` also contains filename cleanup, byte-size formatting, duration formatting, URL and regex helpers, YouTube player API request code, and HTML tag generation helpers.

## Requirements

- Windows
- Python 3
- Internet access
- Microsoft Edge or Mozilla Firefox for Selenium scripts

Typical Python dependencies used by the repository:

```text
beautifulsoup4
m3u8
requests
selenium
webdriver-manager
```

Install the dependencies into a virtual environment:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install beautifulsoup4 m3u8 requests selenium webdriver-manager
```

## Authentication and configuration

Some scripts contain hardcoded IDs or blank `USER_TOKEN` values that must be replaced with values obtained from the relevant website's developer tools. Treat cookies and user tokens as secrets:

- Do not commit authentication tokens.
- Do not publish captured HAR files containing private headers or cookies.
- Recreate or redact sensitive data before sharing JSON or logs.

Website APIs and page structures can change, so the dedicated extraction scripts may require selectors or endpoint parameters to be updated over time.

## Outputs

Common generated files and directories include:

```text
dribblesDownload/       Dribbble image and video downloads
dribbble_tags.html      Generated Dribbble tag options page
instagram_links.txt     Links collected from Instagram
episodes/               Downloaded Hotstar episode streams
hotstar_response*.json  Saved Hotstar API responses
eipisodedetail.json     Saved episode details
Episodes Season 2.json  Extracted episode list
```

## Responsible use

Use these tools only with accounts and content you are authorized to access. Respect website terms, rate limits, robots policies, local laws, copyright, and service availability.
