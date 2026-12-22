import socket

from ai_core.tools.url_validation import is_public_http_url


def _public_address_info(*args, **kwargs):
    return [
        (
            socket.AddressFamily.AF_INET,
            socket.SocketKind.SOCK_STREAM,
            6,
            "",
            ("8.8.8.8", 443),
        )
    ]


def _private_address_info(*args, **kwargs):
    return [
        (
            socket.AddressFamily.AF_INET,
            socket.SocketKind.SOCK_STREAM,
            6,
            "",
            ("192.168.1.10", 443),
        )
    ]


def test_public_https_url_is_allowed(monkeypatch):
    monkeypatch.setattr(socket, "getaddrinfo", _public_address_info)

    assert is_public_http_url("https://example.com/page") is True


def test_private_ip_resolution_is_rejected(monkeypatch):
    monkeypatch.setattr(socket, "getaddrinfo", _private_address_info)

    assert is_public_http_url("https://example.com/page") is False


def test_localhost_is_rejected_without_dns(monkeypatch):
    def fail_if_called(*args, **kwargs):
        raise AssertionError("DNS should not be queried for localhost")

    monkeypatch.setattr(socket, "getaddrinfo", fail_if_called)

    assert is_public_http_url("http://localhost:8000") is False
