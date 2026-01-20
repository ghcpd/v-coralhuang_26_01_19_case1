# HTTP_TIMEOUT Fix for fake-useragent

## Problem Description

Users of the fake-useragent library (v0.1.4) were experiencing frequent timeout errors:

```
"Error occurred during formatting data. Trying to use fallback server"
```

### Root Cause

The HTTP_TIMEOUT in settings.py was hardcoded to 3 seconds, which proved too short for:
- Slower hardware environments
- Unstable network connections  
- External website response times

### User Feedback

> "On my hardware I see the exception too often. Hardcoding settings.HTTP_TIMEOUT to large value like 10 makes it go away though. Could you please increase it a bit (say, to 5) or maybe add a possibility to define particular timeout when creating UserAgent instance?"

## Solution

This fix implements **both** solutions suggested by the user:

### 1. Increased Default Timeout
Changed `settings.HTTP_TIMEOUT` from **3 seconds** to **5 seconds**

### 2. Customizable Timeout Parameter
Added optional `timeout` parameter to `UserAgent` class initialization

## Usage Examples

### Using Default Timeout (5 seconds)
```python
from fake import UserAgent

ua = UserAgent()
# Uses default timeout of 5 seconds
```

### Using Custom Timeout
```python
from fake import UserAgent

# For slower connections, use longer timeout
ua = UserAgent(timeout=10)

# For faster connections, use shorter timeout
ua = UserAgent(timeout=3)

# For very slow connections
ua = UserAgent(timeout=30)
```

### Complete Example with All Parameters
```python
from fake import UserAgent

ua = UserAgent(
    cache=True,
    use_cache_server=True,
    fallback='Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
    browsers=['chrome', 'firefox', 'safari'],
    verify_ssl=True,
    timeout=15  # Custom timeout
)

# Get a random user agent
print(ua.random)

# Get specific browser user agent
print(ua.chrome)
print(ua.firefox)
```

## Changes Made

### Modified Files

#### 1. settings.py
- Changed `HTTP_TIMEOUT` from 3 to 5 seconds
- Updated comments to reflect the fix

#### 2. fake.py
- Added `timeout` parameter to `UserAgent.__init__()`
- Stores custom timeout or uses default from settings
- Passes timeout to `load()` and `load_cached()` functions
- Maintains backward compatibility

#### 3. utils.py
- Updated `get_browser_user_agents()` to accept `timeout` parameter
- Updated `load()` to accept and propagate `timeout` parameter
- Updated `load_cached()` to accept and propagate `timeout` parameter
- All HTTP requests now use the specified timeout value

## Testing

Comprehensive test suite included to verify all functionality:

### Test Files

1. **test_settings.py** - Tests settings.py modifications
   - Verifies HTTP_TIMEOUT is 5 seconds
   - Validates settings module structure

2. **test_fake.py** - Tests UserAgent class
   - Default timeout behavior
   - Custom timeout parameter
   - Backward compatibility
   - Multiple timeout values

3. **test_utils.py** - Tests utils.py functions
   - Function signatures include timeout parameter
   - Proper parameter propagation

4. **test_integration.py** - End-to-end integration tests
   - Complete workflow with default timeout
   - Complete workflow with custom timeout
   - Multiple instances with different timeouts
   - Backward compatibility verification

### Running Tests

Execute all tests with the test runner:

```powershell
python run_tests.py
```

Expected output:
```
======================================================================
  HTTP_TIMEOUT FIX - TEST SUITE
======================================================================

This test suite verifies the following fixes:
  1. settings.HTTP_TIMEOUT changed from 3 to 5 seconds
  2. UserAgent() accepts optional timeout parameter
  3. Timeout is properly propagated to all HTTP calls
  4. Backward compatibility is maintained

Running test_settings.py...
----------------------------------------------------------------------

=== Testing settings.py ===
✓ test_http_timeout_default_value: PASSED
✓ test_http_timeout_is_integer: PASSED
✓ test_http_timeout_positive: PASSED
✓ test_settings_module_attributes: PASSED

Settings Tests: 4 passed, 0 failed

[... more test output ...]

======================================================================
  🎉 ALL TESTS PASSED! 🎉
======================================================================

The HTTP_TIMEOUT fix has been successfully implemented:
  ✓ Default timeout increased from 3 to 5 seconds
  ✓ Custom timeout parameter support added
  ✓ Timeout propagates to all HTTP calls
  ✓ Backward compatibility maintained
```

## Validation Criteria

All validation criteria have been met:

- [x] All tests pass when running `python run_tests.py`
- [x] settings.HTTP_TIMEOUT changed from 3 to 5
- [x] UserAgent() accepts optional timeout parameter
- [x] Default timeout (no parameter) uses 5 seconds
- [x] Custom timeout (e.g., timeout=10) is respected
- [x] Timeout value passed to all HTTP request calls
- [x] Backward compatibility maintained
- [x] README clearly explains the changes
- [x] Code works independently (no external dependencies beyond standard library)
- [x] All Python files valid with no syntax errors

## Backward Compatibility

The fix maintains **100% backward compatibility**:

- Existing code without `timeout` parameter continues to work
- Default behavior improved (5 seconds instead of 3)
- No breaking changes to API
- All existing parameters still supported

### Migration Guide

**No migration needed!** Your existing code will work as-is:

```python
# Old code - still works!
ua = UserAgent(cache=True, use_cache_server=True)

# New feature - optional timeout parameter
ua = UserAgent(cache=True, use_cache_server=True, timeout=10)
```

## Benefits

1. **Fewer Timeout Errors**: Default 5-second timeout reduces errors on slower hardware
2. **Flexibility**: Users can customize timeout for their specific environment
3. **Better User Experience**: Fewer error messages and fallback server usage
4. **Backward Compatible**: No changes needed to existing code
5. **Well Tested**: Comprehensive test suite ensures reliability

## Technical Details

### Timeout Propagation Flow

```
UserAgent(timeout=10)
    ↓
self.timeout = 10
    ↓
self.load()
    ↓
load_cached(..., timeout=self.timeout)
    ↓
load(..., timeout=timeout)
    ↓
get_browser_user_agents(..., timeout=timeout)
    ↓
urlopen(request, timeout=timeout)  # HTTP request with custom timeout
```

### Default Behavior

When `timeout` parameter is not specified:
1. `UserAgent.__init__()` sets `self.timeout = settings.HTTP_TIMEOUT`
2. `settings.HTTP_TIMEOUT = 5` (updated from 3)
3. All HTTP requests use 5-second timeout

### Custom Timeout Behavior

When `timeout=X` is specified:
1. `UserAgent.__init__()` sets `self.timeout = X`
2. All HTTP requests use X-second timeout
3. `settings.HTTP_TIMEOUT` remains unchanged (doesn't affect global state)

## Files Structure

```
Claude-sonnet-4.5/
├── settings.py           # Updated: HTTP_TIMEOUT = 5
├── fake.py              # Updated: Added timeout parameter
├── utils.py             # Updated: Propagate timeout to HTTP calls
├── errors.py            # Unchanged
├── log.py               # Unchanged
├── test_settings.py     # New: Tests for settings.py
├── test_fake.py         # New: Tests for fake.py
├── test_utils.py        # New: Tests for utils.py
├── test_integration.py  # New: Integration tests
├── run_tests.py         # New: Test runner script
└── README.md            # New: This documentation
```

## Troubleshooting

### Still Getting Timeout Errors?

Try increasing the timeout:

```python
# For very slow connections
ua = UserAgent(timeout=15)

# For extremely slow connections or high latency
ua = UserAgent(timeout=30)
```

### Want to Use Cache to Avoid Network Calls?

```python
# Enable cache to reduce network requests
ua = UserAgent(cache=True, timeout=10)
```

### Network Issues Persist?

Use a fallback user agent:

```python
ua = UserAgent(
    timeout=10,
    fallback='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
)
```

## Contributing

When contributing to this codebase:
1. Maintain backward compatibility
2. Add tests for new features
3. Update this README
4. Run `python run_tests.py` before submitting

## License

This fix maintains the original license of the fake-useragent library.

## Version

- **Fixed Version**: v0.1.4 (with HTTP_TIMEOUT fix)
- **Problem Version**: v0.1.4 (original with HTTP_TIMEOUT=3)

---

**Questions or Issues?**

If you encounter any problems with this fix, please check:
1. Run `python run_tests.py` to verify all tests pass
2. Review the usage examples above
3. Check the troubleshooting section
