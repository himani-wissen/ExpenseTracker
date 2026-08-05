from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field



class UserCreate(BaseModel):
    full_name: str = Field(
        min_length=2,
        max_length=100,
        examples=["Himani Goel"],
    )

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=72,
        examples=["Password@123"],
    )


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uuid: UUID
    full_name: str
    email: EmailStr
