# DemoQA Automation Framework
Python + Selenium 4 + pytest + Allure | Page Object Model | data-driven (CSV)

## Setup
    python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
    pip install -r requirements.txt

## Run
    pytest                                   # all modules
    pytest tests/test_practice_form.py       # one module
    pytest --browser firefox                 # cross-browser
    pytest --headless                        # no UI
    pytest -m intentional_failure            # demo failure + screenshot

## Reports
    reports/report.html                      # self-contained HTML report
    allure serve reports/allure-results      # Allure dashboard (needs Allure CLI)
    screenshots/                             # auto-captured on failure

## Notes
- Explicit waits only (no time.sleep).
- Assertions live in tests/, page objects expose actions and state only.
- DemoQA does not specify max name length; boundary tests document observed behaviour.
