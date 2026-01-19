import unittest
from unittest import mock

import settings
import fake


class FakeUserAgentTimeoutTest(unittest.TestCase):
    @mock.patch('fake.load_cached')
    def test_useragent_default_timeout_uses_settings(self, mock_load_cached):
        mock_load_cached.return_value = {'chrome': ['UA-1']}

        ua = fake.UserAgent()
        self.assertIsNotNone(ua)

        _, kwargs = mock_load_cached.call_args
        self.assertEqual(kwargs.get('timeout'), settings.HTTP_TIMEOUT)

    @mock.patch('fake.load_cached')
    def test_useragent_custom_timeout_propagates(self, mock_load_cached):
        mock_load_cached.return_value = {'chrome': ['UA-1']}

        ua = fake.UserAgent(timeout=10)
        self.assertIsNotNone(ua)

        _, kwargs = mock_load_cached.call_args
        self.assertEqual(kwargs.get('timeout'), 10)

    @mock.patch('fake.load')
    def test_useragent_cache_disabled_uses_timeout(self, mock_load):
        mock_load.return_value = {'chrome': ['UA-1']}

        ua = fake.UserAgent(cache=False, timeout=8)
        self.assertIsNotNone(ua)

        _, kwargs = mock_load.call_args
        self.assertEqual(kwargs.get('timeout'), 8)

    @mock.patch('fake.load_cached')
    def test_fakeuseragent_alias_preserved(self, mock_load_cached):
        mock_load_cached.return_value = {'chrome': ['UA-1']}

        ua = fake.FakeUserAgent(timeout=6)
        self.assertEqual(kwargs_or_none(mock_load_cached, 'timeout'), 6)

    @mock.patch('fake.load_cached')
    def test_getattr_returns_browser_value(self, mock_load_cached):
        mock_load_cached.return_value = {'chrome': ['UA-1'], 'firefox': ['UA-2']}

        ua = fake.UserAgent(timeout=5)
        self.assertIn(ua.chrome, ['UA-1'])
        self.assertIn(ua.firefox, ['UA-2'])
        # random should pick one of the keys
        self.assertIn(ua.random, ['UA-1', 'UA-2'])


def kwargs_or_none(mock_obj, key):
    if not mock_obj.call_args:
        return None
    return mock_obj.call_args[1].get(key)


if __name__ == '__main__':
    unittest.main()
