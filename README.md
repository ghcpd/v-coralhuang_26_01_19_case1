# fake-useragent Timeout Fix

## 🚩 Problem
Users experienced frequent timeouts with fake-useragent v0.1.4 resulting in:
> "Error occurred during formatting data. Trying to use fallback server"

**Root cause:** `settings.HTTP_TIMEOUT` was hardcoded to **3 seconds**, which is too short for slower hardware, unstable networks, or slower external sites.

## ✅ What Changed
- 🔧 **Default timeout increased** from **3 → 5 seconds** (`settings.HTTP_TIMEOUT`).
- 🔧 **Configurable timeout** added to `UserAgent`:
  - `ua = UserAgent()` → uses default **5s**
  - `ua = UserAgent(timeout=10)` → uses **10s**
- 🔗 **Timeout propagates** through all HTTP calls (`utils.get_browser_user_agents`, `utils.load`, fallback cache fetch) and caching workflow.
- ♻️ **Backward compatibility** preserved (`FakeUserAgent` alias unchanged; existing params untouched).
- 🧪 **Comprehensive tests** added (no network required; uses mocks).

## 💡 Usage Examples
```python
from fake import UserAgent

# Default timeout (5 seconds)
ua = UserAgent()
print(ua.random)

# Custom timeout (10 seconds)
ua_slow_net = UserAgent(timeout=10)
print(ua_slow_net.chrome)
```

## 🧪 Testing
All tests are offline and mock network calls.

```bash
python run_tests.py
```

**Tests cover:**
- Default timeout value (`settings.HTTP_TIMEOUT == 5`)
- Passing custom timeout via `UserAgent(timeout=...)`
- Timeout propagation to all HTTP calls and fallbacks
- Cache path behavior respecting timeout
- Backward compatibility (`FakeUserAgent` alias), attribute access

## 🔍 Files Modified / Added
- ✏️ `settings.py` — default timeout now 5s
- ✏️ `fake.py` — `UserAgent(timeout=None)` added; propagates to loaders
- ✏️ `utils.py` — all HTTP helpers accept/propagate `timeout`
- 🆕 `tests/` — unit tests for settings, utils, and UserAgent
- 🆕 `run_tests.py` — test runner script
- 🆕 `README.md` — this document

## 🛡️ Notes
- No external dependencies beyond the Python standard library.
- Network access is **not required** for tests (all HTTP calls mocked).
- Python 2/3 compatibility retained; `urlopen` now receives `timeout` in both cases.
- Existing functionality and aliases remain unchanged.
