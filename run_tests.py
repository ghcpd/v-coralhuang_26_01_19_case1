# -*- coding: utf-8 -*-
"""
Run all tests for the HTTP_TIMEOUT fix.

This script executes all test files and provides a comprehensive report.
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def print_header(title):
    """Print a formatted header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def run_test_file(test_file):
    """Run a single test file and return success status."""
    print(f"\nRunning {test_file}...")
    print("-" * 70)
    
    try:
        # Import and run the test module
        module_name = test_file.replace('.py', '')
        test_module = __import__(module_name)
        
        if hasattr(test_module, 'run_all_tests'):
            success = test_module.run_all_tests()
            return success
        else:
            print(f"Warning: {test_file} does not have run_all_tests() function")
            return False
    except Exception as e:
        print(f"Error running {test_file}: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests and report results."""
    print_header("HTTP_TIMEOUT FIX - TEST SUITE")
    print("\nThis test suite verifies the following fixes:")
    print("  1. settings.HTTP_TIMEOUT changed from 3 to 5 seconds")
    print("  2. UserAgent() accepts optional timeout parameter")
    print("  3. Timeout is properly propagated to all HTTP calls")
    print("  4. Backward compatibility is maintained")
    
    # List of test files to run
    test_files = [
        'test_settings.py',
        'test_fake.py',
        'test_utils.py',
        'test_integration.py',
    ]
    
    # Track results
    results = {}
    
    # Run each test file
    for test_file in test_files:
        success = run_test_file(test_file)
        results[test_file] = success
    
    # Print summary
    print_header("TEST SUMMARY")
    
    total_tests = len(test_files)
    passed_tests = sum(1 for success in results.values() if success)
    failed_tests = total_tests - passed_tests
    
    print("\nResults by test file:")
    for test_file, success in results.items():
        status = "✓ PASSED" if success else "✗ FAILED"
        print(f"  {test_file:30s} {status}")
    
    print(f"\nOverall: {passed_tests}/{total_tests} test files passed")
    
    if failed_tests == 0:
        print("\n" + "=" * 70)
        print("  🎉 ALL TESTS PASSED! 🎉")
        print("=" * 70)
        print("\nThe HTTP_TIMEOUT fix has been successfully implemented:")
        print("  ✓ Default timeout increased from 3 to 5 seconds")
        print("  ✓ Custom timeout parameter support added")
        print("  ✓ Timeout propagates to all HTTP calls")
        print("  ✓ Backward compatibility maintained")
        print("\nYou can now use:")
        print("  ua = UserAgent()              # Uses default 5 second timeout")
        print("  ua = UserAgent(timeout=10)    # Uses custom 10 second timeout")
        return 0
    else:
        print("\n" + "=" * 70)
        print(f"  ⚠️  {failed_tests} TEST FILE(S) FAILED")
        print("=" * 70)
        print("\nPlease review the errors above and fix any issues.")
        return 1


if __name__ == '__main__':
    exit_code = main()
    sys.exit(exit_code)
