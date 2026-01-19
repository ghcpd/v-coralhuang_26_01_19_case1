# -*- coding: utf-8 -*-
"""Integration tests for HTTP_TIMEOUT fix."""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import settings
from fake import UserAgent


def test_integration_default_timeout_flow():
    """Test complete flow with default timeout."""
    # Create UserAgent with default timeout
    ua = UserAgent(cache=False, use_cache_server=False, fallback='Mozilla/5.0')
    
    # Verify timeout is set correctly
    assert ua.timeout == 5, f"Expected default timeout=5, got {ua.timeout}"
    assert ua.timeout == settings.HTTP_TIMEOUT, "UserAgent timeout should match settings"
    
    print("✓ test_integration_default_timeout_flow: PASSED")
    return True


def test_integration_custom_timeout_flow():
    """Test complete flow with custom timeout."""
    custom_timeout = 15
    ua = UserAgent(timeout=custom_timeout, cache=False, use_cache_server=False, fallback='Mozilla/5.0')
    
    # Verify custom timeout is set
    assert ua.timeout == custom_timeout, f"Expected timeout={custom_timeout}, got {ua.timeout}"
    
    print("✓ test_integration_custom_timeout_flow: PASSED")
    return True


def test_integration_multiple_instances():
    """Test that multiple UserAgent instances maintain their own timeout values."""
    # Use fallback to avoid network calls
    ua1 = UserAgent(timeout=5, cache=False, use_cache_server=False, fallback='Mozilla/5.0 UA1')
    ua2 = UserAgent(timeout=10, cache=False, use_cache_server=False, fallback='Mozilla/5.0 UA2')
    ua3 = UserAgent(cache=False, use_cache_server=False, fallback='Mozilla/5.0 UA3')  # default
    
    assert ua1.timeout == 5, f"ua1 should have timeout=5, got {ua1.timeout}"
    assert ua2.timeout == 10, f"ua2 should have timeout=10, got {ua2.timeout}"
    assert ua3.timeout == settings.HTTP_TIMEOUT, f"ua3 should have default timeout"
    
    print("✓ test_integration_multiple_instances: PASSED")
    return True


def test_integration_settings_unchanged():
    """Test that creating UserAgent instances doesn't change global settings."""
    original_timeout = settings.HTTP_TIMEOUT
    
    # Create instances with different timeouts
    ua1 = UserAgent(timeout=20, cache=False, use_cache_server=False, fallback='Mozilla/5.0')
    ua2 = UserAgent(timeout=30, cache=False, use_cache_server=False, fallback='Mozilla/5.0')
    
    # Verify settings.HTTP_TIMEOUT is unchanged
    assert settings.HTTP_TIMEOUT == original_timeout, "settings.HTTP_TIMEOUT should not change"
    assert settings.HTTP_TIMEOUT == 5, "settings.HTTP_TIMEOUT should remain 5"
    
    print("✓ test_integration_settings_unchanged: PASSED")
    return True


def test_integration_fallback_with_timeout():
    """Test that fallback works correctly with custom timeout."""
    fallback_ua = 'Mozilla/5.0 (Custom Fallback)'
    ua = UserAgent(
        timeout=12, 
        cache=False, 
        use_cache_server=False, 
        fallback=fallback_ua
    )
    
    assert ua.timeout == 12, f"Expected timeout=12, got {ua.timeout}"
    assert ua.fallback == fallback_ua, "Fallback should be set correctly"
    
    print("✓ test_integration_fallback_with_timeout: PASSED")
    return True


def test_integration_all_parameters():
    """Test UserAgent with all parameters including timeout."""
    ua = UserAgent(
        cache=False,
        use_cache_server=False,
        path='/tmp/test.json',
        fallback='Mozilla/5.0',
        browsers=['chrome', 'firefox'],
        verify_ssl=True,
        safe_attrs=('foo', 'bar'),
        timeout=25
    )
    
    assert ua.cache == False, "cache should be False"
    assert ua.use_cache_server == False, "use_cache_server should be False"
    assert ua.path == '/tmp/test.json', "path should match"
    assert ua.fallback == 'Mozilla/5.0', "fallback should match"
    assert ua.browsers == ['chrome', 'firefox'], "browsers should match"
    assert ua.verify_ssl == True, "verify_ssl should be True"
    assert ua.safe_attrs == ('foo', 'bar'), "safe_attrs should match"
    assert ua.timeout == 25, "timeout should be 25"
    
    print("✓ test_integration_all_parameters: PASSED")
    return True


def test_integration_backward_compatibility():
    """Test that old code without timeout parameter still works."""
    # Old code that doesn't specify timeout
    ua = UserAgent(
        cache=False,
        use_cache_server=False,
        fallback='Mozilla/5.0'
    )
    
    # Should use default timeout from settings
    assert ua.timeout == settings.HTTP_TIMEOUT, "Should use default timeout"
    assert ua.timeout == 5, "Default timeout should be 5"
    
    print("✓ test_integration_backward_compatibility: PASSED")
    return True


def run_all_tests():
    """Run all integration tests."""
    print("\n=== Integration Tests ===")
    tests = [
        test_integration_default_timeout_flow,
        test_integration_custom_timeout_flow,
        test_integration_multiple_instances,
        test_integration_settings_unchanged,
        test_integration_fallback_with_timeout,
        test_integration_all_parameters,
        test_integration_backward_compatibility,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
        except AssertionError as e:
            print(f"✗ {test.__name__}: FAILED - {e}")
            failed += 1
        except Exception as e:
            print(f"✗ {test.__name__}: ERROR - {e}")
            failed += 1
    
    print(f"\nIntegration Tests: {passed} passed, {failed} failed")
    return failed == 0


if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
