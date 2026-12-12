import unittest

import bot


class TestFadivsModAI(unittest.TestCase):
    def setUp(self):
        bot.stats["messages"] = 0
        bot.stats["violations"] = 0
        bot.stats["status"] = "READY"

    def test_home_returns_running_status(self):
        result = bot.home()
        self.assertEqual(result["name"], "FADIVS MOD AI")
        self.assertEqual(result["status"], "running")

    def test_analyze_counts_normal_message(self):
        result = bot.analyze({
            "user": "viewer123",
            "message": "Hello everyone!"
        })

        self.assertFalse(result["violation"])
        self.assertEqual(result["user"], "viewer123")
        self.assertEqual(bot.stats["messages"], 1)
        self.assertEqual(bot.stats["violations"], 0)

    def test_analyze_flags_long_message(self):
        result = bot.analyze({
            "user": "viewer123",
            "message": "A" * 301
        })

        self.assertTrue(result["violation"])
        self.assertEqual(result["reason"], "Long message")
        self.assertEqual(bot.stats["messages"], 1)
        self.assertEqual(bot.stats["violations"], 1)

    def test_stats_endpoint_returns_counters(self):
        result = bot.get_stats()
        self.assertIn("messages", result)
        self.assertIn("violations", result)


if __name__ == "__main__":
    unittest.main(verbosity=2)
