# System Architecture

## 1. Overview

CodeQuality Analyzer is a modular web application for static analysis of Python source code.

The application integrates Ruff, Pylint, mypy, and Bandit and presents their diagnostics in a unified format.

## 2. Architecture Diagram

```mermaid
flowchart TD
    A[User] --> B[Web Interface]
    B --> C[FastAPI]
    C --> D[Security Middleware]
    D --> E[Input Validation]
    E --> F[Analysis Service]
    F --> G[Temporary Source File]
    G --> H[Ruff]
    G --> I[Pylint]
    G --> J[mypy]
    G --> K[Bandit]
    H --> L[Diagnostic Normalization]
    I --> L
    J --> L
    K --> L
    L --> M[Analysis Report]
    M --> B
```

The diagram represents the logical processing flow.

## 3. Application Components

| Component | Responsibility |
|-----------|----------------|
| Frontend | User interaction and report visualization |
| API | Request processing |
| Core | Configuration and security mechanisms |
| Schemas | Input and output validation |
| Services | Analysis coordination and file handling |
| Analyzers | Integration with static analysis tools |
| Tests | Automated verification |

## 4. Analysis Workflow

1. The user enters Python code or uploads a Python file.
2. The application validates the request.
3. Python syntax and input limits are checked.
4. A temporary source file is created.
5. Selected analyzers are executed.
6. Diagnostic results are normalized.
7. Analysis statistics are calculated.
8. Temporary files are removed.
9. The analysis report is returned to the user.

## 5. Static Analysis Tools

| Tool | Analysis Type |
|------|---------------|
| Ruff | Code quality and style |
| Pylint | Code quality and maintainability |
| mypy | Static type checking |
| Bandit | Security analysis |

## 6. Unified Diagnostic Model

Each diagnostic contains the following information:

- Analyzer name
- File name
- Line number
- Column number
- Rule identifier
- Severity
- Category
- Diagnostic message
- Optional recommendation

## 7. Security Architecture

The application implements:

- Python syntax validation
- Request size limits
- File upload validation
- Restricted analyzer selection
- Security HTTP headers
- Rate limiting
- Analysis concurrency limits
- Analyzer execution timeouts
- Restricted subprocess environment
- Temporary file cleanup
- Generic error responses

Analyzer processes are launched without a shell.

These mechanisms reduce security risks but do not provide complete operating system isolation.

## 8. Frontend Architecture

The frontend is implemented using HTML, CSS, and JavaScript.

Supported features:

- Light and dark themes
- English and Russian interface
- Diagnostic localization with English fallback
- Analyzer selection
- Diagnostic filtering and search
- Analysis statistics

Original diagnostic messages are preserved.

## 9. Current Limitations

- Python source code only
- Local deployment
- No user authentication
- No persistent analysis history
- No database integration
- No complete operating system sandbox
- No cross-analyzer diagnostic deduplication

## 10. Future Development

- Cross-analyzer diagnostic comparison
- Duplicate finding identification
- Confirmed finding evaluation
- False positive analysis
- Performance benchmarking
- Project-level analysis
- Improved process isolation
- Experimental evaluation of the proposed methodology