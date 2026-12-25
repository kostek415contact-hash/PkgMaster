import unittest
from pkgmaster.core import news, profiles

class ExtrasTest(unittest.TestCase):
    def test_no_program_twice(self):
        for key, data in profiles.BUILTIN.items():
            names = sum((data[k] for k in profiles.KINDS), [])
            self.assertEqual(len(names), len(set(names)), key)
            self.assertEqual(profiles.clean(data), {**data, "settings": {}}, key)

    def test_news_has_current_version(self):
        from pkgmaster import __version__
        self.assertEqual(news.NEWS[0][0], __version__)
