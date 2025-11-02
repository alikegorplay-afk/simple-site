from dataclasses import dataclass


@dataclass
class Config:
    version: str = "0.0.1"
    api_path: str = "/api/v1/"


config = Config()