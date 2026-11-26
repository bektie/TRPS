from typing import Literal
from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
class Settings(BaseSettings):
    model_config=SettingsConfigDict(env_file='.env',extra='ignore')
    storage: Literal['memory','postgres']='memory'
    database_url: str
    jwt_secret: SecretStr
    admin_password: SecretStr
    operator_password: SecretStr
    reporter_password: SecretStr
    broker_url: str
    cache_url: str
    app_version: str='0.1.0'
    cache_ttl:int=Field(default=5,gt=0)
    smtp_host:str='mailpit'
    notify_to:str='security@example.invalid'
    @field_validator('jwt_secret','admin_password','operator_password','reporter_password')
    @classmethod
    def validate_secret(cls,v,info):
        minimum=32 if info.field_name=='jwt_secret' else 8
        if len(v.get_secret_value())<minimum: raise ValueError('secret too short')
        return v
