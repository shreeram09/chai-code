from pydantic import BaseModel, field_validator
from typing import Optional

class Tea(BaseModel):
    id: int
    name: str
    origin: str
    
    @field_validator('name')
    @classmethod
    def name_must_not_be_empty(cls, v: str) -> str:
        """Validate that name is not empty and strip whitespace"""
        if not v or not v.strip():
            raise ValueError('Tea name cannot be empty')
        return v.strip()
    
    @field_validator('origin')
    @classmethod
    def origin_must_not_be_empty(cls, v: str) -> str:
        """Validate that origin is not empty and strip whitespace"""
        if not v or not v.strip():
            raise ValueError('Tea origin cannot be empty')
        return v.strip()

class TeaUpdate(BaseModel):
    id: Optional[int] = None
    name: Optional[str] = None
    origin: Optional[str] = None
    
    @field_validator('name')
    @classmethod
    def name_must_not_be_empty(cls, v: Optional[str]) -> Optional[str]:
        """Validate that name is not empty when provided"""
        if v is not None:
            if not v or not v.strip():
                raise ValueError('Tea name cannot be empty')
            return v.strip()
        return v
    
    @field_validator('origin')
    @classmethod
    def origin_must_not_be_empty(cls, v: Optional[str]) -> Optional[str]:
        """Validate that origin is not empty when provided"""
        if v is not None:
            if not v or not v.strip():
                raise ValueError('Tea origin cannot be empty')
            return v.strip()
        return v