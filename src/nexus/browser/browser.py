from __future__ import annotations

from typing import Optional

from playwright.sync_api import Browser, Page, Playwright, sync_playwright


class BrowserController:
    """Encapsulates a Playwright browser session."""

    def __init__(self, browser_type: str = "chromium", headless: bool = True) -> None:
        self.browser_type = browser_type
        self.headless = headless
        self._browser: Optional[Browser] = None
        self._context = None  # type: Optional[object]
        self._page = None  # type: Optional[Page]
        self._playwright: Optional[Playwright] = None

    def _start_internal(self) -> None:
        """Start a new browser session (internal method)."""
        if self._browser is None:
            try:
                print(f"Starting Playwright with browser_type: {self.browser_type}, headless: {self.headless}")
                self._playwright = sync_playwright().start()
                browser_type_object = getattr(self._playwright, self.browser_type)
                self._browser = browser_type_object.launch(headless=self.headless)
                print(f"Browser launched: {self._browser}")
                self._context = self._browser.new_context()
                print(f"Context created: {self._context}")
                self._page = self._context.new_page()
                print(f"Initial page created: {self._page}")
            except Exception as e:
                print(f"Failed to start browser: {e}")
                self._browser = None
                self._context = None
                self._page = None
                if self._playwright:
                    self._playwright.stop()
                    self._playwright = None

    def start(self) -> None:
        """Start a new browser session."""
        self._start_internal()

    def _new_page_internal(self) -> Page:
        """Create a new page within the current context (internal method)."""
        if self._browser is None:
            self._start_internal()
        return self._browser.new_page()

    def new_page(self) -> Page:
        """Create a new page within the current context."""
        return self._new_page_internal()

    def _close_internal(self) -> None:
        """Close the browser session (internal method)."""
        if self._browser:
            self._browser.close()
        if self._playwright:
            self._playwright.stop()
        self._browser = None
        self._page = None
        self._context = None
        self._playwright = None

    def close(self) -> None:
        """Close the browser session."""
        self._close_internal()