import os
import re
import time
import urllib.parse

from selenium import webdriver
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.firefox import GeckoDriverManager

from TOOLBOX import mixed_url  # Assumed correct

def list_firefox_profiles():
    base = os.path.expanduser(r'~\AppData\Roaming\Mozilla\Firefox\Profiles')
    if not os.path.isdir(base):
        raise FileNotFoundError(f"Firefox profiles folder not found: {base}")
    return [os.path.join(base, d) for d in os.listdir(base)
            if os.path.isdir(os.path.join(base, d))]

def select_firefox_profile():
    profiles = list_firefox_profiles()
    print("Found these Firefox profiles:")
    for idx, p in enumerate(profiles):
        print(f"  [{idx}] {p}")
    while True:
        choice = input("Enter the profile number to use: ").strip()
        if choice.isdigit() and 0 <= int(choice) < len(profiles):
            sel = profiles[int(choice)]
            print(f"→ Using profile: {sel}\n")
            return sel
        print("Invalid selection; try again.")

def scrapAllDriveLinks(profile_path: str):
    options = FirefoxOptions()
    options.profile = profile_path
    # options.add_argument("--headless")  # Uncomment if you want headless mode

    driver = webdriver.Firefox(
        service=Service(GeckoDriverManager().install()),
        options=options
    )

    try:
        driver.get("https://dribbble.com/search/mobile app")
        time.sleep(5)  # Allow initial load

        last_height = driver.execute_script("return document.documentElement.scrollHeight")
        collected_urls = set()

        while True:
            driver.execute_script("window.scrollTo(0, document.documentElement.scrollHeight);")
            time.sleep(3)

            elements = driver.find_elements(By.TAG_NAME, "ol")
            for e in elements:
                inner_html = e.get_attribute("innerHTML")
                urls = mixed_url(inner_html)
                for u in urls:
                    if "https://cdn.dribbble.com/userupload" in u:
                        if "still-" in u or "original-" in u:
                            clean_url = u.split('?', 1)[0]
                            if clean_url not in collected_urls:
                                print(clean_url)
                                collected_urls.add(clean_url)

            new_height = driver.execute_script("return document.documentElement.scrollHeight")
            if new_height == last_height:
                try:
                    load_more = WebDriverWait(driver, 5).until(
                        EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'Load more')]"))
                    )
                    print("Clicking Load More button...")
                    load_more.click()
                    time.sleep(3)
                except:
                    print("No Load More button found. Ending scroll.")
                    break
            else:
                last_height = new_height

    finally:
        driver.quit()

if __name__ == "__main__":
    profile = select_firefox_profile()
    scrapAllDriveLinks(profile)
