# -*- coding: utf-8 -*-
"""Test fake.py - Verify UserAgent accepts timeout parameter."""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import settings
from fake import UserAgent


def test_useragent_default_timeout():
    """Test that UserAgent uses default timeout from settings when not specified."""
    # Create UserAgent without timeout parameter
    ua = UserAgent(cache=False, use_cache_server=False, fallback='Mozilla/5.0')
    
    assert hasattr(ua, 'timeout'), "UserAgent should have timeout attribute"
    assert ua.timeout == settings.HTTP_TIMEOUT, f"Expected timeout={settings.HTTP_TIMEOUT}, got {ua.timeout}"
    print("✓ test_useragent_default_timeout: PASSED")
    return True


def test_useragent_custom_timeout():
    """Test that UserAgent accepts custom timeout parameter."""
    custom_timeout = 10
    ua = UserAgent(timeout=custom_timeout, cache=False, use_cache_server=False, fallback='Mozilla/5.0')
    
    assert hasattr(ua, 'timeout'), "UserAgent should have timeout attribute"
    assert ua.timeout == custom_timeout, f"Expected timeout={custom_timeout}, got {ua.timeout}"
    print("✓ test_useragent_custom_timeout: PASSED")
    return True


def test_useragent_custom_timeout_different_values():
    """Test UserAgent with various custom timeout values."""
    test_values = [1, 5, 10, 15, 30, 60]
    
    for timeout_val in test_values:
        ua = UserAgent(timeout=timeout_val, cache=False, use_cache_server=False, fallback='Mozilla/5.0')
        assert ua.timeout == timeout_val, f"Expected timeout={timeout_val}, got {ua.timeout}"
    
    print("✓ test_useragent_custom_timeout_different_values: PASSED")
    return True


def test_useragent_timeout_zero():
    """Test that UserAgent accepts timeout=0 (explicit zero vs None)."""
    ua = UserAgent(timeout=0, cache=False, use_cache_server=False, fallback='Mozilla/5.0')
    
    assert ua.timeout == 0, f"Expected timeout=0, got {ua.timeout}"
    print("✓ test_useragent_timeout_zero: PASSED")
    return True


def test_useragent_timeout_none_uses_default():
    """Test that UserAgent with timeout=None uses default from settings."""
    ua = UserAgent(timeout=None, cache=False, use_cache_server=False, fallback='Mozilla/5.0')
    
    assert ua.timeout == settings.HTTP_TIMEOUT, f"Expected timeout={settings.HTTP_TIMEOUT}, got {ua.timeout}"
    print("✓ test_useragent_timeout_none_uses_default: PASSED")
    return True


def test_useragent_backward_compatibility():
    """Test that UserAgent works without timeout parameter (backward compatibility)."""
    # This should work without errors (backward compatibility)
    ua = UserAgent(cache=False, use_cache_server=False, fallback='Mozilla/5.0')
    
    assert hasattr(ua, 'timeout'), "UserAgent should have timeout attribute"
    assert ua.timeout == settings.HTTP_TIMEOUT, "Should use default timeout when not specified"
    print("✓ test_useragent_backward_compatibility: PASSED")
    return True


def test_useragent_has_required_attributes():
    """Test that UserAgent has all required attributes."""
    ua = UserAgent(cache=False, use_cache_server=False, fallback='Mozilla/5.0')
    
    required_attrs = ['cache', 'use_cache_server', 'path', 'fallback', 
                      'browsers', 'verify_ssl', 'safe_attrs', 'timeout']
    
    for attr in required_attrs:
        assert hasattr(ua, attr), f"UserAgent should have {attr} attribute"
    
    print("✓ test_useragent_has_required_attributes: PASSED")
    return True


def test_useragent_initialization_with_fallback():
    """Test that UserAgent initializes properly with fallback."""
    fallback_ua = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    ua = UserAgent(cache=False, use_cache_server=False, fallback=fallback_ua, timeout=10)
    
    assert ua.fallback == fallback_ua, "Fallback should be stored"
    assert ua.timeout == 10, "Custom timeout should be stored"
    print("✓ test_useragent_initialization_with_fallback: PASSED")
    return True


def run_all_tests():
    """Run all fake.py tests."""
    print("\n=== Testing fake.py ===")
    tests = [
        test_useragent_default_timeout,
        test_useragent_custom_timeout,
        test_useragent_custom_timeout_different_values,
        test_useragent_timeout_zero,
        test_useragent_timeout_none_uses_default,
        test_useragent_backward_compatibility,
        test_useragent_has_required_attributes,
        test_useragent_initialization_with_fallback,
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
    
    print(f"\nFake Tests: {passed} passed, {failed} failed")
    return failed == 0


if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
