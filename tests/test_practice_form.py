"""Module 1 - Practice Form.
Techniques: equivalence partitioning, boundary value analysis, negative
testing, data-driven testing, robustness testing.
Assertions live here, not in the page objects.
"""
import allure
import pytest

from pages.practice_form_page import PracticeFormPage
from utilities.data_reader import read_csv

pytestmark = [pytest.mark.practice_form, allure.feature("Practice Form")]

VALID = dict(first="Moses", last="Bangura", email="moses@gmail.com",
             gender=1, mobile="0771234567")


@pytest.fixture
def form(driver):
    return PracticeFormPage(driver).load()


def test_pf01_valid_submission(form):
    """PF-01 | Equivalence partitioning (valid class)."""
    form.fill_form(**VALID)
    form.submit()
    assert form.is_submission_successful()
    result = form.result_table()
    assert result["Student Name"] == "Moses Bangura"
    assert result["Student Email"] == "moses@gmail.com"
    assert result["Mobile"] == "0771234567"


def test_pf02_all_required_fields_empty(form):
    """PF-02 | Negative test."""
    form.submit()
    assert not form.is_submission_successful()
    assert not form.is_field_valid(form.FIRST)
    assert not form.is_field_valid(form.LAST)
    assert not form.is_field_valid(form.MOBILE)


@pytest.mark.parametrize("bad_email", ["moses.gmail.com", "moses@", "mosesgmail.com"])
def test_pf03_invalid_email(form, bad_email):
    """PF-03 | Equivalence partitioning (invalid class)."""
    form.fill_form(**{**VALID, "email": bad_email})
    form.submit()
    assert not form.is_field_valid(form.EMAIL)
    assert not form.is_submission_successful()


# PF-04 / PF-06 | Boundary value + robustness testing on name fields.
# Expected behaviour for long/special/unicode input is not specified by DemoQA,
# so we assert the application stays stable, accepts and echoes the value.
NAME_CASES = [
    pytest.param("A", id="one_char"),
    pytest.param("A" * 50, id="50_chars"),
    pytest.param("A" * 255, id="255_chars"),
    pytest.param("O'Brien-Smith", id="special_chars"),
    pytest.param("<b>x</b>&\"'", id="html_chars"),
    pytest.param("Zoë Ñandú 李雷", id="unicode"),
]


@pytest.mark.parametrize("name", NAME_CASES)
def test_pf04_pf06_name_boundaries(form, name):
    form.fill_form(**{**VALID, "first": name, "last": name})
    form.submit()
    assert form.is_submission_successful(), f"Form rejected input of length {len(name)}"
    echoed = form.result_table()["Student Name"]
    allure.attach(echoed[:300], name="Echoed student name",
                  attachment_type=allure.attachment_type.TEXT)
    assert echoed == f"{name} {name}"


def test_pf04_empty_name_boundary(form):
    """Lower boundary: empty first name must be rejected."""
    form.fill_form(**{**VALID, "first": ""})
    form.submit()
    assert not form.is_field_valid(form.FIRST)
    assert not form.is_submission_successful()


def test_pf05_valid_file_upload(form, tmp_path):
    """PF-05 | File upload shows correct filename."""
    f = tmp_path / "sample_upload.txt"
    f.write_text("selenium upload test")
    form.fill_form(**VALID)
    form.upload_file(f)
    form.submit()
    assert form.is_submission_successful()
    assert form.result_table()["Picture"] == "sample_upload.txt"


@pytest.mark.parametrize("hobby,subject,address", [
    (None, None, None),
    (1, None, None),
    (None, "Maths", None),
    (None, None, "12 Siaka Stevens St, Freetown"),
    (2, "English", "Freetown"),
], ids=["none", "hobby", "subject", "address", "all"])
def test_pf07_optional_field_combinations(form, hobby, subject, address):
    """PF-07 | Optional fields never block a valid submission."""
    form.fill_form(**VALID)
    if hobby:
        form.select_hobby(hobby)
    if subject:
        form.add_subject(subject)
    if address:
        form.fill_address(address)
    form.submit()
    assert form.is_submission_successful()
    result = form.result_table()
    if address:
        assert result["Address"] == address
    if subject:
        assert subject in result["Subjects"]


# PF-08 | Data-driven: every CSV row is its own PASS/FAIL result.
@pytest.mark.parametrize("row", read_csv("practice_form_data.csv"),
                         ids=lambda r: r["case_id"])
def test_pf08_data_driven(form, row):
    form.fill_form(first=row["first_name"], last=row["last_name"],
                   email=row["email"], gender=int(row["gender"]),
                   mobile=row["mobile"])
    form.submit()
    actual = "success" if form.is_submission_successful() else "invalid"
    assert actual == row["expected"], (
        f"{row['case_id']}: expected {row['expected']}, got {actual}")
