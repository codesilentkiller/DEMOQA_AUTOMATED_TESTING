"""Deliberate failure to demonstrate screenshot + report capture.
Run with:  pytest -m intentional_failure
"""
import pytest

from pages.practice_form_page import PracticeFormPage


@pytest.mark.intentional_failure
def test_demo_intentional_failure(driver):
    page = PracticeFormPage(driver).load()
    page.fill_form(first="Moses", last="Bangura", email="bad-email",
                   gender=1, mobile="0771234567")
    page.submit()
    # INTENTIONALLY WRONG: an invalid email should NOT be accepted
    assert page.is_submission_successful(), "Intentional failure for demo"
