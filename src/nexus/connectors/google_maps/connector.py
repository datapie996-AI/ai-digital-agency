from __future__ import annotations

import logging
from typing import Any, List, Optional

from playwright.sync_api import Page

from nexus.providers.interfaces.provider import BusinessDataProvider
from nexus.providers.models.business import Business, BusinessSearchResult, ContactInformation, Location, WebsiteInformation


logger = logging.getLogger(__name__)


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

    def _start_browser(self) -> Page:
        """Start the browser if not already started and return a new page.

        Returns:
            A Playwright Page object.
        """
        if self._browser_controller._browser is None:
            self._browser_controller.start()
        return self._browser_controller.new_page()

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
            page.goto("https://www.google.com/maps", timeout=30000)
            # Wait for the search box container to be in the DOM
            page.wait_for_selector('#searchbox', state="attached", timeout=10000)
            # Wait for the search box input to be visible
            page.wait_for_selector('input#searchboxinput[aria-label="Search"]', state="visible", timeout=30000)

            # Prepare the search query
            query = request.query
            if request.location:
                query = f"{query} near {request.location}"
            self.logger.debug("Search query: %s", query)

            # Fill in the search box and submit
            page.fill('input#searchboxinput[aria-label="Search"]', query)
            page.keyboard.press("Enter")

            # Wait for results to load
            page.wait_for_selector('div[role="article"]', state="attached", timeout=15000)

            # Get all result elements
            result_elements = page.query_selector_all('div[role="article"]')
            # Limit to the requested number of results
            result_elements = result_elements[: request.limit]

            for index, element in enumerate(result_elements):
                try:
                    business_id = str(index)
                    # Extract business name
                    name_element = element.query_selector('div.fontHeadlineSmall')
                    name = name_element.inner_text().strip() if name_element else ""

                    # Extract category (type of place)
                    category_element = element.query_selector('div.fontBodyMedium')
                    category = category_element.inner_text().strip() if category_element else None

                    # Extract address
                    address_element = element.query_selector('div[aria-label^="Address"]')
                    address = None
                    if address_element:
                        aria_label = address_element.get_attribute('aria-label')
                        if aria_label and aria_label.startswith("Address:"):
                            address = aria_label[len("Address: ") :].strip()

                    # Extract phone number
                    phone_element = element.query_selector('div[aria-label^="Phone"]')
                    phone = None
                    if phone_element:
                        aria_label = phone_element.get_attribute('aria-label')
                        if aria_label and aria_label.startswith("Phone:"):
                            phone = aria_label[len("Phone: ") :].strip()

                    # Extract website
                    website_element = element.query_selector('div[aria-label^="Website"]')
                    website = None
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
            page.goto("https://www.google.com/maps", timeout=30000)
            # Wait for the search box container to be in the DOM
            page.wait_for_selector('#searchbox', state="attached", timeout=10000)
            # Wait for the search box input to be visible
            page.wait_for_selector('input#searchboxinput[aria-label="Search"]', state="visible", timeout=30000)
            return {"status": "healthy", "service": "google_maps"}
        except Exception as e:
            self.logger.error("Health check failed: %s", e)
            return {"status": "unhealthy", "service": "google_maps", "reason": str(e)}