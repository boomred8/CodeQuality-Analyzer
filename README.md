# CodeQuality Analyzer

**Version:** 0.1.0 (MVP)

A web-based platform for static analysis of Python source code, developed as part of a master's research project in Software Engineering at METU.

## Overview

CodeQuality Analyzer combines multiple static analysis tools into a single interface. The platform helps developers identify code quality issues, type errors, and potential security vulnerabilities without intentionally executing the submitted source code.

## Features

- Python source code analysis
- Python file upload
- Integration with four static analysis tools
- Unified diagnostic format
- Severity and category classification
- Diagnostic search and filtering
- Analysis execution statistics
- English and Russian localization
- Light and dark themes
- Input validation
- Request rate limiting
- Analysis timeout and concurrency limits

## Integrated Analyzers

| Analyzer | Purpose |
|----------|---------|
| Ruff | Code quality and style |
| Pylint | Code quality and maintainability |
| mypy | Static type checking |
| Bandit | Potential security issue detection |

## Technology Stack

- Python 3.12
- FastAPI
- Pydantic
- Uvicorn
- Jinja2
- HTML, CSS, JavaScript
- Pytest

## Architecture

The application uses a modular architecture that separates API endpoints, validation, analysis execution, diagnostic normalization, and the user interface.

Detailed architecture documentation is available in `docs/architecture.md`.

## Installation

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements-lock.txt
```

Create the local configuration file:

```powershell
Copy-Item .env.example .env
```

## Running the Application

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-server-header --no-proxy-headers
```

Open the application:

[http://127.0.0.1:8000](http://127.0.0.1:8000)

API documentation is available in development mode:

[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

## Testing

Run automated tests:

```powershell
python -m pytest tests/ -v
```

Measure test coverage:

```powershell
python -m pytest tests/ --cov=app --cov-report=term-missing
```

## Audit Results

Audit performed on December 15, 2026.

| Metric | Result |
|--------|--------|
| Automated tests | 137 passed |
| Failed tests | 0 |
| Python statement coverage | 92% |
| mypy errors after fixes | 0 |
| Pylint score before final fixes | 9.18/10 |
| Bandit high-severity findings | 0 |
| Bandit medium-severity findings | 0 |
| Bandit low-severity findings | 2 |
| Known dependency vulnerabilities after pip update | 0 |

Some code quality findings and low-severity security warnings remain documented for future review.

## Security

The application includes input validation, restricted analyzer selection, security headers, request size limits, rate limiting, temporary file handling, and subprocess execution without a shell.

The current version is intended for local research and demonstration. It is not designed for unrestricted public deployment.

See `SECURITY.md` for security considerations and limitations.

## Research Purpose

The project investigates the effectiveness of combining static analysis tools for evaluating Python source code quality.

Future research will focus on diagnostic overlap, confirmed findings, false positives, execution performance, and comparative evaluation of analysis tools.

## Project Status

MVP — local research prototype.

## Author

**Ali Kabiev**

METU — Software Engineering

2026–2028