# -*- coding: utf-8 -*-
"""Test settings.py - Verify HTTP_TIMEOUT default value."""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import settings


def test_http_timeout_default_value():
    """Test that HTTP_TIMEOUT is set to 5 seconds (not 3)."""
    assert hasattr(settings, 'HTTP_TIMEOUT'), "settings.HTTP_TIMEOUT not found"
    assert settings.HTTP_TIMEOUT == 5, f"Expected HTTP_TIMEOUT=5, got {settings.HTTP_TIMEOUT}"
    print("✓ test_http_timeout_default_value: PASSED")
    return True


def test_http_timeout_is_integer():
    """Test that HTTP_TIMEOUT is an integer."""
    assert isinstance(settings.HTTP_TIMEOUT, int), f"HTTP_TIMEOUT should be int, got {type(settings.HTTP_TIMEOUT)}"
    print("✓ test_http_timeout_is_integer: PASSED")
    return True


def test_http_timeout_positive():
    """Test that HTTP_TIMEOUT is positive."""
    assert settings.HTTP_TIMEOUT > 0, f"HTTP_TIMEOUT should be positive, got {settings.HTTP_TIMEOUT}"
    print("✓ test_http_timeout_positive: PASSED")
    return True


def test_settings_module_attributes():
    """Test that all required settings exist."""
    required_attrs = ['DB', 'BROWSERS_COUNT', 'BROWSERS_STATS_PER_BROWSER', 
                      'REPLACEMENTS', 'HTTP_TIMEOUT', 'HTTP_RETRIES']
    for attr in required_attrs:
        assert hasattr(settings, attr), f"settings.{attr} not found"
    print("✓ test_settings_module_attributes: PASSED")
    return True


def run_all_tests():
    """Run all settings tests."""
    print("\n=== Testing settings.py ===")
    tests = [
        test_http_timeout_default_value,
        test_http_timeout_is_integer,
        test_http_timeout_positive,
        test_settings_module_attributes,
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
    
    print(f"\nSettings Tests: {passed} passed, {failed} failed")
    return failed == 0


if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
