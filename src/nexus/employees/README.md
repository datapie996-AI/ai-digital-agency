# Employees

This module contains the foundational employee DNA for Nexus.

## Architecture

- The manifest layer stores identity and configuration separately from behavior.
- The model layer defines static structures for profile, capabilities, permissions, goals, KPIs, runtime state, and memory interfaces.
- The abstract base class defines the shared lifecycle for future employees.

## Scope

This foundation intentionally does not implement:

- registry loading
- business logic
- task execution
- AI providers
- CRM or workflow systems
