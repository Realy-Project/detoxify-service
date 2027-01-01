import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))

import memlog  # noqa: E402

STATUS = "Name:\tpython\nVmHWM:\t  2048 kB\nVmRSS:\t  1024 kB\nVmSwap:\t   512 kB\n"


class MemlogTest(unittest.TestCase):
    def setUp(self):
        handle, self.path = tempfile.mkstemp()
        with os.fdopen(handle, "w") as f:
            f.write(STATUS)
        self.addCleanup(os.remove, self.path)

    def test_formats_current_peak_and_swap_in_mib(self):
        self.assertEqual(memlog.describe(self.path), "rss=1.0MiB peak=2.0MiB swap=0.5MiB")

    def test_says_unavailable_without_proc(self):
        self.assertEqual(memlog.describe("/nonexistent/status"), "memory stats unavailable")

    def test_peak_reset_is_ignored_without_proc(self):
        memlog.reset_peak("/nonexistent/clear_refs")


if __name__ == "__main__":
    unittest.main()
