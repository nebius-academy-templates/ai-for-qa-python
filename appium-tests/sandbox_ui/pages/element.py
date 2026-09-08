"""One UI element addressed by its Compose testTag (exposed to UiAutomator2 as resource-id).

Every operation resolves the element fresh through the current session, so
Element handles are stateless and safe on singleton page catalogs. Every
operation waits for visibility first, except is_present (the no-wait probe).
"""

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import (
    ElementClickInterceptedException,
    NoSuchElementException,
    StaleElementReferenceException,
)
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.ui import WebDriverWait

from sandbox_ui.rule import driver_factory

POLL_SECONDS = 0.5
RETRY_POLL_SECONDS = 0.3


class Element:
    def __init__(self, test_tag: str, default_timeout: int = 10) -> None:
        self.test_tag = test_tag
        self.default_timeout = default_timeout

    def _timeout(self, timeout: int | None) -> int:
        return self.default_timeout if timeout is None else timeout

    @property
    def _locator(self) -> tuple[str, str]:
        return AppiumBy.ID, self.test_tag

    def _wait(self, timeout: int, ignored=()) -> WebDriverWait:
        return WebDriverWait(driver_factory.require(), timeout, poll_frequency=POLL_SECONDS,
                             ignored_exceptions=ignored)

    def wait_for(self, timeout: int | None = None) -> WebElement:
        timeout = self._timeout(timeout)
        return self._wait(timeout).until(
            ec.visibility_of_element_located(self._locator),
            f"waiting for visibility of element located by AppiumBy.id: {self.test_tag} "
            f"(tried for {timeout} second(s) with {int(POLL_SECONDS * 1000)} milliseconds interval)",
        )

    def wait_for_gone(self, timeout: int | None = None) -> bool:
        timeout = self._timeout(timeout)
        return self._wait(timeout).until(
            ec.invisibility_of_element_located(self._locator),
            f"waiting for element located by AppiumBy.id: {self.test_tag} to be no longer visible "
            f"(tried for {timeout} second(s) with {int(POLL_SECONDS * 1000)} milliseconds interval)",
        )

    def click(self, timeout: int | None = None) -> None:
        self.wait_for(timeout).click()

    def retry_click(self, message: str, timeout: int | None = None) -> None:
        """Retries only the transient mid-transition failures: absent, stale, briefly covered."""
        def attempt(driver) -> bool:
            driver.find_element(*self._locator).click()
            return True

        timeout = self._timeout(timeout)
        WebDriverWait(
            driver_factory.require(), timeout, poll_frequency=RETRY_POLL_SECONDS,
            ignored_exceptions=(NoSuchElementException, StaleElementReferenceException,
                                ElementClickInterceptedException),
        ).until(
            attempt,
            f"{message} (tried for {timeout} second(s) with {int(RETRY_POLL_SECONDS * 1000)} milliseconds interval)",
        )

    def send_keys(self, text: str, timeout: int | None = None) -> None:
        self.wait_for(timeout).send_keys(text)

    def clear(self, timeout: int | None = None) -> None:
        self.wait_for(timeout).clear()

    @property
    def text(self) -> str:
        return self.wait_for().text

    def is_present(self) -> bool:
        return len(driver_factory.require().find_elements(*self._locator)) > 0
