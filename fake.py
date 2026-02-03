# -*- coding: utf-8 -*-
"""Main UserAgent class for fake-useragent library.

This module provides the UserAgent class that generates random user agent strings.
"""

from __future__ import absolute_import, unicode_literals

import random
import threading

import settings
from errors import FakeUserAgentError
from log import logger
from utils import load, load_cached


class UserAgent(object):
    """UserAgent class that provides random user agent strings.
    
    This class fetches user agent data from external sources and provides
    methods to get random user agent strings for different browsers.
    
    Args:
        cache (bool): Whether to use cache file. Default: True
        use_cache_server (bool): Whether to use fallback cache server. Default: True
        path (str): Path to cache file. Default: settings.DB
        fallback (str): Fallback user agent string. Default: None
        browsers (list): List of browsers to fetch. Default: common browsers
        verify_ssl (bool): Whether to verify SSL certificates. Default: True
        safe_attrs (tuple): Attributes to protect from __getattr__. Default: ()
        timeout (float): HTTP request timeout in seconds. Default: settings.HTTP_TIMEOUT (5)
    
    Example:
        >>> ua = UserAgent()  # Uses default timeout (5 seconds)
        >>> ua = UserAgent(timeout=10)  # Uses custom timeout (10 seconds)
        >>> print(ua.chrome)  # Get random Chrome user agent
        >>> print(ua.random)  # Get random user agent from any browser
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
            timeout (float): HTTP request timeout in seconds. If None, uses
                           settings.HTTP_TIMEOUT (default: 5 seconds)
        """
        self.cache = cache
        self.use_cache_server = use_cache_server
        self.path = path
        self.fallback = fallback
        self.browsers = browsers
        self.verify_ssl = verify_ssl
        self.safe_attrs = safe_attrs
        
        # Use custom timeout if provided, otherwise use default from settings
        self.timeout = timeout if timeout is not None else settings.HTTP_TIMEOUT
        
        self.data_browsers = None
        self._load_lock = threading.Lock()
        
        # Load data on initialization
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
        
        This method loads user agent data either from a local cache file
        or from external sources if cache is not available or disabled.
        The timeout parameter specified during UserAgent initialization
        is used for all HTTP requests.
        """
        try:
            with self._load_lock:
                if self.cache:
                    # Try to use cached data first, fetch if cache doesn't exist
                    self.data_browsers = load_cached(
                        self.path,
                        self.browsers,
                        use_cache_server=self.use_cache_server,
                        verify_ssl=self.verify_ssl,
                        timeout=self.timeout,
                    )
                else:
                    # Always fetch from external source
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

