"""Module 3 - Interactions. Every drag is followed by a state assertion."""
import allure
import pytest

from pages.interactions_page import DroppablePage, SortablePage

pytestmark = [pytest.mark.interactions, allure.feature("Interactions")]


def test_in01_drag_into_target(driver):
    page = DroppablePage(driver).load()
    assert page.target_text(page.SIMPLE_TARGET).strip().lower() == "drop here"
    page.drag_until_dropped(page.DRAGGABLE, page.SIMPLE_TARGET)
    assert "Dropped!" in page.target_text(page.SIMPLE_TARGET)


def test_in02_restricted_target_rejects_invalid(driver):
    page = DroppablePage(driver).load()
    page.open_accept_tab()
    page.drag_to(page.NOT_ACCEPTABLE, page.ACCEPT_TARGET)
    assert "Dropped!" not in page.target_text(page.ACCEPT_TARGET)


def test_in02b_restricted_target_accepts_valid(driver):
    page = DroppablePage(driver).load()
    page.open_accept_tab()
    page.drag_until_dropped(page.ACCEPTABLE, page.ACCEPT_TARGET)
    assert "Dropped!" in page.target_text(page.ACCEPT_TARGET)


def test_in03_release_outside_target(driver):
    page = DroppablePage(driver).load()
    before = page.position(page.DRAGGABLE)
    page.drag_by_offset(page.DRAGGABLE, 0, 250)    # away from target
    assert page.position(page.DRAGGABLE) != before          # the drag really happened
    assert "Dropped!" not in page.target_text(page.SIMPLE_TARGET)


def test_in04_reorder_sortable(driver):
    page = SortablePage(driver).load()
    before = page.order()
    page.drag_item(0, 2)
    assert page.wait_for_order_change(before), "list order never changed"
    after = page.order()
    assert sorted(after) == sorted(before)         # nothing lost or duplicated
    assert after.index(before[0]) > 0


def test_in05_last_to_first(driver):
    page = SortablePage(driver).load()
    before = page.order()
    page.drag_item(len(before) - 1, 0)
    assert page.wait_for_order_change(before), "list order never changed"
    assert page.order()[0] == before[-1]


def test_in06_element_new_position_verified(driver):
    page = DroppablePage(driver).load()
    before = page.position(page.DRAGGABLE)
    page.drag_by_offset(page.DRAGGABLE, 60, 40)
    assert page.position(page.DRAGGABLE) != before
