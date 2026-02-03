#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Test runner for fake-useragent HTTP_TIMEOUT fix.

This script runs all tests and reports the results.

Usage:
    python run_tests.py

Exit codes:
    0 - All tests passed
    1 - Some tests failed
"""

from __future__ import absolute_import, unicode_literals

import sys
import unittest
import os

# Ensure the current directory is in the path
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)


def run_all_tests():
    """Run all test modules and return results."""
    
    print("=" * 70)
    print("Running fake-useragent HTTP_TIMEOUT Fix Tests")
    print("=" * 70)
    print()
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # List of test modules
    test_modules = [
        'test_settings',
        'test_fake',
        'test_utils',
    ]
    
    # Load tests from each module
    for module_name in test_modules:
        try:
            module_tests = loader.loadTestsFromName(module_name)
            suite.addTests(module_tests)
            print(f"[OK] Loaded tests from: {module_name}")
        except Exception as e:
            print(f"[ERROR] Failed to load tests from {module_name}: {e}")
            return False
    
    print()
    print("-" * 70)
    print("Running tests...")
    print("-" * 70)
    print()
    
    # Run tests with verbosity
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    print()
    print("=" * 70)
    print("Test Summary")
    print("=" * 70)
    print()
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Skipped: {len(result.skipped)}")
    print()
    
    # Print validation criteria check
    print("-" * 70)
    print("Validation Criteria Check")
    print("-" * 70)
    print()
    
    criteria_met = True
    
    # Check 1: settings.HTTP_TIMEOUT is 5
    try:
        import settings
        if settings.HTTP_TIMEOUT == 5:
            print("[PASS] settings.HTTP_TIMEOUT is 5 seconds")
        else:
            print(f"[FAIL] settings.HTTP_TIMEOUT is {settings.HTTP_TIMEOUT}, expected 5")
            criteria_met = False
    except Exception as e:
        print(f"[FAIL] Could not verify settings.HTTP_TIMEOUT: {e}")
        criteria_met = False
    
    # Check 2: UserAgent accepts timeout parameter
    try:
        from fake import UserAgent
        from unittest import mock
        
        with mock.patch.object(UserAgent, 'load', return_value=None):
            ua = UserAgent(timeout=10)
            if ua.timeout == 10:
                print("[PASS] UserAgent accepts timeout parameter")
            else:
                print("[FAIL] UserAgent timeout parameter not working correctly")
                criteria_met = False
    except Exception as e:
        print(f"[FAIL] Could not verify UserAgent timeout parameter: {e}")
        criteria_met = False
    
    # Check 3: Default timeout is 5 seconds
    try:
        from fake import UserAgent
        from unittest import mock
        
        with mock.patch.object(UserAgent, 'load', return_value=None):
            ua = UserAgent()
            if ua.timeout == 5:
                print("[PASS] Default timeout is 5 seconds")
            else:
                print(f"[FAIL] Default timeout is {ua.timeout}, expected 5")
                criteria_met = False
    except Exception as e:
        print(f"[FAIL] Could not verify default timeout: {e}")
        criteria_met = False
    
    # Check 4: Backward compatibility
    try:
        from fake import UserAgent, FakeUserAgent
        from unittest import mock
        
        with mock.patch.object(UserAgent, 'load', return_value=None):
            # Test that all original parameters work
            ua = UserAgent(
                cache=True,
                use_cache_server=True,
                fallback='test',
                browsers=['chrome'],
            )
            if FakeUserAgent is UserAgent:
                print("[PASS] Backward compatibility maintained")
            else:
                print("[FAIL] FakeUserAgent alias missing")
                criteria_met = False
    except Exception as e:
        print(f"[FAIL] Backward compatibility check failed: {e}")
        criteria_met = False
    
    # Check 5: All Python files have no syntax errors
    python_files = ['settings.py', 'fake.py', 'utils.py', 'errors.py', 'log.py']
    all_syntax_ok = True
    for filename in python_files:
        try:
            filepath = os.path.join(current_dir, filename)
            with open(filepath, 'r') as f:
                code = f.read()
            compile(code, filepath, 'exec')
        except SyntaxError as e:
            print(f"[FAIL] Syntax error in {filename}: {e}")
            all_syntax_ok = False
            criteria_met = False
    
    if all_syntax_ok:
        print("[PASS] All Python files have valid syntax")
    
    print()
    print("=" * 70)
    
    # Final result
    if result.wasSuccessful() and criteria_met:
        print("RESULT: ALL TESTS PASSED!")
        print("=" * 70)
        return True
    else:
        print("RESULT: SOME TESTS FAILED OR CRITERIA NOT MET")
        print("=" * 70)
        
        if result.failures:
            print()
            print("Failures:")
            for test, traceback in result.failures:
                print(f"  - {test}: {traceback}")
        
        if result.errors:
            print()
            print("Errors:")
            for test, traceback in result.errors:
                print(f"  - {test}: {traceback}")
        
        return False


if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
