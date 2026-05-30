from pydantic import BaseModel
class ActionRequest(BaseModel): action: str
class CommandRequest(BaseModel): command: str
class ResetRequest(BaseModel): confirm: str
