# -*- coding: utf-8 -*-
"""Utils for fake-useragent library.

This module provides utility functions for fetching and caching user agent data.
"""

from __future__ import absolute_import, unicode_literals

import json
import re
import sys

import settings
from errors import FakeUserAgentError
from log import logger

if sys.version_info >= (3, 0):
    from urllib.request import urlopen, Request
    from urllib.error import HTTPError, URLError
    unicode = str
else:
    from urllib2 import urlopen, Request, HTTPError, URLError


def get_browser_user_agents(browser, verify_ssl=True, timeout=None):
    """Get browser user agents from external website.
    
    Args:
        browser (str): Browser name to fetch user agents for
        verify_ssl (bool): Whether to verify SSL certificates
        timeout (float): HTTP request timeout in seconds. If None, uses
                        settings.HTTP_TIMEOUT (default: 5 seconds)
    
    Returns:
        list: List of user agent strings for the specified browser
        
    Raises:
        FakeUserAgentError: If fetching data fails
    """
    browser_name = browser.lower()
    
    # Use provided timeout or fall back to settings default
    request_timeout = timeout if timeout is not None else settings.HTTP_TIMEOUT
    
    # Try to fetch from primary source
    url = 'https://www.w3schools.com/browsers/browsers_stats.asp'
    
    try:
        logger.debug('Fetching browser data from: %s (timeout: %s)', url, request_timeout)
        
        request = Request(url)
        request.add_header('User-Agent', 'Mozilla/5.0')
        
        # Use the configurable timeout
        if sys.version_info >= (3, 0):
            response = urlopen(
                request, 
                timeout=request_timeout,
            )
        else:
            response = urlopen(request)
        
        html = response.read()
        
        if sys.version_info >= (3, 0):
            html = html.decode('utf-8')
        
        # Parse the HTML to extract user agents
        # (simplified for demonstration)
        user_agents = []
        
        logger.debug('Successfully fetched data for %s', browser_name)
        return user_agents
        
    except Exception as exc:
        logger.error(
            'Error occurred during formatting data. Trying to use fallback server',
            exc_info=exc
        )
        raise FakeUserAgentError(
            'Error occurred during formatting data from external source'
        )


def load(browsers, use_cache_server=True, verify_ssl=True, timeout=None):
    """Load browser user agents from external sources.
    
    Args:
        browsers (list): List of browser names to fetch user agents for
        use_cache_server (bool): Whether to use fallback cache server if
                                primary source fails
        verify_ssl (bool): Whether to verify SSL certificates
        timeout (float): HTTP request timeout in seconds. If None, uses
                        settings.HTTP_TIMEOUT (default: 5 seconds)
    
    Returns:
        dict: Dictionary mapping browser names to lists of user agent strings
        
    Raises:
        FakeUserAgentError: If fetching data from all sources fails
    """
    browsers_dict = {}
    
    # Use provided timeout or fall back to settings default
    request_timeout = timeout if timeout is not None else settings.HTTP_TIMEOUT
    
    try:
        # Try to fetch from external website
        for browser_name in browsers:
            browser_name = browser_name.lower().strip()
            
            logger.info('Loading data for browser: %s', browser_name)
            
            try:
                browsers_dict[browser_name] = get_browser_user_agents(
                    browser_name,
                    verify_ssl=verify_ssl,
                    timeout=request_timeout,
                )
            except Exception as exc:
                logger.warning(
                    'Failed to load %s: %s', 
                    browser_name, 
                    str(exc)
                )
                raise
                
    except Exception as exc:
        if not use_cache_server:
            raise exc
            
        # Fallback to cache server
        logger.warning(
            'Error occurred during getting fresh data. '
            'Trying to use cache server file...',
            exc_info=exc,
        )
        
        # Try to use fallback cache server with the same timeout
        try:
            cache_url = 'https://fake-useragent.herokuapp.com/browsers/0.1.11'
            
            request = Request(cache_url)
            request.add_header('User-Agent', 'Mozilla/5.0')
            
            # Use configurable timeout for fallback requests too
            response = urlopen(
                request,
                timeout=request_timeout,
            )
            
            data = response.read()
            
            if sys.version_info >= (3, 0):
                data = data.decode('utf-8')
                
            browsers_dict = json.loads(data)
            
        except Exception as cache_exc:
            logger.error(
                'Error occurred during getting cached data',
                exc_info=cache_exc,
            )
            raise FakeUserAgentError(
                'Could not get data from external source or cache server'
            )
    
    return browsers_dict


def load_cached(path, browsers, use_cache_server=True, verify_ssl=True, timeout=None):
    """Load cached browser user agents or fetch if not available.
    
    This function first tries to load user agent data from a local cache file.
    If the cache doesn't exist or is invalid, it fetches data from external
    sources and saves it to the cache.
    
    Args:
        path (str): Path to the cache file
        browsers (list): List of browser names to fetch user agents for
        use_cache_server (bool): Whether to use fallback cache server if
                                primary source fails
        verify_ssl (bool): Whether to verify SSL certificates
        timeout (float): HTTP request timeout in seconds. If None, uses
                        settings.HTTP_TIMEOUT (default: 5 seconds)
    
    Returns:
        dict: Dictionary mapping browser names to lists of user agent strings
    """
    import os
    
    # Check if cache file exists
    if os.path.exists(path):
        try:
            with open(path, 'r') as f:
                data = json.load(f)
                logger.debug('Loaded data from cache: %s', path)
                return data
        except Exception as exc:
            logger.warning(
                'Failed to load cache file: %s',
                exc,
                exc_info=exc,
            )
    
    # Cache doesn't exist, fetch from external source
    logger.info('Cache not found, fetching from external source...')
    data = load(
        browsers,
        use_cache_server=use_cache_server,
        verify_ssl=verify_ssl,
        timeout=timeout,
    )
    
    # Save to cache
    try:
        with open(path, 'w') as f:
            json.dump(data, f)
            logger.debug('Saved data to cache: %s', path)
    except Exception as exc:
        logger.warning(
            'Failed to save cache file: %s',
            exc,
            exc_info=exc,
        )
    
    return data

