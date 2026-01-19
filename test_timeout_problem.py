# -*- coding: utf-8 -*-
"""Test script demonstrating the HTTP_TIMEOUT=3 problem.

This script demonstrates the issue reported by users:
"Error occurred during formatting data. Trying to use fallback server"

The problem occurs frequently when HTTP_TIMEOUT is set to 3 seconds.
"""

import time
import sys
import os

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(__file__))

import settings
from fake import UserAgent
from errors import FakeUserAgentError
from log import logger

# Enable debug logging to see the problem
logger.setLevel('DEBUG')


def test_with_problem_timeout():
    """Test with HTTP_TIMEOUT=3 (problem version)."""
    print("=" * 60)
    print("TEST 1: Using HTTP_TIMEOUT=3 (PROBLEM VERSION)")
    print("=" * 60)
    print(f"Current HTTP_TIMEOUT: {settings.HTTP_TIMEOUT} seconds")
    print()
    
    # This will often fail with timeout errors
    try:
        start_time = time.time()
        
        # Try to create UserAgent without cache
        # This forces fetching from external source
        ua = UserAgent(cache=False)
        
        elapsed = time.time() - start_time
        print(f"X Failed to demonstrate problem (request completed in {elapsed:.2f}s)")
        print(f"Random UA: {ua.random}")
        
    except FakeUserAgentError as e:
        elapsed = time.time() - start_time
        print(f"OK Problem reproduced! (failed after {elapsed:.2f}s)")
        print(f"Error: {e}")
        print()
        print("This is the exact error users were reporting!")
        print("Message: 'Error occurred during formatting data. Trying to use fallback server'")
    
    except Exception as e:
        elapsed = time.time() - start_time
        print(f"X Unexpected error after {elapsed:.2f}s: {e}")


def test_with_workaround():
    """Test with HTTP_TIMEOUT=10 (user's workaround)."""
    print("\n")
    print("=" * 60)
    print("TEST 2: Using HTTP_TIMEOUT=10 (USER'S WORKAROUND)")
    print("=" * 60)
    
    # Apply user's workaround
    original_timeout = settings.HTTP_TIMEOUT
    settings.HTTP_TIMEOUT = 10
    
    print(f"Changed HTTP_TIMEOUT: {original_timeout} -> {settings.HTTP_TIMEOUT} seconds")
    print()
    
    try:
        start_time = time.time()
        
        # Try again with longer timeout
        ua = UserAgent(cache=False, fallback='Mozilla/5.0 Fallback')
        
        elapsed = time.time() - start_time
        print(f"OK Success! (completed in {elapsed:.2f}s)")
        print(f"Random UA: {ua.random}")
        print()
        print("With HTTP_TIMEOUT=10, the problem goes away!")
        
    except Exception as e:
        elapsed = time.time() - start_time
        print(f"X Still failed after {elapsed:.2f}s: {e}")
    
    finally:
        # Restore original timeout
        settings.HTTP_TIMEOUT = original_timeout


def test_with_fallback():
    """Test with fallback string."""
    print("\n")
    print("=" * 60)
    print("TEST 3: Using FALLBACK (TEMPORARY WORKAROUND)")
    print("=" * 60)
    print(f"HTTP_TIMEOUT: {settings.HTTP_TIMEOUT} seconds")
    print()
    
    fallback_ua = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Fallback UserAgent'
    
    try:
        start_time = time.time()
        
        # Use fallback to avoid errors
        ua = UserAgent(cache=False, fallback=fallback_ua)
        
        elapsed = time.time() - start_time
        
        result = ua.random
        if result == fallback_ua:
            print(f"WARNING Using fallback after {elapsed:.2f}s (data fetch failed)")
            print(f"Fallback UA: {result}")
            print()
            print("This works but user always gets the same fallback UA")
            print("Not ideal for a 'random' user agent library!")
        else:
            print(f"OK Got real UA after {elapsed:.2f}s")
            print(f"Random UA: {result}")
        
    except Exception as e:
        elapsed = time.time() - start_time
        print(f"X Failed after {elapsed:.2f}s: {e}")


def print_summary():
    """Print summary of the problem."""
    print("\n")
    print("=" * 60)
    print("SUMMARY OF THE PROBLEM")
    print("=" * 60)
    print()
    print("Issue Report:")
    print("-" * 60)
    print("User says:")
    print('  "I see the exception "Error occurred during formatting data.')
    print('   Trying to use fallback server" too often."')
    print()
    print('  "Hardcoding to large value like 10 makes it go away though."')
    print()
    print('  "Could you please increase it a bit (say, to 5) or maybe')
    print('   add a possibility to define particular timeout when creating')
    print('   UserAgent instance?"')
    print()
    print("Root Cause:")
    print("-" * 60)
    print(f"  * Current HTTP_TIMEOUT: {settings.HTTP_TIMEOUT} seconds")
    print("  * On slower hardware, 3 seconds is often not enough")
    print("  * External website requests frequently timeout")
    print("  * Fallback server requests also timeout")
    print("  * Users see frequent errors during initialization")
    print()
    print("Suggested Solutions:")
    print("-" * 60)
    print("  1. Increase default HTTP_TIMEOUT to 5 seconds")
    print("  2. Allow users to specify timeout in UserAgent(__init__)")
    print("     Example: UserAgent(timeout=10)")
    print()
    print("Impact:")
    print("-" * 60)
    print("  * Library appears unreliable on slower connections")
    print("  * Users must hardcode workarounds")
    print("  * Poor user experience")
    print("=" * 60)


if __name__ == '__main__':
    print("\n")
    print("+" + "=" * 58 + "+")
    print("|  HTTP_TIMEOUT PROBLEM DEMONSTRATION (v0.1.4)            |")
    print("+" + "=" * 58 + "+")
    print()
    print("This script demonstrates the HTTP timeout problem that users")
    print("reported in the issue.")
    print()
    
    # Run tests
    test_with_problem_timeout()
    test_with_workaround()
    test_with_fallback()
    print_summary()
    
    print("\n[End of tests]")

