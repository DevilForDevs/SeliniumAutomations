
from bs4 import BeautifulSoup


def fetch(input_data):
    """
    Extract data from an HTML string using a schema.

    input_data:
        {
            "html": "<html>...</html>",
            "schema": {...}
        }

    Returns:
        Python dictionary
    """

    if "html" not in input_data:
        return {"error": "missing html"}

    if "schema" not in input_data:
        return {"error": "missing schema"}

    soup = BeautifulSoup(input_data["html"], "html.parser")

    return extract(soup, input_data["schema"])


def extract(soup, schema):

    result = {}

    # -------- GLOBALS --------

    if "globals" in schema:

        globals_result = {}

        for key, field_conf in schema["globals"].items():
            globals_result[key] = extract_field(soup, field_conf)

        result["globals"] = globals_result

    # -------- SECTIONS --------

    if "sections" in schema:

        sections_result = {}

        for section_conf in schema["sections"]:

            section_key = section_conf["key"]

            sections_result[section_key] = extract_sections(
                soup,
                section_conf,
                section_key
            )

        result["sections"] = sections_result

    return result


def extract_field(parent, conf):

    selector = conf.get("selector", "")

    target = parent.select_one(selector) if selector else parent

    if target is None:
        return ""

    attr = conf["attr"]

    if attr == "text":
        return target.get_text(" ", strip=True)

    return target.get(attr, "")


def extract_sections(parent, conf, section_key):

    debug = []
    result = {}

    selector = conf["selector"]
    section = parent.select_one(selector)

    if section is None:

        record_error(
            debug,
            section_key,
            selector,
            "section not found"
        )

        return {"_debug": debug}

    extract_section_fields(
        section, conf, section_key, result, debug
    )

    extract_item_list(
        section, conf, section_key, result, debug
    )

    if debug:
        result["_debug"] = debug

    return result


def extract_section_fields(section, conf, section_key, result, debug):

    if "fields" not in conf:
        return

    for key, field_conf in conf["fields"].items():

        selector = field_conf["selector"]
        value = extract_field(section, field_conf)

        if not value:
            record_error(
                debug,
                f"{section_key}.{key}",
                selector,
                "field not found"
            )

        result[key] = value


def extract_item_list(section, conf, section_key, result, debug):

    if "items" not in conf:
        return

    items_conf = conf["items"]

    item_selector = items_conf["selector"]
    fields_conf = items_conf["fields"]

    elements = section.select(item_selector)

    if not elements:

        record_error(
            debug,
            f"{section_key}.items",
            item_selector,
            "no items found"
        )

        return

    items_array = []

    for index, element in enumerate(elements):

        # if index == 2:
        #    print(element.prettify())

        items_array.append(
            extract_item_fields(
                element,
                fields_conf,
                f"{section_key}.items[{index}]",
                debug
            )
        )

    result["items"] = items_array


def extract_item_fields(item_element, fields_conf, path, debug):

    item_obj = {}

    for key, field_conf in fields_conf.items():

        selector = field_conf["selector"]
        value = extract_field(item_element, field_conf)

        if not value:
            record_error(
                debug,
                f"{path}.{key}",
                selector,
                "field not found"
            )

        item_obj[key] = value

    return item_obj


def record_error(debug, path, selector, reason):

    debug.append({
        "path": path,
        "selector": selector,
        "reason": reason
    })
