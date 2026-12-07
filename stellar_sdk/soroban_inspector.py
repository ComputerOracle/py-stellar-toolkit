"""Lightweight pure-Python helpers for inspecting Soroban footprints and events."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Mapping
from typing import Any

__all__ = ["format_diagnostic_event", "summarize_footprint"]


def _get_field(obj: Any, name: str, default: Any = None) -> Any:
    if isinstance(obj, Mapping):
        return obj.get(name, default)
    return getattr(obj, name, default)


def _ledger_key_type(key: Any) -> str:
    """Return a normalized Soroban ledger key type name."""
    if isinstance(key, Mapping):
        for candidate in ("type", "key_type", "ledger_entry_type"):
            val = key.get(candidate)
            if val is not None:
                return str(val).lower()
        for candidate in ("contract_data", "contract_code", "account", "trustline"):
            if candidate in key and key[candidate] is not None:
                return candidate
        return "other"

    key_type = getattr(key, "type", None)
    if key_type is not None:
        name = getattr(key_type, "name", str(key_type))
        return str(name).lower()

    for candidate in ("contract_data", "contract_code", "account", "trustline"):
        if getattr(key, candidate, None) is not None:
            return candidate
    return "other"


def _normalize_keys(items: Any) -> list[Any]:
    if items is None:
        return []
    if isinstance(items, Iterable) and not isinstance(items, (str, bytes, Mapping)):
        return list(items)
    return [items]


def summarize_footprint(footprint: Any) -> dict[str, Any]:
    """Summarize a Soroban transaction footprint's read-only and read-write ledger keys.

    Accepts either a mapping (e.g. JSON RPC payload) or an XDR ``LedgerFootprint``
    object exposing ``read_only`` and ``read_write`` attributes.
    """
    inner = _get_field(footprint, "footprint", footprint)
    read_only = _normalize_keys(_get_field(inner, "read_only", []))
    read_write = _normalize_keys(_get_field(inner, "read_write", []))

    ro_types = dict(Counter(_ledger_key_type(k) for k in read_only))
    rw_types = dict(Counter(_ledger_key_type(k) for k in read_write))

    return {
        "read_only_count": len(read_only),
        "read_write_count": len(read_write),
        "total_keys": len(read_only) + len(read_write),
        "read_only_types": ro_types,
        "read_write_types": rw_types,
    }


def _normalize_value(value: Any) -> Any:
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, Mapping):
        return {str(k): _normalize_value(v) for k, v in value.items()}
    if isinstance(value, Iterable) and not isinstance(value, (bytes, bytearray)):
        return [_normalize_value(item) for item in value]
    if hasattr(value, "to_xdr"):
        return str(value)
    return repr(value)


def format_diagnostic_event(event: Any) -> dict[str, Any]:
    """Format a Soroban contract or diagnostic event into a readable Python dict."""
    contract_id = _get_field(event, "contract_id", _get_field(event, "contractId"))
    event_type = _get_field(event, "type", "contract")
    if hasattr(event_type, "name"):
        event_type = str(event_type.name).lower()
    else:
        event_type = str(event_type).lower()

    raw_topics = _get_field(event, "topics", _get_field(event, "topic"))
    if raw_topics is None:
        topics: list[Any] = []
    elif isinstance(raw_topics, Iterable) and not isinstance(raw_topics, (str, bytes, Mapping)):
        topics = [_normalize_value(t) for t in raw_topics]
    else:
        topics = [_normalize_value(raw_topics)]

    data = _normalize_value(_get_field(event, "data", _get_field(event, "value")))
    in_successful = _get_field(
        event,
        "in_successful_contract_call",
        _get_field(event, "inSuccessfulContractCall", True),
    )

    return {
        "contract_id": str(contract_id) if contract_id is not None else None,
        "type": event_type,
        "topics": topics,
        "data": data,
        "in_successful_contract_call": bool(in_successful),
    }
