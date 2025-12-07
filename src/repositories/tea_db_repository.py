"""
Database repository implementation for Tea using Database Facade.

This repository now uses DatabaseFacade instead of direct Session access.
This provides better separation of concerns and makes it easier to swap
database implementations in the future.
"""
import logging
from typing import List, Optional
from src.model.tea import Tea
from src.repositories.tea_repository import TeaRepository
from src.entities.tea_tbl import Tea as TeaTbl
from src.facades.database_facade import DatabaseFacade

logger = logging.getLogger(__name__)

class TeaDatabaseRepository(TeaRepository):
    """
    Database repository for Tea records using DatabaseFacade.

    This repository no longer knows about SQLAlchemy Session directly.
    It only uses the DatabaseFacade interface, which hides all
    SQLAlchemy-specific details.
    """

    def __init__(self, db_facade: DatabaseFacade):
        """
        Initialize repository with database facade.

        Args:
            db_facade: DatabaseFacade instance (NOT Session!)
        """
        self.db_facade = db_facade

    async def create(self, tea: Tea) -> Tea:
        """Create a new tea record using facade"""
        logger.info(f"Creating tea in database: id={tea.id}, name={tea.name}")
        
        # Check if exists using facade
        if self.db_facade.exists(TeaTbl, tea.id):
            raise ValueError(f"Tea with id {tea.id} already exists")
        
        try:
            # Use facade to add and commit
            db_tea = TeaTbl(**tea.model_dump())
            self.db_facade.add(db_tea)
            self.db_facade.commit()
            logger.info(f"Tea created successfully in database: {tea.id}")
            return tea
        except Exception as e:
            self.db_facade.rollback()
            logger.error(f"Error creating tea in database: {str(e)}")
            raise
    
    async def read_by_id(self, tea_id: int) -> Optional[Tea]:
        """Read a tea record by ID using facade"""
        logger.info(f"Reading tea from database by id: {tea_id}")
        result = self.db_facade.find_by_id(TeaTbl, tea_id)
        if result:
            logger.info(f"Tea found in database: {tea_id}")
            return Tea(**result.__dict__)
        logger.warning(f"Tea not found in database: {tea_id}")
        return None
    
    async def read_all(self) -> List[Tea]:
        """Read all tea records using facade"""
        logger.info("Reading all teas from database")
        results = self.db_facade.find_all(TeaTbl)
        teas = [Tea(**result.__dict__) for result in results]
        logger.info(f"Retrieved {len(teas)} teas from database")
        return teas
    
    async def update(self, tea_id: int, tea: Tea) -> Optional[Tea]:
        """Update a tea record using facade"""
        logger.info(f"Updating tea in database: {tea_id}")
        result = self.db_facade.find_by_id(TeaTbl, tea_id)
        if not result:
            logger.warning(f"Tea not found for update in database: {tea_id}")
            return None
        
        try:
            result.id = tea.id
            result.name = tea.name
            result.origin = tea.origin
            self.db_facade.commit()
            self.db_facade.refresh(result)
            logger.info(f"Tea updated successfully in database: {tea_id}")
            return Tea(**result.__dict__)
        except Exception as e:
            self.db_facade.rollback()
            logger.error(f"Error updating tea in database: {str(e)}")
            raise
    
    async def patch(self, tea_id: int, tea_update: dict) -> Optional[Tea]:
        """Partial update of a tea record using facade"""
        logger.info(f"Patching tea in database: {tea_id}")
        result = self.db_facade.find_by_id(TeaTbl, tea_id)
        if not result:
            logger.warning(f"Tea not found for patch in database: {tea_id}")
            return None
        
        try:
            for key, value in tea_update.items():
                if value is not None:
                    setattr(result, key, value)
            self.db_facade.commit()
            self.db_facade.refresh(result)
            logger.info(f"Tea patched successfully in database: {tea_id}")
            return Tea(**result.__dict__)
        except Exception as e:
            self.db_facade.rollback()
            logger.error(f"Error patching tea in database: {str(e)}")
            raise
    
    async def delete(self, tea_id: int) -> bool:
        """Delete a tea record using facade"""
        logger.info(f"Deleting tea from database: {tea_id}")
        result = self.db_facade.find_by_id(TeaTbl, tea_id)
        if not result:
            logger.warning(f"Tea not found for deletion in database: {tea_id}")
            return False
        
        try:
            self.db_facade.delete(result)
            self.db_facade.commit()
            logger.info(f"Tea deleted successfully from database: {tea_id}")
            return True
        except Exception as e:
            self.db_facade.rollback()
            logger.error(f"Error deleting tea in database: {str(e)}")
            raise
    
    async def exists(self, tea_id: int) -> bool:
        """Check if a tea record exists using facade"""
        return self.db_facade.exists(TeaTbl, tea_id)
