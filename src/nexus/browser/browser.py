from __future__ import annotations

from typing import Optional

from playwright.sync_api import Browser, Page, sync_playwright


class BrowserController:
    """Encapsulates a Playwright browser session."""

    def __init__(self, browser_type: str = "chromium", headless: bool = True) -> None:
        self.browser_type = browser_type
        self.headless = headless
        self._browser: Optional[Browser] = None
        self._context = None  # type: Optional[object]
        self._page = None  # type: Optional[Page]
        self._playwright = None

    def start(self) -> None:
        """Start a new browser session."""
        if self._browser is None:
            self._playwright = sync_playwright().start()
            browser_type_object = getattr(self._playwright, self.browser_type)
            self._browser = browser_type_object.launch(headless=self.headless)
            self._context = self._browser.new_context()
            self._page = self._context.new_page()

    def new_page(self) -> Page:
        """Create a new page within the current context."""
        if self._page is None:
            self.start()
            self._page = self._context.new_page()
        return self._page

    def close(self) -> None:
        """Close the browser session."""
        if self._browser:
            self._browser.close()
        if self._playwright:
            self._playwright.stop()
        self._browser = None
        self._page = None
        self._context = None
        self._playwright = None