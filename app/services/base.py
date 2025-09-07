from abc import ABC, abstractmethod

class MusicService(ABC):
    @abstractmethod
    def get_auth_url(self) -> str:
        pass

    @abstractmethod
    def exchange_code_for_token(self, code: str) -> dict:
        pass

    @abstractmethod
    def get_user_profile(self, token_info: dict) -> dict:
        pass

    @abstractmethod
    def get_tracks_from_recent(self, token_info: dict) -> list:
        pass