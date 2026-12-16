import json


with open("dribbble_raw.json", "r", encoding="utf-8") as file:
    loaded_data = json.load(file)
results=loaded_data["results"]  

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


with open("dribbble_raw.html", "w", encoding="utf-8") as file:
     file.write(html_content)