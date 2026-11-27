from pydantic import BaseModel, EmailStr, Field

class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=30)
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)

class UserRead(BaseModel):
    id: int
    username: str
    email: EmailStr
    role: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(max_length=128)

class Token(BaseModel):
    access_token: str
    token_type: str
