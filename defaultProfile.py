
import os
import time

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

    try:
        driver.get("https://xhamster46.desi/")

        print("🚀 Firefox launched.")
        print("Sign in to Instagram and navigate to a profile.")

        input("🔐 Press Enter to start scraping: ")

        profile_url = driver.current_url
        print(f"🔗 Scraping started on: {profile_url}")

        time.sleep(3)

        last_height = driver.execute_script(
            "return document.body.scrollHeight"
        )

        collected_links = set()

        while True:
            anchors = driver.find_elements(
                By.CSS_SELECTOR,
                "a[href*='/p/'], a[href*='/tv/'], a[href*='/reel/']"
            )

            for anchor in anchors:
                href = anchor.get_attribute("href")
                if href:
                    collected_links.add(href)
                    print(href)

            driver.execute_script(
                "window.scrollTo(0, document.body.scrollHeight);"
            )

            time.sleep(4)

            new_height = driver.execute_script(
                "return document.body.scrollHeight"
            )

            if new_height == last_height:
                print("✅ No more scrolling. Scraping finished.")
                break

            last_height = new_height

        output_file = "instagram_links.txt"

        with open(output_file, "w", encoding="utf-8") as file:
            for link in sorted(collected_links):
                file.write(link + "\n")

        print(
            f"💾 Saved {len(collected_links)} links to {output_file}"
        )

    finally:
        driver.quit()
        print("🛑 Firefox closed.")


if __name__ == "__main__":
    scrapInstagramLinks()
