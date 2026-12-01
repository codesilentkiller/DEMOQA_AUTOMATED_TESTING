from datetime import datetime
from pathlib import Path

import allure

SHOT_DIR = Path(__file__).resolve().parent.parent / "screenshots"


def capture_failure(driver, test_name: str) -> Path:
    SHOT_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = SHOT_DIR / f"{test_name}_{stamp}.png"
    driver.save_screenshot(str(path))
    allure.attach.file(str(path), name="Failure screenshot",
                       attachment_type=allure.attachment_type.PNG)
    return path
