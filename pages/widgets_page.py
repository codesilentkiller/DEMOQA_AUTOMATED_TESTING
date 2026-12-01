from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

from config.config import (AUTOCOMPLETE_URL, PROGRESS_URL, PROGRESS_TIMEOUT,
                           SLIDER_URL)
from pages.base_page import BasePage


class ProgressBarPage(BasePage):
    START_STOP = (By.ID, "startStopButton")
    RESET = (By.ID, "resetButton")
    BAR = (By.CSS_SELECTOR, "#progressBar div[role='progressbar']")

    def load(self):
        self.open(PROGRESS_URL)
        return self

    def value(self) -> int:
        return int(self.find(self.BAR).get_attribute("aria-valuenow") or 0)

    def start_button_label(self) -> str:
        return self.find(self.START_STOP).text

    def click_start_stop(self):
        self.click(self.START_STOP)

    def click_reset(self):
        self.click(self.RESET)

    def wait_until_value_above(self, n, timeout=10):
        self.wait(timeout).until(lambda d: self.value() > n)

    def wait_until_complete(self):
        self.wait(PROGRESS_TIMEOUT).until(lambda d: self.value() == 100)

    def wait_until_reset(self):
        self.wait(10).until(lambda d: self.value() == 0)


class SliderPage(BasePage):
    SLIDER = (By.CSS_SELECTOR, "input[type='range']")
    VALUE = (By.ID, "sliderValue")

    def load(self):
        self.open(SLIDER_URL)
        return self

    def min_value(self) -> int:
        return int(self.find(self.SLIDER).get_attribute("min"))

    def max_value(self) -> int:
        return int(self.find(self.SLIDER).get_attribute("max"))

    def current(self) -> int:
        return int(self.find(self.SLIDER).get_attribute("value"))

    def displayed_value(self) -> str:
        return self.find(self.VALUE).get_attribute("value")

    def move_to_min(self):
        el = self.find(self.SLIDER)
        self.scroll_to(el)
        el.send_keys(Keys.HOME)

    def move_to_max(self):
        el = self.find(self.SLIDER)
        self.scroll_to(el)
        el.send_keys(Keys.END)


class AutoCompletePage(BasePage):
    MULTI_INPUT = (By.ID, "autoCompleteMultipleInput")
    OPTIONS = (By.CSS_SELECTOR, ".auto-complete__option")
    SELECTED = (By.CSS_SELECTOR, ".auto-complete__multi-value__label")

    def load(self):
        self.open(AUTOCOMPLETE_URL)
        return self

    def type_text(self, text):
        self.find(self.MULTI_INPUT).send_keys(text)

    def suggestions(self) -> list[str]:
        if not self.is_visible(self.OPTIONS, timeout=3):
            return []
        return [o.text for o in self.driver.find_elements(*self.OPTIONS)]

    def choose_suggestion(self, name):
        self.type_text(name)
        self.wait().until(lambda d: name in self.suggestions())
        for o in self.driver.find_elements(*self.OPTIONS):
            if o.text == name:
                o.click()
                return

    def selected_values(self) -> list[str]:
        return [e.text for e in self.driver.find_elements(*self.SELECTED)]
