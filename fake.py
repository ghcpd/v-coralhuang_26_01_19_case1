# -*- coding: utf-8 -*-
"""Main UserAgent class - PROBLEM VERSION with HTTP_TIMEOUT=3."""

from __future__ import absolute_import, unicode_literals

import random
import threading

import settings
from errors import FakeUserAgentError
from log import logger
from utils import load, load_cached


class UserAgent(object):
    """UserAgent class that provides random user agent strings.
    
    PROBLEM VERSION: Uses HTTP_TIMEOUT=3 which causes frequent errors:
    "Error occurred during formatting data. Trying to use fallback server"
    
    User reported that hardcoding HTTP_TIMEOUT to 10 fixes the issue.
    """
    
    def __init__(
        self,
        cache=True,
        use_cache_server=True,
        path=settings.DB,
        fallback=None,
        browsers=['chrome', 'edge', 'internet explorer', 'firefox', 'safari', 'opera'],
        verify_ssl=True,
        safe_attrs=tuple(),
        timeout=None,
    ):
        """Initialize UserAgent.
        
        Args:
            cache (bool): Whether to use cache file
            use_cache_server (bool): Whether to use fallback cache server
            path (str): Path to cache file
            fallback (str): Fallback user agent string
            browsers (list): List of browsers to fetch
            verify_ssl (bool): Whether to verify SSL certificates
            safe_attrs (tuple): Attributes to protect from __getattr__
        """
        self.cache = cache
        self.use_cache_server = use_cache_server
        self.path = path
        self.fallback = fallback
        self.browsers = browsers
        self.verify_ssl = verify_ssl
        self.safe_attrs = safe_attrs
        self.timeout = settings.HTTP_TIMEOUT if timeout is None else timeout
        
        self.data_browsers = None
        self._load_lock = threading.Lock()
        
        # Load data on initialization
        # WARNING PROBLEM: This will often fail with HTTP_TIMEOUT=3!
        try:
            self.load()
        except Exception as exc:
            logger.error(
                'Failed to load user agent data during initialization',
                exc_info=exc,
            )
            if not self.fallback:
                raise
    
    def load(self):
        """Load user agent data from external sources or cache.
        
        PROBLEM: This method frequently fails because:
        1. HTTP_TIMEOUT is only 3 seconds
        2. Always tries external sources first (slow)
        3. On slower hardware, timeouts occur frequently
        
        User sees: "Error occurred during formatting data. Trying to use fallback server"
        """
        try:
            with self._load_lock:
                if self.cache:
                    # Try to use cached data first, but if cache doesn't exist
                    # it will fetch from external source with HTTP_TIMEOUT=3
                    # WARNING PROBLEM: HTTP_TIMEOUT=3 causes frequent failures here!
                    self.data_browsers = load_cached(
                        self.path,
                        self.browsers,
                        use_cache_server=self.use_cache_server,
                        verify_ssl=self.verify_ssl,
                        timeout=self.timeout,
                    )
                else:
                    # Always fetch from external source
                    # WARNING PROBLEM: HTTP_TIMEOUT=3 causes frequent failures here!
                    self.data_browsers = load(
                        self.browsers,
                        use_cache_server=self.use_cache_server,
                        verify_ssl=self.verify_ssl,
                        timeout=self.timeout,
                    )
        except FakeUserAgentError:
            if self.fallback is None:
                raise
            else:
                # Use fallback if loading fails
                logger.warning('Using fallback user agent')
    
    def __getattr__(self, attr):
        """Get a user agent string for a specific browser.
        
        Args:
            attr (str): Browser name (e.g., 'chrome', 'firefox', 'random')
        
        Returns:
            str: User agent string
        """
        if attr in self.safe_attrs:
            raise AttributeError(attr)
        
        try:
            # Get browser name
            if attr == 'random':
                browser = random.choice(list(self.data_browsers.keys()))
            else:
                browser = attr.lower()
            
            # Check if we have data for this browser
            if browser not in self.data_browsers:
                raise FakeUserAgentError(
                    'Unknown browser: {}'.format(browser)
                )
            
            # Return random user agent for this browser
            return random.choice(self.data_browsers[browser])
            
        except Exception as exc:
            logger.error(
                'Error occurred during getting browser: %s, but was suppressed with fallback.',
                attr,
                exc_info=exc,
            )
            
            if self.fallback:
                return self.fallback
            else:
                raise


# Alias for backward compatibility
FakeUserAgent = UserAgent

