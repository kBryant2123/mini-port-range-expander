# mini-port-range-expander

Expand comma-and-dash port specifications like `80,443,8000-8100` into the set of individual port numbers they denote.

```python
from mini_port_range_expander import expand_ports

ports = expand_ports("80,443,8000-8002")
assert ports == {80, 443, 8000, 8001, 8002}

# Duplicates and overlapping ranges collapse into one set.
assert expand_ports("80,80,79-81") == {79, 80, 81}

# Ranges are inclusive and may be written in either direction.
assert expand_ports("8003-8000") == {8000, 8001, 8002, 8003}
```

## Why this exists

Firewall rules, container manifests, and scan targets are usually written as
a compact port list rather than one entry per port.  Turning that list into
concrete ports is a small task, but the obvious implementation tends to grow
opinions: does `"80,"` mean `{80}` or is it an error?  Is `8003-8000` empty,
an error, or the same as `8000-8003`?  This library picks one answer for each
and sticks to it.

The trade-off is strictness over convenience.  Empty items, signed numbers,
and out-of-range ports raise `ValueError` instead of being skipped or
clamped, because a malformed port list is almost always a configuration bug
that should surface at parse time rather than a request to ignore input.

## API

`expand_ports(spec: str) -> set[int]`

Parses `spec` and returns the set of ports it names.  The grammar is:

```
spec := item ("," item)*
item := port | port "-" port
port := 1..65535
```

Whitespace around items and around the dash is ignored.  Ranges are
inclusive and are normalised so `"8003-8000"` equals `"8000-8003"`.  The
result is a `set`, so duplicates and overlapping ranges are collapsed.

Raises `TypeError` if `spec` is not a `str`, and `ValueError` for any
malformed item, any port outside `1..65535`, or any item that is empty
(including a leading, trailing, or doubled comma).

## The awkward edge

A trailing comma is rejected.  `expand_ports("80,")` raises `ValueError`
rather than returning `{80}`.  That is a deliberate choice: a stray comma in
a configuration file is a typo worth reporting, and silently dropping empty
items makes the same mistake invisible in the next file.
