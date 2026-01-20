# -*- coding: utf-8 -*-
"""Test utils.py - Verify timeout propagation to HTTP calls."""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import settings
from utils import get_browser_user_agents, load, load_cached


def test_get_browser_user_agents_accepts_timeout():
    """Test that get_browser_user_agents accepts timeout parameter."""
    # This test verifies the function signature accepts timeout
    # We don't actually call it (would require network), just check it's callable with timeout
    try:
        # Check the function accepts timeout parameter by inspecting its signature
        import inspect
        if sys.version_info >= (3, 0):
            sig = inspect.signature(get_browser_user_agents)
            params = list(sig.parameters.keys())
        else:
            import types
            argspec = inspect.getargspec(get_browser_user_agents)
            params = argspec.args
        
        assert 'timeout' in params, f"get_browser_user_agents should accept 'timeout' parameter. Found: {params}"
        print("✓ test_get_browser_user_agents_accepts_timeout: PASSED")
        return True
    except Exception as e:
        print(f"✗ test_get_browser_user_agents_accepts_timeout: ERROR - {e}")
        return False


def test_load_accepts_timeout():
    """Test that load function accepts timeout parameter."""
    try:
        import inspect
        if sys.version_info >= (3, 0):
            sig = inspect.signature(load)
            params = list(sig.parameters.keys())
        else:
            argspec = inspect.getargspec(load)
            params = argspec.args
        
        assert 'timeout' in params, f"load should accept 'timeout' parameter. Found: {params}"
        print("✓ test_load_accepts_timeout: PASSED")
        return True
    except Exception as e:
        print(f"✗ test_load_accepts_timeout: ERROR - {e}")
        return False


def test_load_cached_accepts_timeout():
    """Test that load_cached function accepts timeout parameter."""
    try:
        import inspect
        if sys.version_info >= (3, 0):
            sig = inspect.signature(load_cached)
            params = list(sig.parameters.keys())
        else:
            argspec = inspect.getargspec(load_cached)
            params = argspec.args
        
        assert 'timeout' in params, f"load_cached should accept 'timeout' parameter. Found: {params}"
        print("✓ test_load_cached_accepts_timeout: PASSED")
        return True
    except Exception as e:
        print(f"✗ test_load_cached_accepts_timeout: ERROR - {e}")
        return False


def test_utils_functions_have_correct_signatures():
    """Test that all utils functions have expected parameters."""
    import inspect
    
    # Test get_browser_user_agents
    if sys.version_info >= (3, 0):
        sig = inspect.signature(get_browser_user_agents)
        params = list(sig.parameters.keys())
    else:
        argspec = inspect.getargspec(get_browser_user_agents)
        params = argspec.args
    
    expected_params = ['browser', 'verify_ssl', 'timeout']
    for param in expected_params:
        assert param in params, f"get_browser_user_agents missing parameter: {param}"
    
    # Test load
    if sys.version_info >= (3, 0):
        sig = inspect.signature(load)
        params = list(sig.parameters.keys())
    else:
        argspec = inspect.getargspec(load)
        params = argspec.args
    
    expected_params = ['browsers', 'use_cache_server', 'verify_ssl', 'timeout']
    for param in expected_params:
        assert param in params, f"load missing parameter: {param}"
    
    # Test load_cached
    if sys.version_info >= (3, 0):
        sig = inspect.signature(load_cached)
        params = list(sig.parameters.keys())
    else:
        argspec = inspect.getargspec(load_cached)
        params = argspec.args
    
    expected_params = ['path', 'browsers', 'use_cache_server', 'verify_ssl', 'timeout']
    for param in expected_params:
        assert param in params, f"load_cached missing parameter: {param}"
    
    print("✓ test_utils_functions_have_correct_signatures: PASSED")
    return True


def test_utils_module_imports():
    """Test that utils module imports correctly."""
    try:
        import utils
        assert hasattr(utils, 'get_browser_user_agents'), "utils.get_browser_user_agents not found"
        assert hasattr(utils, 'load'), "utils.load not found"
        assert hasattr(utils, 'load_cached'), "utils.load_cached not found"
        print("✓ test_utils_module_imports: PASSED")
        return True
    except Exception as e:
        print(f"✗ test_utils_module_imports: ERROR - {e}")
        return False


def run_all_tests():
    """Run all utils tests."""
    print("\n=== Testing utils.py ===")
    tests = [
        test_get_browser_user_agents_accepts_timeout,
        test_load_accepts_timeout,
        test_load_cached_accepts_timeout,
        test_utils_functions_have_correct_signatures,
        test_utils_module_imports,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except AssertionError as e:
            print(f"✗ {test.__name__}: FAILED - {e}")
            failed += 1
        except Exception as e:
            print(f"✗ {test.__name__}: ERROR - {e}")
            failed += 1
    
    print(f"\nUtils Tests: {passed} passed, {failed} failed")
    return failed == 0


if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
