import os

if __package__ and "." in __package__:
    from ..endpoints.config import OUTPUT_DIR
    from ..seasonsExtractor import parse_show_url
else:
    from endpoints.config import OUTPUT_DIR
    from seasonsExtractor import parse_show_url


def season_output_dir(show_url, season_number):
    show_name, show_id = parse_show_url(show_url)
    return os.path.join(
        OUTPUT_DIR, f"{show_name}_{show_id}", f"Season_{season_number}"
    )


def episode_output_path(title, output_dir=OUTPUT_DIR):
    return os.path.join(output_dir, title + ".ts")


def txt2filename(txt):
    special_characters = [
        "@",
        "#",
        "$",
        "*",
        "&",
        "<",
        ">",
        "/",
        "\b",
        "|",
        "?",
        "CON",
        " PRN",
        " AUX",
        " NUL",
        " COM0",
        " COM1",
        " COM2",
        " COM3",
        " COM4",
        " COM5",
        " COM6",
        " COM7",
        " COM8",
        " COM9",
        " LPT0",
        " LPT1",
        " LPT2",
        " LPT3",
        " LPT4",
        " LPT5",
        " LPT6",
        " LPT7",
        " LPT8",
        "LPT9",
        ":",
        '"',
        "'",
    ]
    normal_string = str(txt)
    for special_character in special_characters:
        normal_string = normal_string.replace(special_character, "")

    return normal_string
