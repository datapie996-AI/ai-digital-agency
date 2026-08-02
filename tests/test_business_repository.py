from pathlib import Path

from nexus.memory.business_repository import BusinessRepository
from nexus.memory.models import Business, BusinessStatus


def test_repository_persists_and_queries_businesses(tmp_path: Path) -> None:
    repo = BusinessRepository(db_path=str(tmp_path / "businesses.sqlite3"))

    business = Business(
        business_id="biz-1",
        business_name="Example Restaurant",
        business_category="Restaurant",
        address="Rome",
        phone="123456",
        website="https://example.com",
        email="info@example.com",
        provider="google_maps",
        provider_business_id="provider-1",
        status=BusinessStatus.DISCOVERED,
        metadata={"source": "test"},
    )

    saved = repo.create(business)
    assert saved.business_id == "biz-1"

    fetched = repo.get_by_id("biz-1")
    assert fetched is not None
    assert fetched.status == BusinessStatus.DISCOVERED
    assert fetched.business_name == "Example Restaurant"

    updated = repo.update_status("biz-1", BusinessStatus.RESEARCHED)
    assert updated is not None
    assert updated.status == BusinessStatus.RESEARCHED

    discovered = repo.search_by_status(BusinessStatus.DISCOVERED)
    researched = repo.search_by_status(BusinessStatus.RESEARCHED)
    assert discovered == []
    assert len(researched) == 1
