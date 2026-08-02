from __future__ import annotations

import logging
import re
from typing import Any, List, Optional

from playwright.sync_api import Page

from nexus.providers.interfaces.provider import BusinessDataProvider
from nexus.providers.models.business import Business, BusinessSearchResult, ContactInformation, Location, WebsiteInformation


logger = logging.getLogger(__name__)


def _looks_like_rating(text: str) -> bool:
    """Heuristically detect a Google Maps rating line such as '4,6' or '4.6'.

    Google Maps appends a star glyph (e.g. U+E88E) after the number, so we
    strip any trailing non-numeric characters before testing.
    """
    cleaned = text.replace(",", ".").strip()
    # Keep only a leading numeric portion (allow one decimal point).
    match = re.match(r"^\d+(\.\d+)?", cleaned)
    if not match:
        return False
    try:
        float(match.group(0))
        return True
    except ValueError:
        return False


class GoogleMapsConnector(BusinessDataProvider):
    """Google Maps connector that uses the Browser Automation Platform to search for businesses."""

    def __init__(self, browser_controller: Any) -> None:
        """Initialize the connector with a browser controller.

        Args:
            browser_controller: An instance of BrowserController to use for browser automation.
        """
        self._browser_controller = browser_controller
        self._business_cache: dict[str, Business] = {}
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")

    # Selectors -----------------------------------------------------------------
    # Google Maps renders the search box as a combobox input. The legacy
    # ``#searchboxinput`` id is no longer reliable, so we target the
    # ``role="combobox"`` input which is stable across locales.
    _SEARCH_INPUT = 'input[role="combobox"]'
    _SEARCH_INPUT_ARIA = 'input[role="combobox"]'
    _RESULT_ARTICLE = 'div[role="article"]'
    _CONSENT_BUTTONS = [
        'button:has-text("I agree")',
        'button:has-text("Accept all")',
        'button:has-text("Reject all")',
        'form[action*="consent"] button',
        'div[role="dialog"] button:has-text("I agree")',
    ]

    def _start_browser(self) -> Page:
        """Start the browser if not already started and return a new page.

        Returns:
            A Playwright Page object.
        """
        if self._browser_controller._browser is None:
            self._browser_controller.start()
        return self._browser_controller.new_page()

    def _dismiss_consent(self, page: Page) -> None:
        """Dismiss a Google consent/before-you-continue dialog if present."""
        for selector in self._CONSENT_BUTTONS:
            try:
                consent = page.query_selector(selector)
                if consent and consent.is_visible():
                    self.logger.debug("Dismissing consent dialog via %s", selector)
                    consent.click()
                    # Maps keeps firing network requests, so networkidle never
                    # settles. A short fixed wait is sufficient for the redirect.
                    page.wait_for_timeout(3000)
                    return
            except Exception as exc:  # noqa: BLE001
                self.logger.debug("Consent check failed for %s: %s", selector, exc)
        self.logger.debug("No consent dialog detected")

    def _wait_for_search_input(self, page: Page) -> None:
        """Wait until the Google Maps search input is ready, handling consent."""
        try:
            page.wait_for_selector(self._SEARCH_INPUT, state="visible", timeout=30000)
            return
        except Exception as exc:  # noqa: BLE001
            self.logger.debug("Search input not found immediately: %s", exc)

        # Fall back to a generic consent dismissal + retry.
        self._dismiss_consent(page)
        page.wait_for_selector(self._SEARCH_INPUT, state="visible", timeout=30000)

    def search_businesses(self, request: BusinessSearchRequest) -> List[BusinessSearchResult]:
        """Search for businesses using Google Maps via browser automation.

        Args:
            request: A BusinessSearchRequest containing the search query and options.

        Returns:
            A list of BusinessSearchResult objects representing the businesses found.
        """
        self.logger.info("Searching for businesses: %s", request.query)
        self._business_cache.clear()  # Reset cache for each search
        results: List[BusinessSearchResult] = []

        try:
            page = self._start_browser()
            page.goto("https://www.google.com/maps", timeout=60000)
            # Google may redirect to a consent screen; dismiss it before waiting
            # for the search box, otherwise the search input never appears.
            self._dismiss_consent(page)
            # Wait for the search box input to be visible (handles consent screen)
            self._wait_for_search_input(page)

            # Prepare the search query
            query = request.query
            if request.location:
                query = f"{query} near {request.location}"
            self.logger.debug("Search query: %s", query)

            # Fill in the search box and submit
            page.fill(self._SEARCH_INPUT, query)
            page.keyboard.press("Enter")

            # Wait for results to load
            page.wait_for_selector(self._RESULT_ARTICLE, state="attached", timeout=30000)

            # Get all result elements
            result_elements = page.query_selector_all(self._RESULT_ARTICLE)
            # Limit to the requested number of results
            result_elements = result_elements[: request.limit]

            for index, element in enumerate(result_elements):
                try:
                    business_id = str(index)
                    # Extract business name
                    name_element = element.query_selector('div.fontHeadlineSmall')
                    name = name_element.inner_text().strip() if name_element else ""

                    # Extract the descriptive block (rating, category, address, ...).
                    # ``fontBodyMedium`` contains several lines; the first line repeats
                    # the business name, then a rating, then the category (e.g.
                    # "Hotel"), then the address. We skip the name and rating lines.
                    body_lines = []
                    body_element = element.query_selector('div.fontBodyMedium')
                    if body_element:
                        raw = body_element.inner_text() or ""
                        body_lines = [ln.strip() for ln in raw.split("\n") if ln.strip()]

                    category = None
                    address = None
                    # Drop the leading name line if it matches the extracted name.
                    if body_lines and name and body_lines[0] == name:
                        body_lines = body_lines[1:]
                    for ln in body_lines:
                        # Skip rating lines and link labels.
                        if _looks_like_rating(ln) or ln in (
                            "Visita sito",
                            "Vai al sito web",
                            "Sito web",
                        ) or ln.startswith("http"):
                            continue
                        if category is None:
                            # First meaningful line after the rating is the category.
                            category = ln
                        elif address is None:
                            # The line after the category is usually the address.
                            address = ln
                            break

                    # Extract phone number
                    phone_element = element.query_selector('div[aria-label^="Phone"]')
                    phone = None
                    if phone_element:
                        aria_label = phone_element.get_attribute('aria-label')
                        if aria_label and aria_label.startswith("Phone:"):
                            phone = aria_label[len("Phone: ") :].strip()

                    # Extract website (from the "Visita sito" link or aria-label)
                    website = None
                    site_link = element.query_selector('a[aria-label*="Visita"], a[aria-label*="Sito"]')
                    if site_link:
                        href = site_link.get_attribute("href")
                        if href:
                            website = href
                    if not website:
                        website_element = element.query_selector('div[aria-label^="Website"]')
                        if website_element:
                            aria_label = website_element.get_attribute('aria-label')
                            if aria_label and aria_label.startswith("Website:"):
                                website = aria_label[len("Website: ") :].strip()

                    # Create location object (we don't parse address for now)
                    location = None  # Address stored in metadata instead

                    # Create contact information
                    contact = ContactInformation(
                        phone=phone,
                        email=None,
                        website=website,  # Website goes in contact.website
                    )

                    # Create website information (separate from contact)
                    website_info = WebsiteInformation(
                        url=website,
                        title=None,
                        description=None,
                    ) if website else None

                    # Create business object
                    business = Business(
                        business_id=business_id,
                        name=name,
                        category=category,
                        location=location,
                        contact=contact,
                        website=website_info,
                        metadata={"address": address} if address else {},
                    )

                    # Create search result (subset of business data)
                    search_result = BusinessSearchResult(
                        business_id=business_id,
                        name=name,
                        category=category,
                        location=location,
                        metadata={"address": address} if address else {},
                    )

                    # Cache the full business object for get_business
                    self._business_cache[business_id] = business
                    results.append(search_result)

                except Exception as e:
                    self.logger.warning("Failed to parse business result: %s", e)
                    continue

        except Exception as e:
            self.logger.error("Error during Google Maps search: %s", e)
            return []

        return results

    def get_business(self, business_id: str) -> Optional[Business]:
        """Retrieve a business by its ID from the last search.

        Args:
            business_id: The ID of the business to retrieve (from BusinessSearchResult).

        Returns:
            The Business object if found, None otherwise.
        """
        return self._business_cache.get(business_id)

    def health_check(self) -> dict[str, Any]:
        """Perform a health check on the Google Maps connector.

        Returns:
            A dictionary indicating the health status.
        """
        try:
            page = self._start_browser()
            page.goto("https://www.google.com/maps", timeout=60000)
            # Google may redirect to a consent screen first.
            self._dismiss_consent(page)
            # The search box renders as a combobox input (not #searchbox).
            page.wait_for_selector(self._SEARCH_INPUT, state="visible", timeout=30000)
            return {"status": "healthy", "service": "google_maps"}
        except Exception as e:
            self.logger.error("Health check failed: %s", e)
            return {"status": "unhealthy", "service": "google_maps", "reason": str(e)}