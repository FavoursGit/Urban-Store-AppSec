# Security changes

CSRF tokens are required for all POST requests. Login and registration are limited to 10 attempts per IP per five minutes per process. New passwords require 12–128 characters. Existing password hashes and ownership checks are preserved. Session cookies are HttpOnly and SameSite=Lax, with a 30-minute rolling lifetime. Security headers and input limits are enabled. SQLite checkout writers acquire an immediate transaction lock.

## Run locally
Install dependencies with `python -m pip install -r requirements.txt`, run `python setup_demo.py` for a fresh demo database (choose passwords of at least 12 characters), then `python app.py`. For HTTPS deployment set `HTTPS_ONLY=1` and a strong persistent `SECRET_KEY` environment variable; do not enable HTTPS_ONLY for plain HTTP local testing. Use a shared rate limiter for multiple workers. The original dependency pins have not been independently verified.

## Verification
Python syntax and HTML form token coverage checked. Runtime tests and DAST were not run because Flask dependencies were unavailable in the build environment and package installation could not reach the network. Test legitimate login, registration, cart, checkout and administrator flows; also test missing CSRF tokens (400), customer access to admin (403), another customer's order/cart IDs (404), and login throttling (429). This is not a production security certification.
