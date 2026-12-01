import os
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.safari.options import Options as SafariOptions


def create_driver(browser: str = "chrome", headless: bool = False):
    browser = browser.lower()
    if browser == "chrome":
        opts = ChromeOptions()
        opts.page_load_strategy = "eager"      # don't wait for ads/trackers
        if headless:
            opts.add_argument("--headless=new")
        opts.add_argument("--window-size=1920,1080")
        opts.add_argument("--disable-notifications")
        local_driver = Path(__file__).resolve().parent.parent / "drivers" / "chromedriver"
        chrome_app = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
        if local_driver.exists() and os.path.exists(chrome_app):
            opts.binary_location = chrome_app
            driver = webdriver.Chrome(service=ChromeService(str(local_driver)), options=opts)
        else:
            driver = webdriver.Chrome(options=opts)
    elif browser == "firefox":
        opts = FirefoxOptions()
        opts.page_load_strategy = "eager"
        if headless:
            opts.add_argument("-headless")
        driver = webdriver.Firefox(options=opts)
        driver.set_window_size(1920, 1080)
    elif browser == "safari":
        opts = SafariOptions()
        driver = webdriver.Safari(options=opts)
        driver.set_window_size(1440, 900)
    else:
        raise ValueError(f"Unsupported browser: {browser}")
    driver.implicitly_wait(0)
    driver.set_page_load_timeout(45)
    return driver
