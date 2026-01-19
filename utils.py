# -*- coding: utf-8 -*-
"""Utils for fake-useragent - PROBLEM VERSION."""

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
    
    FIXED: Now accepts custom timeout parameter.
    
    Args:
        browser (str): Browser name
        verify_ssl (bool): Whether to verify SSL certificates
        timeout (int): HTTP timeout in seconds (default: settings.HTTP_TIMEOUT)
    """
    browser_name = browser.lower()
    
    # Use custom timeout or default from settings
    if timeout is None:
        timeout = settings.HTTP_TIMEOUT
    
    # Try to fetch from primary source
    url = 'https://www.w3schools.com/browsers/browsers_stats.asp'
    
    try:
        logger.debug('Fetching browser data from: %s', url)
        
        request = Request(url)
        request.add_header('User-Agent', 'Mozilla/5.0')
        
        # FIXED: Use custom timeout parameter instead of hardcoded settings.HTTP_TIMEOUT
        if sys.version_info >= (3, 0):
            response = urlopen(
                request, 
                timeout=timeout,  # Now uses custom or default timeout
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
        # WARNING: This error occurs frequently when HTTP_TIMEOUT is too short!
        logger.error(
            'Error occurred during formatting data. Trying to use fallback server',
            exc_info=exc
        )
        raise FakeUserAgentError(
            'Error occurred during formatting data from external source'
        )


def load(browsers, use_cache_server=True, verify_ssl=True, timeout=None):
    """Load browser user agents.
    
    FIXED: Now accepts custom timeout parameter.
    
    Args:
        browsers (list): List of browser names
        use_cache_server (bool): Whether to use fallback cache server
        verify_ssl (bool): Whether to verify SSL certificates
        timeout (int): HTTP timeout in seconds (default: settings.HTTP_TIMEOUT)
    """
    # Use custom timeout or default from settings
    if timeout is None:
        timeout = settings.HTTP_TIMEOUT
    browsers_dict = {}
    
    try:
        # Try to fetch from external website
        for browser_name in browsers:
            browser_name = browser_name.lower().strip()
            
            logger.info('Loading data for browser: %s', browser_name)
            
            # FIXED: Pass custom timeout to get_browser_user_agents
            try:
                browsers_dict[browser_name] = get_browser_user_agents(
                    browser_name,
                    verify_ssl=verify_ssl,
                    timeout=timeout,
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
        
        # Try to use fallback cache server
        # (also with HTTP_TIMEOUT=3 problem!)
        try:
            cache_url = 'https://fake-useragent.herokuapp.com/browsers/0.1.11'
            
            request = Request(cache_url)
            request.add_header('User-Agent', 'Mozilla/5.0')
            
            # FIXED: Use custom timeout parameter
            response = urlopen(
                request,
                timeout=timeout,  # Now uses custom or default timeout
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
    
    FIXED: Now accepts custom timeout parameter and passes it to load().
    
    Args:
        path (str): Path to cache file
        browsers (list): List of browser names
        use_cache_server (bool): Whether to use fallback cache server
        verify_ssl (bool): Whether to verify SSL certificates
        timeout (int): HTTP timeout in seconds (default: settings.HTTP_TIMEOUT)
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
    # FIXED: Pass custom timeout to load function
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

