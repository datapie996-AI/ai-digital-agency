from argparse import ArgumentParser, Namespace
import logging
import sys

# Force UTF-8 output so business names with non-Windows-1252 characters
# (e.g. rare Unicode glyphs scraped from Google Maps) print without raising
# UnicodeEncodeError on the Windows console.
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass
if hasattr(sys.stderr, "reconfigure"):
    try:
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass

from nexus.kernel.kernel import NexusKernel
from nexus.employees.lead_discovery.models import LeadDiscoveryRequest, LeadDiscoveryResult


class OperatorConsole:
    """Operator Console for Nexus AI Operating System.

    The console is a thin presentation layer that forwards user commands to the
    :class:`~nexus.kernel.kernel.NexusKernel`. It does **not** contain any
    business logic.
    """

    def __init__(self) -> None:
        self.logger = logging.getLogger(__name__)
        self.parser = ArgumentParser(description="Nexus Operator Console")
        self._kernel: NexusKernel | None = None
        self.setup_commands()

    # ---------------------------------------------------------------------
    # Command configuration
    # ---------------------------------------------------------------------
    def setup_commands(self) -> None:
        """Configure the top‑level commands using ``argparse`` sub‑parsers.

        The specification (SPEC‑0008) defines three primary commands:

        * ``start`` – initialise and start the kernel.
        * ``status`` – retrieve a status snapshot from the kernel.
        * ``discover`` – discover businesses via the lead‑discovery employee.
        """
        subparsers = self.parser.add_subparsers(dest="command", required=True)

        # start command – no additional arguments
        subparsers.add_parser("start", help="Start the Nexus platform")

        # status command – no additional arguments
        subparsers.add_parser("status", help="Display system status")

        # discover command – collect request parameters
        discover_parser = subparsers.add_parser(
            "discover", help="Discover businesses via LeadDiscoveryEmployee"
        )
        discover_parser.add_argument("--country", required=True, help="Country name")
        discover_parser.add_argument("--region", help="Region or state (optional)")
        discover_parser.add_argument("--city", required=True, help="City name")
        discover_parser.add_argument(
            "--category",
            required=True,
            dest="business_category",
            help="Business category (e.g., restaurants)",
        )
        discover_parser.add_argument(
            "--max-results",
            type=int,
            default=100,
            help="Maximum number of results to return (default: 100)",
        )
        discover_parser.add_argument(
            "--search-radius",
            type=int,
            help="Search radius in km (optional)",
        )

    # ---------------------------------------------------------------------
    # Helper methods
    # ---------------------------------------------------------------------
    @staticmethod
    def _safe(value: object) -> str:
        """Return a console-safe string, replacing characters the active
        terminal codec cannot encode (e.g. rare Unicode on Windows cp1252)."""
        if value is None:
            return ""
        text = str(value)
        try:
            text.encode(sys.stdout.encoding or "utf-8", errors="strict")
            return text
        except (UnicodeEncodeError, LookupError):
            return text.encode("utf-8", errors="ignore").decode("utf-8")

    def _ensure_kernel(self) -> NexusKernel:
        """Create and start the kernel if it hasn't been instantiated yet."""
        if self._kernel is None:
            self._kernel = NexusKernel()
            self._kernel.start()
        return self._kernel

    def _handle_start(self) -> None:
        kernel = self._ensure_kernel()
        self.logger.info("Nexus platform started")
        print("Nexus platform started")
        # Optionally display a brief status snapshot
        status = kernel.get_status()
        print("System status:", status.get("kernel_status"))

    def _handle_status(self) -> None:
        kernel = self._ensure_kernel()
        status = kernel.get_status()
        print("System Status:")
        for key, value in status.items():
            print(f"  {key}: {value}")

    def _handle_discover(self, args: Namespace) -> None:
        kernel = self._ensure_kernel()
        request = LeadDiscoveryRequest(
            country=args.country,
            region=args.region,
            city=args.city,
            business_category=args.business_category,
            max_results=args.max_results,
            search_radius_km=args.search_radius,
        )
        self.logger.debug("Dispatching discover_businesses with %s", request)
        result = kernel.dispatch_command("discover_businesses", request)
        if isinstance(result, LeadDiscoveryResult):
            print(f"Discovered {result.business_count} businesses:")
            for biz in result.businesses:
                print(f"- {self._safe(biz.business_name)} ({self._safe(biz.business_category)})")
                if biz.address:
                    print(f"  Address: {self._safe(biz.address)}")
                if biz.phone:
                    print(f"  Phone: {self._safe(biz.phone)}")
                if biz.website:
                    print(f"  Website: {self._safe(biz.website)}")
        else:
            # Fallback for unexpected payloads
            print("Unexpected result from kernel:", result)

    # ---------------------------------------------------------------------
    # Entry point
    # ---------------------------------------------------------------------
    def execute(self, args: list[str]) -> None:
        """Parse *args* and dispatch to the appropriate handler.

        ``args`` should be a list of command‑line arguments, e.g. ``["discover",
        "--country", "United States", "--city", "New York", "--category",
        "restaurants", "--max-results", "10"]``.
        """
        parsed = self.parser.parse_args(args)
        command = parsed.command
        if command == "start":
            self._handle_start()
        elif command == "status":
            self._handle_status()
        elif command == "discover":
            self._handle_discover(parsed)
        else:
            # This should never happen because argparse enforces the choices.
            self.parser.print_help()