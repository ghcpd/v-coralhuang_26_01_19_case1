# -*- coding: utf-8 -*-
"""Tests for settings module.

This module tests that the settings have the correct default values,
particularly the HTTP_TIMEOUT which was increased from 3 to 5 seconds.
"""

from __future__ import absolute_import, unicode_literals

import unittest
import settings


class TestSettings(unittest.TestCase):
    """Test cases for settings module."""
    
    def test_http_timeout_default_value(self):
        """Test that HTTP_TIMEOUT is set to 5 seconds (not 3)."""
        self.assertEqual(
            settings.HTTP_TIMEOUT, 
            5,
            "HTTP_TIMEOUT should be 5 seconds, not 3"
        )
    
    def test_http_timeout_is_numeric(self):
        """Test that HTTP_TIMEOUT is a numeric value."""
        self.assertIsInstance(
            settings.HTTP_TIMEOUT, 
            (int, float),
            "HTTP_TIMEOUT should be a numeric value"
        )
    
    def test_http_timeout_is_positive(self):
        """Test that HTTP_TIMEOUT is a positive value."""
        self.assertGreater(
            settings.HTTP_TIMEOUT, 
            0,
            "HTTP_TIMEOUT should be positive"
        )
    
    def test_http_retries_exists(self):
        """Test that HTTP_RETRIES setting exists."""
        self.assertTrue(
            hasattr(settings, 'HTTP_RETRIES'),
            "HTTP_RETRIES setting should exist"
        )
    
    def test_db_path_exists(self):
        """Test that DB path setting exists."""
        self.assertTrue(
            hasattr(settings, 'DB'),
            "DB setting should exist"
        )
    
    def test_browsers_count_exists(self):
        """Test that BROWSERS_COUNT setting exists."""
        self.assertTrue(
            hasattr(settings, 'BROWSERS_COUNT'),
            "BROWSERS_COUNT setting should exist"
        )
    
    def test_all_exports_defined(self):
        """Test that all exported names are defined."""
        expected_exports = [
            'DB',
            'BROWSERS_COUNT', 
            'BROWSERS_STATS_PER_BROWSER',
            'REPLACEMENTS',
            'HTTP_TIMEOUT',
            'HTTP_RETRIES',
        ]
        for name in expected_exports:
            self.assertTrue(
                hasattr(settings, name),
                f"Setting '{name}' should be defined"
            )


if __name__ == '__main__':
    unittest.main()
