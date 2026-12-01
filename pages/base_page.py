from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException

from config.config import DEFAULT_TIMEOUT


class BasePage:
    def __init__(self, driver):
        self.driver = driver

    def open(self, url):
        try:
            self.driver.get(url)
        except TimeoutException:
            self.driver.execute_script("window.stop();")
        self.remove_ads()

    def wait(self, timeout=DEFAULT_TIMEOUT):
        return WebDriverWait(self.driver, timeout)

    def find(self, locator):
        return self.wait().until(EC.presence_of_element_located(locator))

    def find_all(self, locator):
        self.wait().until(EC.presence_of_element_located(locator))
        return self.driver.find_elements(*locator)

    def visible(self, locator):
        return self.wait().until(EC.visibility_of_element_located(locator))

    def is_visible(self, locator, timeout=3) -> bool:
        try:
            self.wait(timeout).until(EC.visibility_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    def scroll_to(self, element):
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block:'center'});", element)

    def click(self, locator):
        el = self.find(locator)
        self.scroll_to(el)
        try:
            self.wait().until(EC.element_to_be_clickable(locator)).click()
        except Exception:
            self.driver.execute_script("arguments[0].click();", el)

    def js_click(self, locator):
        self.driver.execute_script("arguments[0].click();", self.find(locator))

    def type(self, locator, text):
        el = self.find(locator)
        el.clear()
        if text:
            el.send_keys(text)

    def text(self, locator) -> str:
        return self.find(locator).text

    def remove_ads(self):
        """DemoQA ads/footers intercept clicks; remove them."""
        self.driver.execute_script("""
            ['#fixedban','footer','.Advertisement-Container','iframe']
              .forEach(s => document.querySelectorAll(s).forEach(e => e.remove()));
        """)
