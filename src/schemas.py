from pydantic import BaseModel


class UserLogin(BaseModel):
    email: str
    password: str

class NotificationSettingsSchema(BaseModel):
    remind_minutes_before: int = 15
    is_sound_enabled: bool = True
    volume: int = 80
    melody_name: str = 'default'

    class Config:
        from_attributes = True
