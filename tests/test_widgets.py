"""Module 2 - Widgets. Techniques: state transition testing, explicit waits."""
import allure
import pytest

from pages.widgets_page import AutoCompletePage, ProgressBarPage, SliderPage

pytestmark = [pytest.mark.widgets, allure.feature("Widgets")]


def test_wg01_progress_starts(driver):
    page = ProgressBarPage(driver).load()
    assert page.value() == 0                       # state: idle
    page.click_start_stop()
    page.wait_until_value_above(0)                 # state: running
    assert page.value() > 0
    assert page.start_button_label() == "Stop"     # button changed state


def test_wg02_progress_reaches_100(driver):
    page = ProgressBarPage(driver).load()
    page.click_start_stop()
    page.wait_until_complete()                     # explicit wait, no sleep
    assert page.value() == 100


def test_wg03_reset_after_completion(driver):
    """Full state transition: idle -> running -> complete -> reset."""
    page = ProgressBarPage(driver).load()
    assert page.value() == 0
    page.click_start_stop()
    page.wait_until_value_above(0)
    page.wait_until_complete()
    page.click_reset()
    page.wait_until_reset()
    assert page.value() == 0


def test_wg04_slider_minimum(driver):
    page = SliderPage(driver).load()
    page.move_to_min()
    assert page.current() == page.min_value()
    assert page.displayed_value() == str(page.min_value())


def test_wg05_slider_maximum(driver):
    page = SliderPage(driver).load()
    page.move_to_max()
    assert page.current() == page.max_value()
    assert page.displayed_value() == str(page.max_value())


def test_wg06_autocomplete_select_suggestion(driver):
    page = AutoCompletePage(driver).load()
    page.choose_suggestion("Red")
    assert page.selected_values() == ["Red"]


def test_wg07_autocomplete_no_match(driver):
    page = AutoCompletePage(driver).load()
    page.type_text("zzzzqx")
    assert page.suggestions() == []
    assert page.selected_values() == []
