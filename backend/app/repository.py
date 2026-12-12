from abc import ABC, abstractmethod
from dataclasses import dataclass
from threading import Lock

@dataclass
class StoredSubmission:
    submission_id: str
    nonce: bytes
    ciphertext: bytes
    wrapped_key: bytes
    payload_sha256: str

class SubmissionRepository(ABC):
    @abstractmethod
    def save(self, submission): ...
    @abstractmethod
    def get(self, submission_id): ...

class InMemorySubmissionRepository(SubmissionRepository):
    def __init__(self):
        self._items = {}
        self._lock = Lock()
    def save(self, item):
        with self._lock: self._items[item.submission_id] = item
    def get(self, submission_id):
        with self._lock: return self._items.get(submission_id)
