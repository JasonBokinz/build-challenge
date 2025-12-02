import unittest

from producer_consumer import BoundedBuffer, run_transfer


class TestBoundedBuffer(unittest.TestCase):
    def test_capacity_must_be_positive(self):
        """Creating a buffer with capacity 0 should raise a ValueError."""
        with self.assertRaises(ValueError):
            BoundedBuffer(0)

    def test_put_and_get_single_threaded(self):
        """
        Make sure put/get behave as a FIFO queue when used from a single thread.

        This does not test blocking behavior, just the basic ordering and length.
        """
        buffer = BoundedBuffer[int](capacity=2)
        buffer.put(1)
        buffer.put(2)
        self.assertEqual(len(buffer), 2)
        self.assertEqual(buffer.get(), 1)
        self.assertEqual(buffer.get(), 2)
        self.assertEqual(len(buffer), 0)


class TestProducerConsumerIntegration(unittest.TestCase):
    """
    Higher‑level tests that use run_transfer to exercise both Producer
    and Consumer threads together.
    """

    def test_transfer_moves_all_items_in_order(self):
        """
        Given a list of 0..99, all items should arrive in the destination
        in exactly the same order.
        """
        source = list(range(100))
        result = run_transfer(source, capacity=10)
        self.assertEqual(source, result.source_data)
        self.assertEqual(source, result.destination_data)

    def test_transfer_with_empty_source(self):
        """If the source is empty, the destination should also be empty."""
        source: list[int] = []
        result = run_transfer(source, capacity=5)
        self.assertEqual([], result.source_data)
        self.assertEqual([], result.destination_data)


if __name__ == "__main__":
    # Allow running this file directly: `python3 -m unittest test_producer_consumer.py`
    unittest.main()
