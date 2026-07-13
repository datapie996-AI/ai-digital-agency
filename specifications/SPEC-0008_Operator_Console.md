# SPECIFICATION 0008

# Nexus Operator Console

Version: 1.0

Status: Implemented

Platform: Nexus Core

---

# Purpose

Implement the Nexus Operator Console.

The Operator Console is the primary interface through which a human operator interacts with the Nexus AI Operating System.

It provides a command-line interface for operating, monitoring, and managing Nexus.

The console contains no business logic.

It is responsible only for presenting information, collecting user input, and forwarding requests to the Nexus Kernel.

---

# Vision

Nexus is designed as an AI Operating System.

Every operating system requires an interface between the user and the platform.

The Operator Console fulfills this role.

It allows the CEO, administrators, and future operators to execute business operations without interacting directly with the underlying architecture.

The Operator Console remains independent from employees, connectors, platforms, and external technologies.

---

# Objectives

The Operator Console must:

- Start the Nexus platform.
- Display system status.
- Discover available employees.
- Display available commands.
- Collect user input.
- Validate requests.
- Forward requests to the Kernel.
- Display execution progress.
- Present normalized results.
- Handle errors gracefully.

---

# Architecture

Operator

↓

Operator Console

↓

Kernel

↓

Employees

↓

Connectors

↓

Platforms

↓

External Systems

The Operator Console communicates only with the Kernel.

It must never communicate directly with:

- Employees
- Connectors
- Platforms
- Providers
- External services

---

# Responsibilities

The Operator Console is responsible for:

- Starting Nexus.
- Displaying platform information.
- Rendering menus.
- Collecting user input.
- Sending commands to the Kernel.
- Displaying results.
- Handling user-facing errors.
- Gracefully shutting down.

The Operator Console is NOT responsible for:

- Business logic.
- Browser automation.
- Employee execution.
- AI reasoning.
- Workflow orchestration.
- CRM.
- Data processing.

---

# Core Components

## Console

Provides the interactive terminal experience.

Responsibilities:

- Render startup screen.
- Display menus.
- Display results.
- Display errors.
- Display progress.

---

## Menu Manager

Builds menus dynamically.

Responsibilities:

- Read available commands from the Kernel.
- Render menu options.
- Validate menu selections.

The menu must never be hardcoded.

Future employees should automatically appear when registered.

---

## Command Dispatcher

Receives validated user commands.

Responsibilities:

- Create request objects.
- Send requests to the Kernel.
- Await responses.
- Display results.

No business logic exists inside the dispatcher.

---

## Console Models

The console uses presentation models only.

Examples:

- MenuEntry
- ConsoleCommand
- ConsoleResponse
- ProgressMessage

These models exist only for the presentation layer.

---

## Console Exceptions

Examples:

- InvalidCommandException
- ConsoleStartupException
- ConsoleShutdownException
- UserInputException

All exceptions are handled gracefully.

The console must never terminate unexpectedly due to user input.

---

# Startup Screen

When Nexus starts, the console displays:

- Nexus version
- Current system time
- Kernel status
- Registered employees
- Registered connectors
- Registered platforms
- Registered providers

The information is retrieved from the Kernel.

---

# Dynamic Menu

The console dynamically displays available operations.

Example:

- Discover Businesses
- View Employees
- View Platforms
- View Connectors
- View System Status
- Exit

The menu adapts automatically as new employees are registered.

No menu items are hardcoded.

---

# Business Discovery

When the user selects "Discover Businesses":

The console prompts for:

- Country
- Region (optional)
- City
- Business Category
- Maximum Results

The console creates a LeadDiscoveryRequest.

The request is forwarded to the Kernel.

The console waits for completion.

The resulting Business objects are displayed.

---

# Progress Reporting

The console displays execution progress.

Example:

Initializing...

Loading Employee...

Selecting Connector...

Launching Browser...

Searching...

Collecting Results...

Completed.

Progress information originates from the Kernel.

The console only displays it.

---

# Result Presentation

Business information is displayed using normalized platform models.

Typical fields include:

- Business Name
- Category
- Address
- Website
- Phone Number
- Provider
- Rating (when available)

The console never displays:

- HTML
- CSS selectors
- XPath
- Browser implementation details
- Provider-specific response formats

---

# Employee Information

The console displays Employee DNA information.

Examples:

- Employee Name
- Department
- Version
- Status
- Capabilities
- Permissions
- Manager

The information originates from the Employee DNA model.

---

# Platform Information

The console displays registered platforms.

Examples:

- Browser Automation Platform
- Provider Framework
- AI Platform (future)
- Email Platform (future)
- Storage Platform (future)

---

# Connector Information

The console displays registered connectors.

Examples:

- Google Maps Connector
- LinkedIn Connector
- Instagram Connector
- Booking.com Connector
- TripAdvisor Connector

The list is generated dynamically.

---

# System Status

The console displays system information provided by the Kernel.

Examples:

- Kernel Status
- Running Sessions
- Registered Employees
- Registered Platforms
- Registered Connectors
- Registered Providers

Future metrics may include:

- Active Workflows
- Memory Usage
- Queue Length
- Running Tasks

Unavailable values are displayed as placeholders.

---

# Logging

The Operator Console logs:

- Console Started
- User Commands
- Request Execution
- Command Completion
- Errors
- Console Shutdown

Sensitive information must never be logged.

---

# Error Handling

The console gracefully handles:

- Invalid menu selections
- Invalid user input
- Kernel exceptions
- Employee failures
- Connector failures
- Unexpected runtime exceptions

Errors are displayed to the user without terminating the application.

---

# Design Principles

The Operator Console follows:

- Single Responsibility Principle
- Presentation Layer Separation
- Dependency Inversion
- Clean Architecture
- Dynamic Discovery
- Extensibility

---

# Folder Structure

The implementation resides in:

src/nexus/operator/

Key modules include:

- console.py
- menu.py
- commands.py
- models.py
- exceptions.py
- README.md

Project entry point:

run.py

---

# Extensibility

The Operator Console automatically supports future additions.

Examples:

New Employees

- Lead Research Specialist
- Opportunity Analyst
- Outreach Specialist

New Platforms

- AI Platform
- Notification Platform
- Storage Platform

New Connectors

- LinkedIn
- Instagram
- Booking.com

No modifications to the console should be required.

The Kernel supplies the available functionality dynamically.

---

# Definition of Done

The Operator Console is considered complete when:

- Nexus starts from run.py.
- Platform status is displayed.
- Menus are generated dynamically.
- User requests are routed through the Kernel.
- Results are displayed using normalized models.
- No business logic exists inside the console.
- Errors are handled gracefully.
- The console remains independent from employees and platforms.

---

# Future Specifications

The Operator Console will later integrate with:

- Web Dashboard
- Administrative Portal
- Monitoring Dashboard
- Workflow Dashboard
- AI Chat Interface
- REST API Gateway

These future interfaces will communicate with the Kernel using the same architectural principles established by the Operator Console.

The Operator Console remains the reference implementation for human interaction with the Nexus AI Operating System.