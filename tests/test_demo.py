import unittest
from demo import run_batch

def product(product_id, stock):
    return {"id": product_id, "title": "虚构旅行团", "price": 100, "stock": stock}

class DemoTests(unittest.TestCase):
    def test_bad_record_does_not_stop_other_products(self):
        result = run_batch(lambda: [product("A", 0), product("B", 2), product("A", 3)])
        self.assertEqual([r["status"] for r in result],
                         ["validation_failed", "mock_submitted_for_review", "duplicate_skipped"])

    def test_fetch_retries_then_distinguishes_empty_queue(self):
        attempts = iter([None, []])
        def fetch():
            value = next(attempts)
            if value is None:
                raise OSError("test")
            return value
        self.assertEqual(run_batch(fetch, max_attempts=2), [])

    def test_exhausted_retries_are_not_an_empty_queue(self):
        def fetch():
            raise OSError("test")
        with self.assertRaises(RuntimeError):
            run_batch(fetch, max_attempts=2)
