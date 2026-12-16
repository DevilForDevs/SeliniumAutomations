import time
from selenium import webdriver
from selenium.webdriver.firefox.options import Options

options = Options()

driver = webdriver.Firefox(options=options)

driver.get("https://www.google.com")

print("Firefox is running. Close Firefox or press Ctrl+C to exit.")

try:
    while True:
        if not driver.window_handles:
            break
        time.sleep(1)

except KeyboardInterrupt:
    print("Program terminated.")

finally:
    try:
        driver.quit()
    except Exception:
        pass

print("Firefox session ended.")