from pydantic import BaseModel,Field,field_validator
import re

class CreateTeamRequest(BaseModel):
    name : str

    @field_validator("name")
    @classmethod
    def no_digits(cls, v: str) -> str:
        if re.search(r"\d", v):
            raise ValueError("Name must not contain digits")
        return v.strip()

class AddMemberRequest(BaseModel):
    user_id: int = Field(gt=0)