from pydantic import BaseModel,Field,field_validator
class CommentInput(BaseModel):
    nickname:str=Field(min_length=1,max_length=32)
    content:str=Field(min_length=1,max_length=2000)
    @field_validator('nickname','content')
    @classmethod
    def clean(cls,v):
        if not v.strip():raise ValueError('不能为空')
        return v.strip()
class LoginInput(BaseModel):
    username:str=Field(min_length=1,max_length=256)
    password:str=Field(min_length=1,max_length=256)
