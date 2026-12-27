import os
import csv
import pytest

from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options


os.makedirs("screenshots", exist_ok=True)
os.makedirs("reports", exist_ok=True)


@pytest.fixture
def driver():

    options = Options()

    # Set HEADLESS=false to see browser execution
    if os.getenv("HEADLESS", "true").lower() == "true":
        options.add_argument("--headless=new")

    options.add_argument("--window-size=1366,768")
    options.add_argument("--disable-notifications")

    browser = webdriver.Chrome(options=options)

    yield browser

    browser.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):

    outcome = yield
    report = outcome.get_result()

    if report.when == "call":

        result = "PASS" if report.passed else "FAIL"

        screenshot = ""

        if report.failed:
            driver = item.funcargs.get("driver")

            if driver:
                screenshot = (
                    f"screenshots/{item.name}.png"
                )

                driver.save_screenshot(screenshot)

        file_exists = os.path.exists(
            "reports/test-results.csv"
        )

        with open(
            "reports/test-results.csv",
            "a",
            newline=""
        ) as file:

            writer = csv.writer(file)

            if not file_exists:
                writer.writerow([
                    "Test Case",
                    "Result",
                    "Duration",
                    "Screenshot",
                    "Date"
                ])

            writer.writerow([
                item.name,
                result,
                round(report.duration, 2),
                screenshot,
                datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            ])