# SPECIFICATION 0005

# Lead Discovery Specialist

Version: 1.0

---

# Purpose

Implement the first business employee for Nexus.

The Lead Discovery Specialist is responsible ONLY for discovering businesses.

It does not analyze businesses.

It does not score businesses.

It does not contact businesses.

It does not recommend services.

Its only responsibility is discovering businesses and returning standardized business profiles.

---

# Department

Sales Department

---

# Employee Name

Lead Discovery Specialist

---

# Goal

Discover businesses matching a search request.

Examples

Restaurants

Gyms

Dentists

Hotels

Hair Salons

Car Dealerships

Law Firms

Pharmacies

Any business category.

---

# Responsibilities

The employee must:

Receive a search request.

Validate the request.

Use the Provider Framework.

Normalize all returned businesses.

Publish a BusinessesDiscoveredEvent.

Return the discovered businesses.

Nothing more.

---

# Input

LeadDiscoveryRequest

Fields

country

region

city

business_category

search_radius_km

max_results

Example

Country: Italy

City: Rome

Category: Restaurant

Radius: 25 km

Maximum Results: 100

---

# Output

LeadDiscoveryResult

Contains

Search Metadata

Business Collection

Execution Time

Provider Used

---

# Business Model

Each business should contain only normalized fields.

Required

Business ID

Business Name

Business Category

Address

Latitude

Longitude

Phone

Website

Provider

Provider Business ID

Optional

Email

Opening Hours

Google Rating

Review Count

No analysis.

No scoring.

No AI.

---

# Dependencies

Lead Discovery must depend only on:

Provider Framework

Kernel

Employee DNA

It must never call Google APIs directly.

It requests data from the Provider Framework.

---

# Workflow

Receive Request

↓

Validate Request

↓

Select Provider

↓

Retrieve Businesses

↓

Normalize Data

↓

Create Result

↓

Publish BusinessesDiscoveredEvent

↓

Return Result

---

# Events

Input

LeadDiscoveryRequestedEvent

Output

BusinessesDiscoveredEvent

The event should contain

Search Request

Provider

Business Count

Business IDs

Timestamp

The event should not contain business analysis.

---

# Logging

Log

Request Started

Provider Selected

Businesses Retrieved

Businesses Normalized

Event Published

Request Completed

No sensitive information.

---

# Error Handling

Handle

Provider unavailable

Timeout

Invalid request

No businesses found

Unexpected provider error

Errors should never crash Nexus.

---

# Performance

The employee should support pagination.

The employee should not load unnecessary data.

The design should support thousands of businesses.

---

# Extensibility

Future providers must work without changing the employee.

Examples

Google Places

OpenStreetMap

Bing Maps

Foursquare

Yellow Pages

Italian Business Registry

No code changes should be required.

---

# Folder Structure

Create

src/nexus/employees/lead_discovery/

Suggested structure

lead_discovery/

README.md

employee.py

models.py

events.py

service.py

Do not implement provider-specific code.

---

# Rules

Do NOT implement

Business analysis

Lead scoring

Website analysis

CRM

Email

Instagram

LinkedIn

Automation

Proposal generation

AI reasoning

Only discover businesses.

---

# Definition of Done

The employee can receive a LeadDiscoveryRequest.

The employee asks the Provider Framework for businesses.

The returned businesses are normalized.

A BusinessesDiscoveredEvent is published.

The employee returns a LeadDiscoveryResult.

No business logic exists beyond discovery.

The employee follows Employee DNA and integrates with the Nexus Kernel.

Explain every generated file before implementation.

Explain every architectural decision.

Run all tests before completion.

All tests must pass.