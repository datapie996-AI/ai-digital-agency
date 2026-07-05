# AI Digital Agency

This repository contains the initial foundation for Nexus, the internal AI operating system for the AI Digital Agency.

## Purpose

The current milestone focuses on repository bootstrap, including:

- FastAPI application setup
- Environment-based configuration
- Structured logging
- Health endpoint and Swagger UI
- Testing support

## Quick start

1. Create and activate a virtual environment if desired.
2. Install dependencies:
   ```bash
   pip install -e .
   ```
3. Run the application:
   ```bash
   uvicorn nexus.main:app --reload
   ```
4. Visit `/health` or `/docs`.
