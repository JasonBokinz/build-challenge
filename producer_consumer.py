from __future__ import annotations

import threading
from collections import deque
from dataclasses import dataclass
from typing import Deque, Generic, Iterable, List, Optional, TypeVar

T = TypeVar("T")


class BoundedBuffer(Generic[T]):
    """A thread-safe bounded buffer using a condition variable.

    This class demonstrates an explicit wait/notify style implementation.
    """

    def __init__(self, capacity: int):
        # Capacity is the maximum number of items allowed in the buffer at once.
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self._capacity: int = capacity
        
        self._queue: Deque[T] = deque() # holds the actual items.
        self._condition = threading.Condition() # guards access to the queue and is used for wait/notify.

    @property
    def capacity(self) -> int:
        return self._capacity

    def put(self, item: T) -> None:
        """Put an item into the buffer, blocking if it is full."""
        
        with self._condition: # Always take the condition lock before touching the queue.

            while len(self._queue) >= self._capacity: # If the buffer is full, wait until a consumer removes an item.
                self._condition.wait()

            self._queue.append(item)
            self._condition.notify_all() # Wake up any waiting consumers so they can take the new item.

    def get(self) -> T:
        """Remove and return an item from the buffer, blocking if it is empty."""
        
        with self._condition: # Take the condition lock before reading from the queue.
            
            while not self._queue: # If the buffer is empty, wait until a producer adds an item.
                self._condition.wait()

            item = self._queue.popleft()
            self._condition.notify_all() # Wake up any waiting producers so they can add more items.
            return item

    def __len__(self) -> int:
        with self._condition:
            return len(self._queue)


@dataclass
class TransferResult(Generic[T]):
    """Holds the result of a producer-consumer transfer run."""

    source_data: List[T]
    destination_data: List[T]


class Producer(threading.Thread, Generic[T]):
    """Producer thread that reads from a source iterable and writes into the buffer."""

    def __init__(
        self,
        source: Iterable[T],
        buffer: BoundedBuffer[T],
        sentinel: Optional[T],
        *args,
        **kwargs,
    ):

        super().__init__(*args, **kwargs) # Thread initialization.
        self._source = list(source) # Turn the incoming iterable into a list
        self._buffer = buffer
        self._sentinel = sentinel # Special value used to tell the consumer that production is finished.

    def run(self) -> None:
        """Main thread body: push all source items into the buffer, then the sentinel."""
        for item in self._source:
            self._buffer.put(item)

        if self._sentinel is not None: # After all real data has been produced, send a sentinel to signal completion.
            self._buffer.put(self._sentinel)


class Consumer(threading.Thread, Generic[T]):
    """Consumer thread that reads from the buffer and stores items in destination."""

    def __init__(
        self,
        buffer: BoundedBuffer[T],
        destination: List[T],
        sentinel: Optional[T],
        *args,
        **kwargs,
    ):
        super().__init__(*args, **kwargs) # Thread initialization.
        self._buffer = buffer
        self._destination = destination # Destination list where consumed items are stored in order.
        self._sentinel = sentinel # Indicate "no more items".

    def run(self) -> None:
        """Main thread body: keep pulling items until we see the sentinel."""
        while True:
            item = self._buffer.get()
          
            if self._sentinel is not None and item is self._sentinel: # Check for sentinel to stop consumption.
                break
            
            self._destination.append(item) # Normal items are appended to the destination list.


def run_transfer(source_data: Iterable[T], capacity: int = 5) -> TransferResult[T]:
    """Run a complete producer-consumer transfer and return the result.

    Args:
        source_data: Items to be transferred from source to destination.
        capacity: Capacity of the bounded buffer.

    Returns:
        TransferResult containing the original source data and the destination data
        collected by the consumer.
    """
    source_list: List[T] = list(source_data) # Make a list copy of the source data so we can safely reuse it.

    sentinel: T = object()  # Create a unique sentinel object that will never be equal to real data items.
    buffer: BoundedBuffer[T] = BoundedBuffer(capacity) # Shared bounded buffer used by both threads.
    destination: List[T] = [] # List to collect items consumed by the consumer, in order.

    producer = Producer(source_list, buffer, sentinel, name="ProducerThread") # Create the producer and consumer threads, passing in the shared structures.
    consumer = Consumer(buffer, destination, sentinel, name="ConsumerThread")

    # Start both threads; they now run concurrently.
    producer.start()
    consumer.start()

    # Wait for both threads to finish before returning.
    producer.join()
    consumer.join()

    return TransferResult(source_data=source_list, destination_data=destination) # Wrap the original and transferred data so tests and callers can inspect them.


if __name__ == "__main__":
    # Shows that all items made it from the source to the destination.
    demo_result = run_transfer(range(10), capacity=3)
    print("Source data     :", demo_result.source_data)
    print("Destination data:", demo_result.destination_data)
