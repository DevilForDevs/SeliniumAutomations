import json
import math
import re
import urllib
from urllib.request import urlopen


def txt2filename(txt):
    special_characters = ['@', '#', '$', '*', '&', '<', '>', '/', '\b', '|', '?', 'CON', ' PRN', ' AUX', ' NUL',
                          ' COM0',
                          ' COM1', ' COM2', ' COM3', ' COM4', ' COM5', ' COM6', ' COM7', ' COM8', ' COM9', ' LPT0',
                          ' LPT1', ' LPT2', ' LPT3', ' LPT4', ' LPT5', ' LPT6', ' LPT7', ' LPT8', 'LPT9', ':', '"', "'"]
    normal_string = str(txt)
    for sc in special_characters:
        normal_string = normal_string.replace(sc, "")

    return normal_string


def convert_size(size_bytes):
    if size_bytes == 0:
        return "0B"
    size_name = ("B", "KB", "MB", "GB", "TB", "PB", "EB", "ZB", "YB")
    i = int(math.floor(math.log(size_bytes, 1024)))
    p = math.pow(1024, i)
    s = round(size_bytes / p, 2)
    return "%s %s" % (s, size_name[i])


def seconds_to_dhms(total_seconds: int) -> str:
    seconds = total_seconds % 60
    total_minutes = total_seconds // 60
    total_hours = total_minutes // 60
    minutes = total_minutes % 60
    days = total_hours // 24
    hours = total_hours % 24
    if days == 0:
        if hours == 0:
            if minutes == 0:
                return f"{seconds} s"
            else:
                return f"{minutes} m{seconds} s."

        return f"{hours} h{minutes} m{seconds}s."
    else:
        return f"{days} d{hours} h{minutes} m{seconds} s"


def scrap_data(vid):
    url = "https://www.youtube.com/youtubei/v1/player?key=AIzaSyA8eiZmM1FaDVjRy-df2KTyQ_vz_yYM39w&prettyPrint=false"

    query = {"videoId": vid, 'params': "CgIQBg==",
             'playbackContext': {'contentPlaybackContext': {'html5Preference': 'HTML5_PREF_WANTS'}},
             'contentCheckOk': True, 'racyCheckOk': True}
    data = {'context': {'client': {'clientName': 'ANDROID', 'clientVersion': '17.31.35', 'androidSdkVersion': 30,
                                   'userAgent': 'com.google.android.youtube/17.31.35 (Linux; U; Android 11) gzip',
                                   'hl': 'en', 'timeZone': 'UTC', 'utcOffsetMinutes': 0}}}
    data.update(query)
    data2 = json.dumps(data).encode('utf8')
    print(data2)

    headers = {'X-YouTube-Client-Name': '5', 'X-YouTube-Client-Version': '17.33.2',
               'Origin': 'https://www.youtube.com',
               'User-Agent': 'com.google.android.youtube/17.31.35 (Linux; U; Android 11) gzip',
               'content-type': 'application/json'}
    request = urllib.request.Request(url, headers=headers, data=data2, method="POST")
    response = urlopen(request)
    js = json.loads(response.read())
    print(
        response.read()
    )
    return js


def regex_search(pattern: str, string: str, group: int):
    regex = re.compile(pattern)
    results = regex.search(string)
    if not results:
        return False

    return results.group(group)


def contents_of_double_quotes(text):
    urls = []
    dq = re.findall(r'"([^"]*)"', text)
    for item in dq:
        urls.append(item)
    return urls


def find_mp4_urls(text):
    dq = re.findall(r'"([^"]*)"', text)
    for item in dq:
        if "https://" in item:
            return item


def particular_type_urls_finder(text, ft):
    urls = []
    dq = re.findall(r'"([^"]*)"', text)
    for item in dq:
        if ft in item:
            urls.append(item)
    return urls


def mixed_url(text):
    urls = []
    dq = re.findall(r'"([^"]*)"', text)
    for item in dq:
        if "http" in item:
            urls.append(item)
    return urls


def m3u8f(text, filt):
    ul = []
    lines = str(text).split("\n")
    for i in lines:
        if filt in i:
            ul.append(i)
    return ul


def video_id(url: str) -> str:
    if regex_search(r"(?:v=|\/)([0-9A-Za-z_-]{11}).*", url, group=1):
        return regex_search(r"(?:v=|\/)([0-9A-Za-z_-]{11}).*", url, group=1)
    else:
        print("invalid url")

# sqlite_insert_query = """INSERT INTO Downloads
#                                               (video id, isComplete, title, folder)
#                                                VALUES
#                                               (1,'James','james@pynative.com','2019-03-17',8000)"""


def generateTagList(tag):
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Dribbble Tag Options</title>
        <style>
        body {
          font-family: Arial, sans-serif;
          padding: 20px;
          background: #f5f5f5;
        }
    
        drb-option {
          display: flex;
          justify-content: space-between;
          align-items: center;
          background: white;
          padding: 12px 16px;
          margin-bottom: 8px;
          border-radius: 6px;
          border: 1px solid #ddd;
          cursor: pointer;
        }
    
        drb-option:hover {
          background: #f0f0f0;
        }
    
        drb-option span {
          color: #777;
          font-size: 13px;
        }
      </style>
    </head>
    <body>
        <h2>Dribbble Tags</h2>
     """+tag+"""""
    </body>
    </html>
    """
    
    with open("dribbble_tags.html", "w", encoding="utf-8") as file:
        file.write(html_content)
    
    print("Saved: dribbble_tags.html")
    