# -*- coding: utf-8 -*-
"""Tests for utils module.

This module tests the utility functions, particularly the timeout
parameter propagation to HTTP requests.
"""

from __future__ import absolute_import, unicode_literals

import json
import os
import sys
import tempfile
import unittest
from unittest import mock

import settings


class TestGetBrowserUserAgentsTimeout(unittest.TestCase):
    """Test timeout handling in get_browser_user_agents."""
    
    def test_uses_custom_timeout(self):
        """Test that custom timeout is passed to urlopen."""
        from utils import get_browser_user_agents
        
        # Mock urlopen to capture the timeout parameter
        mock_response = mock.MagicMock()
        mock_response.read.return_value = b'<html>test</html>'
        
        with mock.patch('utils.urlopen', return_value=mock_response) as mock_urlopen:
            try:
                get_browser_user_agents('chrome', timeout=15)
            except Exception:
                pass  # May fail due to parsing, but we just need to check urlopen call
            
            # Verify urlopen was called with the custom timeout
            mock_urlopen.assert_called_once()
            call_args = mock_urlopen.call_args
            self.assertEqual(
                call_args[1].get('timeout'), 
                15,
                "Custom timeout should be passed to urlopen"
            )
    
    def test_uses_default_timeout_when_none(self):
        """Test that settings.HTTP_TIMEOUT is used when timeout is None."""
        from utils import get_browser_user_agents
        
        mock_response = mock.MagicMock()
        mock_response.read.return_value = b'<html>test</html>'
        
        with mock.patch('utils.urlopen', return_value=mock_response) as mock_urlopen:
            try:
                get_browser_user_agents('chrome', timeout=None)
            except Exception:
                pass
            
            mock_urlopen.assert_called_once()
            call_args = mock_urlopen.call_args
            self.assertEqual(
                call_args[1].get('timeout'), 
                settings.HTTP_TIMEOUT,
                "Default timeout should be settings.HTTP_TIMEOUT"
            )
    
    def test_default_is_5_seconds(self):
        """Test that default timeout is 5 seconds."""
        from utils import get_browser_user_agents
        
        mock_response = mock.MagicMock()
        mock_response.read.return_value = b'<html>test</html>'
        
        with mock.patch('utils.urlopen', return_value=mock_response) as mock_urlopen:
            try:
                get_browser_user_agents('chrome')
            except Exception:
                pass
            
            mock_urlopen.assert_called_once()
            call_args = mock_urlopen.call_args
            self.assertEqual(
                call_args[1].get('timeout'), 
                5,
                "Default timeout should be 5 seconds"
            )


class TestLoadTimeout(unittest.TestCase):
    """Test timeout handling in load function."""
    
    def test_passes_timeout_to_get_browser_user_agents(self):
        """Test that load passes timeout to get_browser_user_agents."""
        from utils import load
        
        with mock.patch('utils.get_browser_user_agents') as mock_get:
            mock_get.return_value = ['Mozilla/5.0 Chrome']
            
            load(['chrome'], use_cache_server=False, timeout=25)
            
            mock_get.assert_called_once()
            call_args = mock_get.call_args
            self.assertEqual(
                call_args[1].get('timeout'), 
                25,
                "Timeout should be passed to get_browser_user_agents"
            )
    
    def test_uses_timeout_for_fallback_cache_server(self):
        """Test that timeout is used for fallback cache server requests."""
        from utils import load
        
        mock_response = mock.MagicMock()
        mock_response.read.return_value = json.dumps({'chrome': ['UA1']}).encode()
        
        with mock.patch('utils.get_browser_user_agents', side_effect=Exception('Test error')):
            with mock.patch('utils.urlopen', return_value=mock_response) as mock_urlopen:
                try:
                    load(['chrome'], use_cache_server=True, timeout=30)
                except Exception:
                    pass
                
                # Check that fallback used the same timeout
                if mock_urlopen.called:
                    call_args = mock_urlopen.call_args
                    self.assertEqual(
                        call_args[1].get('timeout'), 
                        30,
                        "Fallback cache server should use same timeout"
                    )


class TestLoadCachedTimeout(unittest.TestCase):
    """Test timeout handling in load_cached function."""
    
    def test_passes_timeout_to_load_when_cache_missing(self):
        """Test that load_cached passes timeout to load when cache is missing."""
        from utils import load_cached
        
        with tempfile.TemporaryDirectory() as tmpdir:
            cache_path = os.path.join(tmpdir, 'nonexistent_cache.json')
            
            with mock.patch('utils.load') as mock_load:
                mock_load.return_value = {'chrome': ['Mozilla/5.0']}
                
                load_cached(
                    cache_path,
                    ['chrome'],
                    use_cache_server=True,
                    verify_ssl=True,
                    timeout=35,
                )
                
                mock_load.assert_called_once()
                call_kwargs = mock_load.call_args[1]
                self.assertEqual(
                    call_kwargs.get('timeout'), 
                    35,
                    "Timeout should be passed to load"
                )
    
    def test_does_not_use_timeout_when_cache_exists(self):
        """Test that timeout is not needed when cache file exists."""
        from utils import load_cached
        
        with tempfile.TemporaryDirectory() as tmpdir:
            cache_path = os.path.join(tmpdir, 'test_cache.json')
            
            # Create a cache file
            cache_data = {'chrome': ['Mozilla/5.0 Cached']}
            with open(cache_path, 'w') as f:
                json.dump(cache_data, f)
            
            with mock.patch('utils.load') as mock_load:
                result = load_cached(
                    cache_path,
                    ['chrome'],
                    timeout=40,
                )
                
                # load should not be called when cache exists
                mock_load.assert_not_called()
                
                # Result should come from cache
                self.assertEqual(result, cache_data)


class TestTimeoutPropagationIntegration(unittest.TestCase):
    """Integration tests for timeout propagation through the call chain."""
    
    def test_full_propagation_chain(self):
        """Test timeout propagates from UserAgent to urlopen."""
        from fake import UserAgent
        
        mock_response = mock.MagicMock()
        mock_response.read.return_value = b'<html>test</html>'
        
        # We need to mock at the lowest level to verify propagation
        with mock.patch('utils.urlopen', return_value=mock_response) as mock_urlopen:
            with mock.patch('os.path.exists', return_value=False):
                try:
                    # This will fail in parsing, but we can check urlopen call
                    ua = UserAgent(timeout=42, cache=True)
                except Exception:
                    pass
                
                if mock_urlopen.called:
                    call_args = mock_urlopen.call_args
                    self.assertEqual(
                        call_args[1].get('timeout'),
                        42,
                        "Timeout should propagate from UserAgent to urlopen"
                    )


class TestTimeoutEdgeCases(unittest.TestCase):
    """Test edge cases for timeout handling."""
    
    def test_float_timeout(self):
        """Test that float timeout values work."""
        from utils import get_browser_user_agents
        
        mock_response = mock.MagicMock()
        mock_response.read.return_value = b'<html>test</html>'
        
        with mock.patch('utils.urlopen', return_value=mock_response) as mock_urlopen:
            try:
                get_browser_user_agents('chrome', timeout=2.5)
            except Exception:
                pass
            
            call_args = mock_urlopen.call_args
            self.assertEqual(call_args[1].get('timeout'), 2.5)
    
    def test_large_timeout(self):
        """Test that large timeout values work."""
        from utils import get_browser_user_agents
        
        mock_response = mock.MagicMock()
        mock_response.read.return_value = b'<html>test</html>'
        
        with mock.patch('utils.urlopen', return_value=mock_response) as mock_urlopen:
            try:
                get_browser_user_agents('chrome', timeout=300)
            except Exception:
                pass
            
            call_args = mock_urlopen.call_args
            self.assertEqual(call_args[1].get('timeout'), 300)


if __name__ == '__main__':
    unittest.main()
