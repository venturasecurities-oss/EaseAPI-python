"""IPv4/IPv6 selection for the EaseApi clients.

Both clients connect over IPv4 by default (``enable_ipv6=False``). With
``enable_ipv6=True`` name resolution is left to the operating system, so IPv6
is used whenever it is available (dual stack).

Only the thread that is connecting is affected; other threads of the
application keep the operating system's default behaviour.
"""

import contextlib
import socket
import threading

_state = threading.local()


def _getaddrinfo(host, port, family=0, type=0, proto=0, flags=0,
                 _default=socket.getaddrinfo):
    """socket.getaddrinfo(), IPv4-only for threads that asked for it."""
    name = host.decode() if isinstance(host, bytes) else (host or "")
    if getattr(_state, "ipv4_only", False) and family == socket.AF_UNSPEC \
            and ":" not in name:
        family = socket.AF_INET
    return _default(host, port, family, type, proto, flags)


@contextlib.contextmanager
def ipv4_only(enabled=True):
    """Resolve host names to IPv4 only for the duration of the block."""
    if not enabled:
        yield
        return
    previous = getattr(_state, "ipv4_only", False)
    _state.ipv4_only = True
    try:
        yield
    finally:
        _state.ipv4_only = previous


socket.getaddrinfo = _getaddrinfo
