from pydantic import BaseModel


class TodoResponse(BaseModel):
    id: int
    description: str
