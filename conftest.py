import pytest

from utilities.driver_factory import create_driver
from utilities.screenshot_manager import capture_failure


def pytest_addoption(parser):
    parser.addoption("--browser", default="chrome", help="chrome | firefox")
    parser.addoption("--headless", action="store_true", help="run headless")


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)


@pytest.fixture
def driver(request):
    drv = create_driver(request.config.getoption("--browser"),
                        request.config.getoption("--headless"))
    yield drv
    rep = getattr(request.node, "rep_call", None)
    if rep is not None and rep.failed:
        capture_failure(drv, request.node.name.replace("/", "_")
                        .replace("[", "_").replace("]", ""))
    drv.quit()
