"""Expand comma-and-dash port specifications into individual port numbers.

The accepted grammar is deliberately narrow:

    spec    := item ("," item)*
    item    := port | port "-" port
    port    := 1..65535

Whitespace around items and around the dash is ignored.  Empty items (for
example a trailing comma) are rejected rather than silently skipped, because
silently accepting ``"80,"`` hides typos in configuration files.  Ranges may
be written low-high or high-low; both produce the same closed interval, which
matches how operators usually describe port windows.
"""

from __future__ import annotations

__all__ = ["expand_ports"]

_MIN_PORT = 1
_MAX_PORT = 65535


def _parse_port(text: str, original: str) -> int:
    """Parse a single decimal port number.

    ``int()`` accepts leading ``+``/``-`` signs and underscores, so we reject
    anything that is not purely digits before converting.  This keeps the
    error messages honest and prevents ``"+80"`` from sneaking through.
    """
    if not text or not text.isdigit():
        raise ValueError(f"invalid port {text!r} in {original!r}")
    value = int(text)
    if not (_MIN_PORT <= value <= _MAX_PORT):
        raise ValueError(
            f"port {value} out of range {_MIN_PORT}-{_MAX_PORT} in {original!r}"
        )
    return value


def expand_ports(spec: str) -> set[int]:
    """Expand *spec* into the set of ports it denotes.

    The return type is a set because the input may name the same port more
    than once (``"80,80"`` or overlapping ranges) and callers almost always
    want deduplication.  Callers that need ordering can wrap the result in
    ``sorted()``.

    Raises ``ValueError`` for malformed input, out-of-range ports, or a range
    whose endpoints are not in ``1..65535``.
    """
    if not isinstance(spec, str):
        raise TypeError(f"spec must be a str, got {type(spec).__name__}")

    ports: set[int] = set()
    for raw_item in spec.split(","):
        item = raw_item.strip()
        if not item:
            raise ValueError(f"empty item in {spec!r}")

        if "-" in item:
            parts = item.split("-")
            if len(parts) != 2:
                raise ValueError(f"invalid range {item!r} in {spec!r}")
            start_text, end_text = (part.strip() for part in parts)
            start = _parse_port(start_text, spec)
            end = _parse_port(end_text, spec)
            if start > end:
                start, end = end, start
            ports.update(range(start, end + 1))
        else:
            ports.add(_parse_port(item, spec))

    return ports
