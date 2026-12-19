import os
import time
from selenium import webdriver
from selenium.webdriver.edge.service import Service as EdgeService
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.common.by import By
from webdriver_manager.microsoft import EdgeChromiumDriverManager


def scrapInstagramLinks():
    # Use or create a custom persistent Edge profile
    custom_profile = os.path.expanduser(r"~\AppData\Local\Microsoft\Edge\User Data\SeleniumProfile")
    os.makedirs(custom_profile, exist_ok=True)

    # Configure Edge options with persistent profile
    options = EdgeOptions()
    options.add_argument(f"--user-data-dir={custom_profile}")
    options.add_argument("--profile-directory=Default")

    # Launch Edge browser
    driver = webdriver.Edge(
        service=EdgeService(EdgeChromiumDriverManager().install()),
        options=options
    )

    try:
        # Open Instagram home
        driver.get("https://www.instagram.com/")
        print("🚀 Edge launched. Sign in to Instagram and visit any profile page you want to scrape.")
        input("🔐 After signing in and navigating to the profile, press Enter to start scraping: ")

        profile_url = driver.current_url
        print(f"🔗 Scraping started on: {profile_url}")

        # Give the grid a moment to load
        time.sleep(3)
        last_height = driver.execute_script("return document.body.scrollHeight")
        collected_links = set()

        while True:
            # Find all <a> tags whose href contains /p/, /tv/ or /reel/
            anchors = driver.find_elements(By.CSS_SELECTOR, "a[href*='/p/'], a[href*='/tv/'], a[href*='/reel/']")
            for a in anchors:
                href = a.get_attribute("href")
                if href not in collected_links:
                    collected_links.add(href)
                    print(href)

            # Scroll down
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(4)

            new_height = driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height:
                print("✅ No more scroll. Scraping finished.")
                break
            last_height = new_height

        # Save scraped links to a file
        output_file = "instagram_links.txt"
        with open(output_file, "w", encoding="utf-8") as f:
            for link in sorted(collected_links):
                f.write(link + "\n")
        print(f"💾 Saved {len(collected_links)} links to {output_file}")

    finally:
        driver.quit()
        print("🛑 Browser closed.")


if __name__ == "__main__":
    scrapInstagramLinks()
