import os
import pytest

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException


BASE_URL = "https://parabank.parasoft.com/parabank/index.htm"

USERNAME = os.getenv("PARABANK_USERNAME", "john")
PASSWORD = os.getenv("PARABANK_PASSWORD", "demo")

WAIT_TIME = 15


def wait_for(driver, locator):

    return WebDriverWait(
        driver, WAIT_TIME
    ).until(
        EC.visibility_of_element_located(locator)
    )


def open_website(driver):

    driver.get(BASE_URL)

    wait_for(
        driver,
        (By.NAME, "username")
    )


def login(driver):

    open_website(driver)

    driver.find_element(
        By.NAME, "username"
    ).send_keys(USERNAME)

    driver.find_element(
        By.NAME, "password"
    ).send_keys(PASSWORD)

    driver.find_element(
        By.XPATH,
        "//input[@value='Log In']"
    ).click()

    wait_for(
        driver,
        (By.LINK_TEXT, "Accounts Overview")
    )


# --------------------------------
# TC01: Website Availability Test
# --------------------------------

@pytest.mark.functional
def test_website_availability(driver):

    open_website(driver)

    assert "ParaBank" in driver.title

    assert driver.find_element(
        By.NAME, "username"
    ).is_displayed()

    print("TC01: Website is accessible")


# --------------------------------
# TC02: Valid Login Test
# --------------------------------

@pytest.mark.functional
def test_valid_login(driver):

    login(driver)

    assert "overview.htm" in driver.current_url

    print("TC02: Valid login successful")


# --------------------------------
# TC03: Invalid Login Test
# --------------------------------

@pytest.mark.functional
def test_invalid_login(driver):

    open_website(driver)

    driver.find_element(
        By.NAME, "username"
    ).send_keys("invalid_user_12345")

    driver.find_element(
        By.NAME, "password"
    ).send_keys("wrong_password_12345")

    driver.find_element(
        By.XPATH,
        "//input[@value='Log In']"
    ).click()

    try:

        error = wait_for(
            driver,
            (By.CSS_SELECTOR, ".error")
        )

        assert error.is_displayed()

        print("TC03: Invalid login rejected")

    except TimeoutException:

        pytest.fail(
            "No login error message appeared. "
            "Inspect the actual application response."
        )


# --------------------------------
# TC04: Account Overview Test
# --------------------------------

@pytest.mark.functional
def test_account_overview(driver):

    login(driver)

    account_link = wait_for(
        driver,
        (By.LINK_TEXT, "Accounts Overview")
    )

    account_link.click()

    assert "overview.htm" in driver.current_url

    assert wait_for(
        driver,
        (By.ID, "accountTable")
    ).is_displayed()

    print("TC04: Account overview displayed")


# --------------------------------
# TC05: Account Balance Test
# --------------------------------

@pytest.mark.functional
def test_account_balance(driver):

    login(driver)

    wait_for(
        driver,
        (By.ID, "accountTable")
    )

    table = driver.find_element(
        By.ID, "accountTable"
    )

    rows = table.find_elements(
        By.TAG_NAME, "tr"
    )

    assert len(rows) > 1, (
        "No account records were found"
    )

    print("TC05: Account information is available")


# --------------------------------
# TC06: Fund Transfer Page Test
# --------------------------------

@pytest.mark.functional
def test_transfer_page(driver):

    login(driver)

    driver.find_element(
        By.LINK_TEXT, "Transfer Funds"
    ).click()

    assert "transfer.htm" in driver.current_url

    assert wait_for(
        driver,
        (By.ID, "amount")
    ).is_displayed()

    print("TC06: Transfer page displayed")


# --------------------------------
# TC07: Bill Payment Page Test
# --------------------------------

@pytest.mark.functional
def test_bill_payment_page(driver):

    login(driver)

    driver.find_element(
        By.LINK_TEXT, "Bill Pay"
    ).click()

    assert "billpay.htm" in driver.current_url

    assert wait_for(
        driver,
        (By.NAME, "payee.name")
    ).is_displayed()

    print("TC07: Bill payment page displayed")


# --------------------------------
# TC08: Logout Test
# --------------------------------

@pytest.mark.functional
def test_logout(driver):

    login(driver)

    driver.find_element(
        By.LINK_TEXT, "Log Out"
    ).click()

    wait_for(
        driver,
        (By.NAME, "username")
    )

    assert driver.find_element(
        By.NAME, "password"
    ).is_displayed()

    print("TC08: Logout successful")