import unittest
import settings


class SettingsTimeoutTest(unittest.TestCase):
    def test_http_timeout_default_is_5(self):
        self.assertEqual(settings.HTTP_TIMEOUT, 5)


if __name__ == '__main__':
    unittest.main()
