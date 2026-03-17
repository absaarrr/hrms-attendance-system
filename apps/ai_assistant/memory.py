"""
Agent Memory System
===================
Session-scoped in-memory store for multi-step agent execution context.
Stores intermediate results between plan steps (e.g. created employee IDs,
task IDs, etc.) so later steps can reference earlier outputs.

Each session gets an isolated namespace keyed by Django session key.
"""
import threading
import time
import logging

logger = logging.getLogger(__name__)

# Thread-safe in-memory store
# Structure: { session_key: { 'data': {k: v}, 'created_at': float, 'ttl': int } }
_STORE: dict = {}
_LOCK = threading.Lock()

DEFAULT_TTL = 3600  # 1 hour


def _cleanup_expired():
    """Remove expired session namespaces."""
    now = time.time()
    with _LOCK:
        expired = [
            k for k, v in _STORE.items()
            if now - v['created_at'] > v['ttl']
        ]
        for k in expired:
            del _STORE[k]


class AgentMemory:
    """
    Scoped memory for a single agent execution session.

    Usage:
        memory = AgentMemory(session_key)
        memory.set('employee_ids', [1, 2, 3])
        ids = memory.get('employee_ids')       # → [1, 2, 3]
        memory.append('employee_ids', 4)       # → [1, 2, 3, 4]
        memory.clear()
    """

    def __init__(self, session_key: str, ttl: int = DEFAULT_TTL):
        self._key = f"agent:{session_key}"
        self._ttl = ttl
        _cleanup_expired()
        with _LOCK:
            if self._key not in _STORE:
                _STORE[self._key] = {
                    'data': {},
                    'created_at': time.time(),
                    'ttl': ttl,
                }

    # ── Core operations ────────────────────────────────────────────────────────

    def set(self, key: str, value) -> None:
        """Store a value under key."""
        with _LOCK:
            _STORE[self._key]['data'][key] = value

    def get(self, key: str, default=None):
        """Retrieve a value by key."""
        with _LOCK:
            return _STORE[self._key]['data'].get(key, default)

    def delete(self, key: str) -> None:
        """Remove a key from memory."""
        with _LOCK:
            _STORE[self._key]['data'].pop(key, None)

    def has(self, key: str) -> bool:
        """Check if a key exists."""
        with _LOCK:
            return key in _STORE[self._key]['data']

    def all(self) -> dict:
        """Return a copy of all stored data."""
        with _LOCK:
            return dict(_STORE[self._key]['data'])

    def clear(self) -> None:
        """Wipe all data for this session."""
        with _LOCK:
            _STORE[self._key]['data'] = {}

    # ── Convenience helpers ────────────────────────────────────────────────────

    def append(self, key: str, value) -> None:
        """Append value to a list stored under key (creates list if absent)."""
        with _LOCK:
            existing = _STORE[self._key]['data'].get(key, [])
            if not isinstance(existing, list):
                existing = [existing]
            existing.append(value)
            _STORE[self._key]['data'][key] = existing

    def extend(self, key: str, values: list) -> None:
        """Extend a list stored under key."""
        with _LOCK:
            existing = _STORE[self._key]['data'].get(key, [])
            if not isinstance(existing, list):
                existing = [existing]
            existing.extend(values)
            _STORE[self._key]['data'][key] = existing

    def increment(self, key: str, by: int = 1) -> int:
        """Increment a counter, returning new value."""
        with _LOCK:
            current = _STORE[self._key]['data'].get(key, 0)
            new_val = current + by
            _STORE[self._key]['data'][key] = new_val
            return new_val

    def snapshot(self) -> dict:
        """Return memory snapshot for debugging / logging."""
        return {
            'session': self._key,
            'data': self.all(),
        }
