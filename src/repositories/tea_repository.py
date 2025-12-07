"""
Repository base class for data access abstraction
"""
from abc import ABC, abstractmethod
from typing import List, Optional
from src.model.tea import Tea

class TeaRepository(ABC):
    """Abstract repository interface for Tea operations"""
    
    @abstractmethod
    async def create(self, tea: Tea) -> Tea:
        """Create a new tea record"""
        pass
    
    @abstractmethod
    async def read_by_id(self, tea_id: int) -> Optional[Tea]:
        """Read a tea record by ID"""
        pass
    
    @abstractmethod
    async def read_all(self) -> List[Tea]:
        """Read all tea records"""
        pass
    
    @abstractmethod
    async def update(self, tea_id: int, tea: Tea) -> Optional[Tea]:
        """Update a tea record"""
        pass
    
    @abstractmethod
    async def patch(self, tea_id: int, tea_update: dict) -> Optional[Tea]:
        """Partial update of a tea record"""
        pass
    
    @abstractmethod
    async def delete(self, tea_id: int) -> bool:
        """Delete a tea record"""
        pass
    
    @abstractmethod
    async def exists(self, tea_id: int) -> bool:
        """Check if a tea record exists"""
        pass
