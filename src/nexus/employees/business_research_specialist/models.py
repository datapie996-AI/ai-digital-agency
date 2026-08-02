from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field

from nexus.employees.lead_discovery.models import NormalizedBusiness


class BusinessResearchRequest(BaseModel):
    """Request model for business research."""
    business: NormalizedBusiness


class BusinessResearchResult(BaseModel):
    """Result model for business research."""
    business_id: str = Field(description="ID of the researched business")
    website: Optional[str] = Field(default=None, description="Business website URL")
    email: Optional[str] = Field(default=None, description="Business email address")
    phone: Optional[str] = Field(default=None, description="Business phone number")
    instagram_url: Optional[str] = Field(default=None, description="Instagram profile URL")
    facebook_url: Optional[str] = Field(default=None, description="Facebook profile URL")
    linkedin_url: Optional[str] = Field(default=None, description="LinkedIn profile URL")
    google_maps_url: Optional[str] = Field(default=None, description="Google Maps URL")
    opportunity_score: int = Field(default=0, ge=0, le=100, description="Opportunity score from 0-100")
    summary: str = Field(default="", description="Summary of research findings")
    status: str = Field(default="complete", description="Research status such as complete or partial")
    metadata: Optional[dict[str, Any]] = Field(default=None, description="Additional research metadata")
    researched_at: datetime = Field(default_factory=datetime.utcnow, description="Timestamp when research was completed")