from pydantic import BaseModel,field_validator,model_validator,EmailStr

class UserSchema(BaseModel):
    username:str
    email:EmailStr
    role:str
    password:str
    confirm:str

    @field_validator("password")
    def password_validator(value):
        if len(value) < 6:
            raise ValueError("Password must be at last 6 character")
        return value
    
    # @model_validator(mode="before")
    # def not_null_validator(value):
    #     for key in value:
    #         if not value(key) or value[key]=="":
    #             raise ValueError("Fields are required")
    #         return value
        
    
    @model_validator(mode="before")
    def password(value):
        if value['password'] != value['confirm']:
            raise ValueError('Parol Ne sovpadaet')
        return value
    


class LoginSchema(BaseModel):
    username:str
    password:str