# Changelog

All notable changes to CodeQuality Analyzer are
documented in this file.

## [0.1.0] - 2026-12-15

### Added

- FastAPI backend
- Modular application architecture
- Python source code analysis
- Python file upload
- Ruff integration
- Pylint integration
- mypy integration
- Bandit integration
- Unified diagnostic format
- Severity classification
- Diagnostic search and filtering
- Analysis statistics
- Light and dark themes
- English and Russian localization
- Automated test suite

### Security

- Input validation
- Python syntax validation
- File upload validation
- Request size limits
- Rate limiting
- Security HTTP headers
- Restricted subprocess execution
- Analyzer execution timeouts
- Concurrency limits
- Temporary file cleanup

### Fixed

- Invalid Python source handling
- Frontend localization errors
- Diagnostic table layout issues
- Static typing errors
- Known pip vulnerabilities through dependency update

### Testing

- 137 automated tests passed
- 92% Python statement coverage
- Zero mypy errors after fixes
- Pylint score of 9.18/10 before final fixes
- No high or medium severity Bandit findings
  in the recorded audit
- No known dependency vulnerabilities detected
  after pip update

### Known Limitations

- Local deployment only
- No persistent analysis history
- No complete operating system sandbox
- Remaining code quality findings
- Limited diagnostic translation coverage

### Planned

- Cross-analyzer diagnostic comparison
- Diagnostic deduplication
- False positive evaluation
- Performance benchmarking
- Experimental research