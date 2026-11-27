# Static Code Analysis — Issue Log

## Project

Insurance Premium Calculator

## Tools Used

- Pylint
- Bandit
- Flake8

## Issues Identified and Fixed

| Issue | Type | Location | Description | Fix Approach |
| --- | --- | --- | --- | --- |
| Unsafe archive extraction | Security | `import_claim_documents()` | Malicious archive paths or special files could compromise the extraction directory. | Validated archive paths, rejected unsafe member types and duplicate targets, and limited archive size and entry count. |
| Unverified SSL connection | Security | `fetch_rates()` | Disabling certificate verification can expose HTTPS traffic to interception. | Used `HTTPSConnection` with standard certificate verification enabled. |
| Hardcoded authorisation token | Security | `UNDERWRITER_TOKEN` configuration | A secret stored directly in source code could be exposed. | Read the token from the `UNDERWRITER_TOKEN` environment variable and fail safely if missing. |
| Unsafe XML parsing | Security | `import_policies()` | Untrusted XML may contain malicious input. | Used `defusedxml` and handled XML parsing errors explicitly. |
| Mutable default argument | Code quality / Bug | `calculate_premium()` | A mutable default list can be shared between calls. | Changed the default to `None` and initialise a new list inside the function. |
| File resource handling | Code quality | `save_quote()` | File resources should be closed reliably. | Used a context manager and specified UTF-8 encoding. |
| Policy number generation | Security | `policy_number()` | Predictable random values may make identifiers easier to guess. | Used Python's `secrets` module. |
| Python style and naming | Style | Throughout the file | Naming and formatting issues reduce readability and consistency. | Used snake_case function names, docstrings, consistent formatting and the Flake8 corrections. |

## Verification

- Ran the original program before making modifications.
- Saved baseline reports for Pylint, Bandit and Flake8.
- Ran the corrected program successfully.
- Generated and reviewed final reports.

- **Pylint final score:** 10.00/10
- **Bandit remaining findings:** No issues identified.
- **Flake8 remaining violations:** None reported.
