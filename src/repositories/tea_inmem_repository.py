"""
In-memory repository implementation for Tea
"""
import logging
from typing import List, Optional
from src.model.tea import Tea
from src.repositories.tea_repository import TeaRepository

logger = logging.getLogger(__name__)

class TeaInMemoryRepository(TeaRepository):
    """In-memory repository for Tea records"""
    
    def __init__(self):
        self._store: List[Tea] = []
    
    async def create(self, tea: Tea) -> Tea:
        """Create a new tea record"""
        if await self.exists(tea.id):
            raise ValueError(f"Tea with id {tea.id} already exists")
        self._store.append(tea)
        logger.info(f"Tea created in memory: id={tea.id}, name={tea.name}")
        return tea
    
    async def read_by_id(self, tea_id: int) -> Optional[Tea]:
        """Read a tea record by ID"""
        logger.info(f"Reading tea from memory by id: {tea_id}")
        for tea in self._store:
            if tea.id == tea_id:
                logger.info(f"Tea found in memory: {tea_id}")
                return tea
        logger.warning(f"Tea not found in memory: {tea_id}")
        return None
    
    async def read_all(self) -> List[Tea]:
        """Read all tea records"""
        logger.info(f"Reading all teas from memory, count: {len(self._store)}")
        return self._store.copy()
    
    async def update(self, tea_id: int, tea: Tea) -> Optional[Tea]:
        """Update a tea record"""
        logger.info(f"Updating tea in memory: {tea_id}")
        for index, existing_tea in enumerate(self._store):
            if existing_tea.id == tea_id:
                self._store[index] = tea
                logger.info(f"Tea updated in memory: {tea_id}")
                return tea
        logger.warning(f"Tea not found for update in memory: {tea_id}")
        return None
    
    async def patch(self, tea_id: int, tea_update: dict) -> Optional[Tea]:
        """Partial update of a tea record"""
        logger.info(f"Patching tea in memory: {tea_id}")
        for index, existing_tea in enumerate(self._store):
            if existing_tea.id == tea_id:
                updated_tea = existing_tea.model_copy(update=tea_update)
                self._store[index] = updated_tea
                logger.info(f"Tea patched in memory: {tea_id}")
                return updated_tea
        logger.warning(f"Tea not found for patch in memory: {tea_id}")
        return None
    
    async def delete(self, tea_id: int) -> bool:
        """Delete a tea record"""
        logger.info(f"Deleting tea from memory: {tea_id}")
        for index, existing_tea in enumerate(self._store):
            if existing_tea.id == tea_id:
                del self._store[index]
                logger.info(f"Tea deleted from memory: {tea_id}")
                return True
        logger.warning(f"Tea not found for deletion in memory: {tea_id}")
        return False
    
    async def exists(self, tea_id: int) -> bool:
        """Check if a tea record exists"""
        return any(tea.id == tea_id for tea in self._store)
