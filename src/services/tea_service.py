"""
Tea Service Layer - Contains business logic for tea operations
"""
import logging
from typing import List, Optional
from src.model.tea import Tea, TeaUpdate
from src.repositories.tea_repository import TeaRepository

logger = logging.getLogger(__name__)

class TeaService:
    """Service layer for tea business logic"""
    
    def __init__(self, repository: TeaRepository):
        self.repository = repository
    
    async def create_tea(self, tea: Tea) -> Tea:
        """
        Create a new tea with business validation
        
        Args:
            tea: Tea object to create
            
        Returns:
            Created Tea object
            
        Raises:
            ValueError: If tea with same ID already exists
        """
        logger.info(f"Service: Creating tea with id={tea.id}")
        
        # Business validation
        if await self.repository.exists(tea.id):
            logger.warning(f"Service: Tea already exists with id={tea.id}")
            raise ValueError(f"Tea with ID {tea.id} already exists")
        
        try:
            created_tea = await self.repository.create(tea)
            logger.info(f"Service: Tea created successfully: {tea.id}")
            return created_tea
        except Exception as e:
            logger.error(f"Service: Error creating tea: {str(e)}")
            raise
    
    async def get_tea_by_id(self, tea_id: int) -> Optional[Tea]:
        """
        Get a tea by ID
        
        Args:
            tea_id: ID of the tea to retrieve
            
        Returns:
            Tea object if found, None otherwise
        """
        logger.info(f"Service: Getting tea with id={tea_id}")
        tea = await self.repository.read_by_id(tea_id)
        if tea:
            logger.info(f"Service: Tea found: {tea_id}")
        else:
            logger.warning(f"Service: Tea not found: {tea_id}")
        return tea
    
    async def get_all_teas(self) -> List[Tea]:
        """
        Get all teas
        
        Returns:
            List of all Tea objects
        """
        logger.info("Service: Getting all teas")
        teas = await self.repository.read_all()
        logger.info(f"Service: Retrieved {len(teas)} teas")
        return teas
    
    async def update_tea(self, tea_id: int, tea: Tea) -> Optional[Tea]:
        """
        Update a tea completely
        
        Args:
            tea_id: ID of the tea to update
            tea: New Tea data
            
        Returns:
            Updated Tea object if found, None otherwise
        """
        logger.info(f"Service: Updating tea with id={tea_id}")
        
        # Check if tea exists
        existing_tea = await self.repository.read_by_id(tea_id)
        if not existing_tea:
            logger.warning(f"Service: Tea not found for update: {tea_id}")
            return None
        
        try:
            updated_tea = await self.repository.update(tea_id, tea)
            logger.info(f"Service: Tea updated successfully: {tea_id}")
            return updated_tea
        except Exception as e:
            logger.error(f"Service: Error updating tea: {str(e)}")
            raise
    
    async def patch_tea(self, tea_id: int, tea_update: TeaUpdate) -> Optional[Tea]:
        """
        Partially update a tea
        
        Args:
            tea_id: ID of the tea to patch
            tea_update: Partial tea data to update
            
        Returns:
            Updated Tea object if found, None otherwise
        """
        logger.info(f"Service: Patching tea with id={tea_id}")
        
        # Check if tea exists
        existing_tea = await self.repository.read_by_id(tea_id)
        if not existing_tea:
            logger.warning(f"Service: Tea not found for patch: {tea_id}")
            return None
        
        try:
            update_data = tea_update.model_dump(exclude_unset=True)
            patched_tea = await self.repository.patch(tea_id, update_data)
            logger.info(f"Service: Tea patched successfully: {tea_id}")
            return patched_tea
        except Exception as e:
            logger.error(f"Service: Error patching tea: {str(e)}")
            raise
    
    async def delete_tea(self, tea_id: int) -> bool:
        """
        Delete a tea
        
        Args:
            tea_id: ID of the tea to delete
            
        Returns:
            True if deleted, False if not found
        """
        logger.info(f"Service: Deleting tea with id={tea_id}")
        
        # Check if tea exists
        existing_tea = await self.repository.read_by_id(tea_id)
        if not existing_tea:
            logger.warning(f"Service: Tea not found for deletion: {tea_id}")
            return False
        
        try:
            deleted = await self.repository.delete(tea_id)
            if deleted:
                logger.info(f"Service: Tea deleted successfully: {tea_id}")
            return deleted
        except Exception as e:
            logger.error(f"Service: Error deleting tea: {str(e)}")
            raise
