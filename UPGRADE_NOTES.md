# Dependency & Runtime Upgrade Notes

Current environment is kept on Python 3.9.1 and Django 4.2.30 for active development momentum. Plan a dedicated upgrade pass in a fresh virtual environment before production deployment.

## Key Targets to Address Later
- **Python runtime:** Upgrade from Python 3.9.1 (EOL) to a supported Python release (such as Python 3.12 or 3.13) in a new virtual environment.
- **Django:** Upgrade from Django 4.2.30 (EOL) to **Django 5.2 LTS** once on Python 3.10+.
- **Pillow:** Upgrade from `11.3.0` to a current release (`13.x` or newer) alongside the Python/Django upgrade to clear image-handling advisories.
- **django-tagulous & supporting packages:** Verify `django-tagulous` (`1.1.0` -> `2.x` or compatible release) with Django 5.2 LTS, and refresh helper dependencies (`python-dotenv`, `requests`, `urllib3`, `sqlparse`, etc.).
