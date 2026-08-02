# SPEC-0009 — Business Repository

**Status:** Approved  
**Version:** 1.0  
**Author:** Nexus Architecture  
**Type:** Core Platform Specification

---

# 1. Objective

The Business Repository provides the persistent memory of the Nexus AI Operating System.

Instead of passing business objects directly between employees, every employee stores and retrieves information through the repository.

This creates a durable, scalable, event-driven workflow where employees remain completely independent of one another.

The repository becomes the single source of truth for every discovered business.

---

# 2. Motivation

Without a persistent repository:

```
Lead Discovery
      │
      ▼
Business Research
```

employees must communicate directly.

This creates tight coupling and prevents the platform from scaling.

Instead, Nexus follows this architecture:

```
Lead Discovery

        │

        ▼

 Business Repository

        ▲

        │

Business Research
```

Every employee communicates only with the repository.

---

# 3. Responsibilities

The Business Repository is responsible for:

- Persisting discovered businesses
- Preventing duplicate businesses
- Maintaining business lifecycle state
- Tracking timestamps
- Recording provider metadata
- Providing query capabilities
- Acting as shared memory for all employees

The repository never performs business logic.

It only stores and retrieves data.

---

# 4. Architecture

```
Operator

      │

      ▼

Lead Discovery Employee

      │

      ▼

Google Maps Connector

      │

      ▼

Business Repository

      │

      ▼

Business Research Specialist

      │

      ▼

Business Repository

      │

      ▼

Website Intelligence Specialist

      │

      ▼

Business Repository

      │

      ▼

CRM Specialist
```

The repository is the communication layer between employees.

Employees never communicate directly.

---

# 5. Repository Principles

The repository must:

- be persistent
- survive application restarts
- be provider independent
- support future databases
- expose a clean interface
- hide persistence implementation details

Employees must never know whether data comes from

- SQLite
- PostgreSQL
- SQL Server
- Azure SQL

---

# 6. Storage Technology

Initial implementation:

- SQLite

Future implementations may replace SQLite without modifying employees.

Persistence must always remain behind the repository abstraction.

---

# 7. Business Lifecycle

Every business moves through a lifecycle.

Initial states:

```
DISCOVERED
```

Future states:

```
DISCOVERED

↓

RESEARCHED

↓

WEBSITE_ANALYZED

↓

EMAIL_DISCOVERED

↓

SOCIAL_DISCOVERED

↓

QUALIFIED

↓

READY_FOR_OUTREACH

↓

CONTACTED

↓

FOLLOW_UP

↓

CUSTOMER
```

Only employees may change lifecycle states.

---

# 8. Business Entity

Every business stored inside the repository should contain at minimum:

- Internal Business ID
- Provider
- Provider Business ID
- Name
- Category
- Address
- Latitude
- Longitude
- Phone
- Website
- Email
- Opening Hours
- Google Rating
- Review Count
- Metadata
- Current Status
- Created Timestamp
- Updated Timestamp

Future employees may extend the model without breaking compatibility.

---

# 9. Repository Interface

Minimum operations:

```
save_business()

update_business()

delete_business()

get_business()

find_business()

list_businesses()

exists()

count()

change_status()
```

Queries should support filtering by:

- Status
- Provider
- Country
- Region
- City
- Category

---

# 10. Duplicate Detection

The repository should avoid storing duplicate businesses.

Duplicate detection may consider:

- Provider Business ID
- Business Name
- Address
- Coordinates

The repository is responsible for deduplication.

Employees should not implement duplicate logic.

---

# 11. Status Transitions

Only valid lifecycle transitions are allowed.

Example:

```
DISCOVERED

↓

RESEARCHED

↓

QUALIFIED
```

Skipping required stages should not be allowed unless explicitly configured.

---

# 12. Events

Repository updates may publish domain events.

Examples:

```
BusinessesDiscoveredEvent

BusinessUpdatedEvent

BusinessStatusChangedEvent

BusinessDeletedEvent
```

Employees may subscribe to these events.

---

# 13. Employee Interaction

Employees interact with the repository as follows:

Lead Discovery

```
Google Maps

↓

Normalize

↓

Save

↓

Status = DISCOVERED
```

Business Research

```
Load

↓

Research

↓

Update

↓

Status = RESEARCHED
```

Website Intelligence

```
Load

↓

Analyze Website

↓

Update

↓

Status = WEBSITE_ANALYZED
```

Every employee follows the same pattern.

---

# 14. Error Handling

Repository operations must:

- validate input
- prevent corruption
- rollback failed transactions
- log failures
- never expose raw database exceptions

Employees receive structured exceptions only.

---

# 15. Logging

Repository operations should log:

- inserts
- updates
- deletions
- status changes
- duplicate detection
- query failures

---

# 16. Future Expansion

The repository is designed for future support of:

- PostgreSQL
- SQL Server
- Azure SQL
- Cosmos DB

Employees must require no code changes when the storage engine changes.

---

# 17. Acceptance Criteria

Implementation is complete when:

✓ Businesses persist after application restart.

✓ Duplicate businesses are prevented.

✓ Lifecycle status is maintained.

✓ Employees communicate only through the repository.

✓ SQLite implementation is hidden behind the repository abstraction.

✓ Repository exposes a clean interface.

✓ Repository publishes lifecycle events.

✓ Repository supports future storage engines.

---

# 18. Out of Scope

The repository does not:

- perform AI
- scrape websites
- call providers
- discover businesses
- qualify leads
- send emails

Those responsibilities belong to employees.

The repository stores information only.

---

# 19. Dependencies

Depends on:

- SPEC-0002 Employee DNA
- SPEC-0003 Kernel
- SPEC-0004 Provider Framework
- SPEC-0005 Lead Discovery Specialist
- SPEC-0006 Browser Automation Platform
- SPEC-0007 Google Maps Connector
- SPEC-0008 Operator Console

Future specifications depending on this document:

- SPEC-0010 Business Research Specialist
- SPEC-0011 Website Intelligence Specialist
- SPEC-0012 Email Discovery Specialist
- SPEC-0013 Social Media Specialist
- SPEC-0014 Qualification Specialist
- SPEC-0015 CRM Specialist