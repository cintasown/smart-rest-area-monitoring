from abc import ABC, abstractmethod


class BaseNotifier(ABC):
    @abstractmethod
    def send(self, event_type: str, payload: dict):
        raise NotImplementedError
