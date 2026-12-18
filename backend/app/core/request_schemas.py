from pydantic import BaseModel


class Board(BaseModel):
    board: list[list[str]]


class AppState(BaseModel):
    board: list[list[str]]
    move_history: list[tuple[int, int]]
    move: tuple[int, int]


class Theme(BaseModel):
    name: str


class UserMessage(BaseModel):
    name: str
    email: str
    message: str
    # Honeypot: hidden from humans, so any value means a bot.
    website: str = ""
