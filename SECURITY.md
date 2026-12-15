# Security Policy

## Supported Versions

| Version | Status |
|---------|--------|
| 0.1.0 | Local research prototype |

## Deployment Scope

CodeQuality Analyzer is intended for local research,
development, and demonstration.

Public deployment is not recommended without additional
security controls.

## Implemented Security Controls

- Input validation
- Python syntax validation
- File extension and filename validation
- Request size limits
- Rate limiting
- Concurrency limits
- Analyzer execution timeouts
- Security HTTP headers
- Restricted analyzer selection
- Subprocess execution without a shell
- Restricted environment variables
- Temporary file cleanup
- Sensitive input protection in error responses

## Security Audit

Audit date: December 15, 2026.

| Check | Result |
|-------|--------|
| Automated tests | 137 passed |
| Python statement coverage | 92% |
| mypy errors after fixes | 0 |
| Bandit high severity | 0 |
| Bandit medium severity | 0 |
| Bandit low severity | 2 |
| Known dependency vulnerabilities after pip update | 0 |

Bandit results were recorded before the final typing fixes.

## Accepted Findings

### B404 - subprocess import

The subprocess module is required to launch static
analysis tools.

### B603 - subprocess execution

Analyzer processes are executed using shell=False,
restricted analyzer selection, execution timeouts,
and a restricted environment.

Residual risks remain and require additional isolation
before public deployment.

## Known Limitations

- No complete operating system sandbox
- No authentication or authorization
- No distributed rate limiting
- No complete CPU and memory isolation
- No independent penetration testing

## Reporting Vulnerabilities

Security issues should be reported privately to the
project maintainer.

Do not include credentials, personal information,
or confidential source code in public reports.

## Disclaimer

Static analysis findings do not guarantee the presence
or absence of exploitable vulnerabilities.

This application is a research prototype and is not
certified for production use.