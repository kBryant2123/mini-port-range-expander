"""Public API for mini-port-range-expander.

Only :func:`expand_ports` is exported.  Keeping the surface tiny makes the
library easy to reason about and avoids leaking internal helpers into the
public namespace.
"""

from .core import expand_ports

__all__ = ["expand_ports"]
