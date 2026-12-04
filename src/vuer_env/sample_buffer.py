"""Bounded timestamped client history. All timestamps retain their clock domain."""

import copy
import time
from collections import OrderedDict

import msgpack


class SampleBuffer:
    def __init__(
        self,
        *,
        samples_per_topic=64,
        bytes_per_topic=2 * 1024 * 1024,
        max_bytes=8 * 1024 * 1024,
        max_topics=32,
    ):
        if any(
            type(n) is not int or n < 1
            for n in (samples_per_topic, bytes_per_topic, max_bytes, max_topics)
        ):
            raise ValueError("Buffer limits must be positive integers")
        self.samples_per_topic, self.bytes_per_topic = samples_per_topic, bytes_per_topic
        self.max_bytes, self.max_topics = max_bytes, max_topics
        self._entries = OrderedDict()
        self._topics = {}
        self._topic_bytes = {}
        self._sequence = 0
        self.byte_size = 0

    def _remove(self, key):
        event, size = self._entries.pop(key)
        topic = event["topic"]
        self._topics[topic].remove(key)
        self.byte_size -= size
        self._topic_bytes[topic] -= size
        if not self._topics[topic]:
            del self._topics[topic]
            del self._topic_bytes[topic]

    def append(self, event):
        event = {**event, "client_received_monotonic_ns": time.monotonic_ns()}
        size = len(msgpack.packb(event, use_bin_type=True))
        if size > min(self.max_bytes, self.bytes_per_topic):
            return False
        topic = event["topic"]
        while topic not in self._topics and len(self._topics) >= self.max_topics:
            oldest_topic = next(iter(self._topics))
            for key in list(self._topics[oldest_topic]):
                self._remove(key)
        self._sequence += 1
        self._entries[self._sequence] = (event, size)
        self._topics.setdefault(topic, []).append(self._sequence)
        self._topic_bytes[topic] = self._topic_bytes.get(topic, 0) + size
        self.byte_size += size
        while (
            len(self._topics.get(topic, [])) > self.samples_per_topic
            or self._topic_bytes.get(topic, 0) > self.bytes_per_topic
        ):
            self._remove(self._topics[topic][0])
        while self.byte_size > self.max_bytes:
            self._remove(next(iter(self._entries)))
        return topic in self._topics

    def _copy(self, key):
        event = copy.deepcopy(self._entries[key][0])
        elapsed = max(0, (time.monotonic_ns() - event["client_received_monotonic_ns"]) / 1e9)
        event["client_elapsed_s"] = elapsed
        age = event["sample"].get("age")
        event["client_sample_age_s"] = age + elapsed if isinstance(age, (int, float)) else None
        return event

    def latest(self, topic):
        keys = self._topics.get(topic)
        return self._copy(keys[-1]) if keys else None

    def history(self, topic):
        return [self._copy(key) for key in self._topics.get(topic, [])]

    def retain(self, topics):
        keep = set(topics)
        for key, (event, _) in list(self._entries.items()):
            if event["topic"] not in keep:
                self._remove(key)

    def clear(self):
        self._entries.clear()
        self._topics.clear()
        self._topic_bytes.clear()
        self.byte_size = 0
