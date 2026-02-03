# fake-useragent timeout improvements

## Problem
The library previously used a 3-second HTTP timeout, which caused frequent failures on slower machines and unstable networks. Users requested a higher default and a way to override the timeout per `UserAgent` instance.

## Solution
- Default timeout increased to **5 seconds** (`settings.HTTP_TIMEOUT`).
- `UserAgent` accepts an optional `timeout` argument and passes it through all network calls.
- Utilities now respect the provided timeout when fetching data or falling back to the cache server.

## Usage
```python
from fake import UserAgent

ua_default = UserAgent()            # uses default 5s timeout
ua_custom = UserAgent(timeout=10)   # uses custom 10s timeout
```

## Testing
1. Ensure dependencies are available (standard library only).
2. Run the test suite:
   ```bash
   python run_tests.py
   ```

The tests mock network access, so they run without an internet connection.
