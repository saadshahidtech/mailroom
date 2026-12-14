from urllib.parse import urlparse

PRACTICE_DOMAINS = ("resend.dev", "example.com")
LOCAL_HOSTS = ("localhost", "127.0.0.1")


def check_recipient(email: str) -> str | None:
    """Return the reason this address may not receive practice mail, or None if it may."""
    domain = email.rsplit("@", 1)[-1].lower()
    if "@" not in email or domain not in PRACTICE_DOMAINS:
        allowed = ", ".join("@" + d for d in PRACTICE_DOMAINS)
        return f"{email} is not a practice address. Only {allowed} may receive mail."
    return None


def check_api_url(url: str) -> str | None:
    host = urlparse(url).hostname
    if host not in LOCAL_HOSTS:
        return f"{url} is not the practice server. Mailroom only sends to localhost."
    return None
