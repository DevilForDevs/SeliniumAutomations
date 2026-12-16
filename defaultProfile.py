
import os

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options as FirefoxOptions


def scrapInstagramLinks():
    # Persistent Firefox profile
    custom_profile = os.path.expanduser(
        r"~\AppData\Local\FirefoxSeleniumProfile"
    )
    os.makedirs(custom_profile, exist_ok=True)

    options = FirefoxOptions()
    options.add_argument("-profile")
    options.add_argument(custom_profile)

    driver = webdriver.Firefox(options=options)
    driver.get("https://xhamster46.desi/videos/habas-ki-pyasi-paroshan-ne-ek-ladke-ko-aur-uski-stepmummy-ko-fas-xhveKGY")
    element = driver.find_element(
        By.CSS_SELECTOR,
        ".controls__main-action.comments-control"
    )

    driver.execute_script(
        "arguments[0].scrollIntoView({block: 'center'});",
        element
    )

    element.click()







if __name__ == "__main__":
    scrapInstagramLinks()
