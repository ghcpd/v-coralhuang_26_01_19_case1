# -*- coding: utf-8 -*-
"""Tests for fake module (UserAgent class).

This module tests the UserAgent class, particularly the new timeout
parameter functionality and backward compatibility.
"""

from __future__ import absolute_import, unicode_literals

import unittest
from unittest import mock
import threading

import settings


class TestUserAgentTimeout(unittest.TestCase):
    """Test cases for UserAgent timeout functionality."""
    
    def test_default_timeout_uses_settings(self):
        """Test that UserAgent uses settings.HTTP_TIMEOUT by default."""
        # Import here to avoid circular imports during testing
        from fake import UserAgent
        
        # Mock the load method to avoid actual HTTP requests
        with mock.patch.object(UserAgent, 'load', return_value=None):
            ua = UserAgent()
            self.assertEqual(
                ua.timeout, 
                settings.HTTP_TIMEOUT,
                "Default timeout should be settings.HTTP_TIMEOUT"
            )
            self.assertEqual(
                ua.timeout, 
                5,
                "Default timeout should be 5 seconds"
            )
    
    def test_custom_timeout_is_respected(self):
        """Test that custom timeout parameter is used."""
        from fake import UserAgent
        
        with mock.patch.object(UserAgent, 'load', return_value=None):
            ua = UserAgent(timeout=10)
            self.assertEqual(
                ua.timeout, 
                10,
                "Custom timeout should be 10 seconds"
            )
    
    def test_custom_timeout_various_values(self):
        """Test custom timeout with various values."""
        from fake import UserAgent
        
        test_values = [1, 5, 10, 15, 30, 60, 0.5, 2.5]
        
        for timeout_value in test_values:
            with mock.patch.object(UserAgent, 'load', return_value=None):
                ua = UserAgent(timeout=timeout_value)
                self.assertEqual(
                    ua.timeout, 
                    timeout_value,
                    f"Timeout should be {timeout_value}"
                )
    
    def test_timeout_none_uses_default(self):
        """Test that timeout=None uses default from settings."""
        from fake import UserAgent
        
        with mock.patch.object(UserAgent, 'load', return_value=None):
            ua = UserAgent(timeout=None)
            self.assertEqual(
                ua.timeout, 
                settings.HTTP_TIMEOUT,
                "timeout=None should use settings.HTTP_TIMEOUT"
            )
    
    def test_zero_timeout_is_preserved(self):
        """Test that timeout=0 is preserved (even if not recommended)."""
        from fake import UserAgent
        
        with mock.patch.object(UserAgent, 'load', return_value=None):
            # Note: timeout=0 may not be practical but should be allowed
            ua = UserAgent(timeout=0)
            self.assertEqual(ua.timeout, 0)


class TestUserAgentBackwardCompatibility(unittest.TestCase):
    """Test backward compatibility of UserAgent class."""
    
    def test_existing_parameters_work(self):
        """Test that all existing parameters still work."""
        from fake import UserAgent
        
        with mock.patch.object(UserAgent, 'load', return_value=None):
            # Test all original parameters
            ua = UserAgent(
                cache=False,
                use_cache_server=False,
                path='/tmp/test_cache.json',
                fallback='Mozilla/5.0 Test',
                browsers=['chrome', 'firefox'],
                verify_ssl=False,
                safe_attrs=('test_attr',),
            )
            
            self.assertEqual(ua.cache, False)
            self.assertEqual(ua.use_cache_server, False)
            self.assertEqual(ua.path, '/tmp/test_cache.json')
            self.assertEqual(ua.fallback, 'Mozilla/5.0 Test')
            self.assertEqual(ua.browsers, ['chrome', 'firefox'])
            self.assertEqual(ua.verify_ssl, False)
            self.assertEqual(ua.safe_attrs, ('test_attr',))
    
    def test_existing_parameters_with_timeout(self):
        """Test that existing parameters work alongside new timeout param."""
        from fake import UserAgent
        
        with mock.patch.object(UserAgent, 'load', return_value=None):
            ua = UserAgent(
                cache=True,
                use_cache_server=True,
                fallback='Mozilla/5.0 Fallback',
                timeout=15,
            )
            
            self.assertEqual(ua.cache, True)
            self.assertEqual(ua.use_cache_server, True)
            self.assertEqual(ua.fallback, 'Mozilla/5.0 Fallback')
            self.assertEqual(ua.timeout, 15)
    
    def test_fake_user_agent_alias_exists(self):
        """Test that FakeUserAgent alias still exists for backward compatibility."""
        from fake import FakeUserAgent, UserAgent
        
        self.assertIs(
            FakeUserAgent, 
            UserAgent,
            "FakeUserAgent should be an alias for UserAgent"
        )
    
    def test_no_arguments_works(self):
        """Test that UserAgent can be created with no arguments."""
        from fake import UserAgent
        
        with mock.patch.object(UserAgent, 'load', return_value=None):
            # Should not raise any exception
            ua = UserAgent()
            self.assertIsNotNone(ua)


class TestUserAgentLoadMethod(unittest.TestCase):
    """Test UserAgent load method with timeout propagation."""
    
    def test_load_passes_timeout_to_load_cached(self):
        """Test that load() passes timeout to load_cached()."""
        import utils
        
        # We need to patch utils.load_cached before importing fake
        # so that when UserAgent calls load(), it uses our mock
        original_load_cached = utils.load_cached
        call_kwargs_captured = {}
        
        def mock_load_cached(*args, **kwargs):
            call_kwargs_captured.update(kwargs)
            return {'chrome': ['Mozilla/5.0 Chrome']}
        
        utils.load_cached = mock_load_cached
        
        try:
            # Reload fake to use our patched utils
            import importlib
            import fake
            importlib.reload(fake)
            
            ua = fake.UserAgent(timeout=15, cache=True)
            
            # Verify timeout was passed
            self.assertEqual(
                call_kwargs_captured.get('timeout'), 
                15,
                "Timeout should be passed to load_cached"
            )
        finally:
            utils.load_cached = original_load_cached
    
    def test_load_passes_timeout_to_load(self):
        """Test that load() passes timeout to utils.load() when cache=False."""
        import utils
        
        original_load = utils.load
        call_kwargs_captured = {}
        
        def mock_load(*args, **kwargs):
            call_kwargs_captured.update(kwargs)
            return {'chrome': ['Mozilla/5.0 Chrome']}
        
        utils.load = mock_load
        
        try:
            import importlib
            import fake
            importlib.reload(fake)
            
            ua = fake.UserAgent(timeout=20, cache=False)
            
            # Verify timeout was passed
            self.assertEqual(
                call_kwargs_captured.get('timeout'), 
                20,
                "Timeout should be passed to load"
            )
        finally:
            utils.load = original_load


if __name__ == '__main__':
    unittest.main()
