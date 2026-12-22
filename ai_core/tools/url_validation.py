"""Validation helpers for URLs fetched by the research service."""
import ipaddress
import socket
from urllib.parse import urlparse


def is_public_http_url(url: str) -> bool:
    """Return True only for HTTP(S) URLs resolving exclusively to public IPs.

    This rejects localhost, private, link-local, loopback and other special-use
    address ranges to reduce server-side request forgery risk when fetching
    search results or user-supplied links.
    """
    if not isinstance(url, str) or len(url) > 2048:
        return False

    try:
        parsed = urlparse(url.strip())
        if parsed.scheme not in {"http", "https"}:
            return False
        if not parsed.hostname or parsed.username or parsed.password:
            return False

        host = parsed.hostname.rstrip(".").lower()
        if host == "localhost" or host.endswith(".localhost"):
            return False

        port = parsed.port or (443 if parsed.scheme == "https" else 80)
        address_info = socket.getaddrinfo(
            host,
            port,
            type=socket.SOCK_STREAM,
        )
        addresses = {
            ipaddress.ip_address(info[4][0].split("%", 1)[0])
            for info in address_info
        }
        return bool(addresses) and all(address.is_global for address in addresses)
    except (OSError, ValueError):
        return False
