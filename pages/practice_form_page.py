from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

from config.config import FORM_URL
from pages.base_page import BasePage


class PracticeFormPage(BasePage):
    FIRST = (By.ID, "firstName")
    LAST = (By.ID, "lastName")
    EMAIL = (By.ID, "userEmail")
    MOBILE = (By.ID, "userNumber")
    SUBJECTS = (By.ID, "subjectsInput")
    UPLOAD = (By.ID, "uploadPicture")
    ADDRESS = (By.ID, "currentAddress")
    SUBMIT = (By.ID, "submit")
    MODAL_TITLE = (By.ID, "example-modal-sizes-title-lg")
    MODAL_ROWS = (By.CSS_SELECTOR, ".modal-body tbody tr")
    CLOSE_MODAL = (By.ID, "closeLargeModal")

    def load(self):
        self.open(FORM_URL)
        return self

    # ---- actions (no assertions here) ----
    def fill_names(self, first, last):
        self.type(self.FIRST, first)
        self.type(self.LAST, last)

    def fill_email(self, email):
        self.type(self.EMAIL, email)

    def select_gender(self, index=1):
        self.js_click((By.CSS_SELECTOR, f"label[for='gender-radio-{index}']"))

    def fill_mobile(self, number):
        self.type(self.MOBILE, number)

    def select_hobby(self, index):
        self.js_click((By.CSS_SELECTOR, f"label[for='hobbies-checkbox-{index}']"))

    def add_subject(self, subject):
        self.type(self.SUBJECTS, subject)
        self.find(self.SUBJECTS).send_keys(Keys.ENTER)

    def upload_file(self, path):
        self.find(self.UPLOAD).send_keys(str(path))

    def fill_address(self, text):
        self.type(self.ADDRESS, text)

    def fill_form(self, first="", last="", email="", gender=1, mobile=""):
        self.fill_names(first, last)
        self.fill_email(email)
        if gender:
            self.select_gender(gender)
        self.fill_mobile(mobile)

    def submit(self):
        self.js_click(self.SUBMIT)

    # ---- observable state ----
    def is_submission_successful(self, timeout=3) -> bool:
        return self.is_visible(self.MODAL_TITLE, timeout)

    def result_table(self) -> dict:
        rows = self.find_all(self.MODAL_ROWS)
        out = {}
        for r in rows:
            cells = r.find_elements(By.TAG_NAME, "td")
            if len(cells) == 2:
                out[cells[0].text] = cells[1].text
        return out

    def is_field_valid(self, locator) -> bool:
        return self.driver.execute_script(
            "return arguments[0].checkValidity();", self.find(locator))
