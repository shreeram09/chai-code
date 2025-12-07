"""
Database Facade - Provides a simplified interface to database operations.
This facade encapsulates all SQLAlchemy-specific details and provides
a clean, abstract interface for data access operations.

Benefits:
- Single point of contact for database operations
- Hides SQLAlchemy implementation details
- Easy to swap database implementations (SQLAlchemy → MongoDB, etc.)
- Centralized transaction management
- Centralized error handling
"""
import logging
from typing import List, Optional, Type, TypeVar, Callable, Any
from contextlib import contextmanager
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

logger = logging.getLogger(__name__)

# Type variable for database entities
T = TypeVar('T')


class DatabaseFacade:
    """
    Facade for database operations.
    Provides a simplified interface hiding SQLAlchemy complexity.

    This is the ONLY class that should know about SQLAlchemy Session.
    Repositories use this facade instead of direct Session access.
    """

    def __init__(self, session: Session):
        """
        Initialize facade with database session.

        Args:
            session: SQLAlchemy session (this is the ONLY place it's exposed)
        """
        self._session = session
        logger.debug("DatabaseFacade initialized")

    # ========================================================================
    # Query Operations (Read)
    # ========================================================================

    def find_by_id(self, entity_class: Type[T], entity_id: Any) -> Optional[T]:
        """
        Find an entity by its primary key.

        Args:
            entity_class: The entity class to query
            entity_id: Primary key value

        Returns:
            Entity instance or None if not found
        """
        try:
            logger.debug(f"Finding {entity_class.__name__} with id={entity_id}")
            result = self._session.query(entity_class).filter(
                entity_class.id == entity_id
            ).first()
            return result
        except SQLAlchemyError as e:
            logger.error(f"Error finding entity: {str(e)}")
            raise

    def find_all(self, entity_class: Type[T], skip: int = 0, limit: int = 100) -> List[T]:
        """
        Find all entities with pagination.

        Args:
            entity_class: The entity class to query
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of entity instances
        """
        try:
            logger.debug(f"Finding all {entity_class.__name__} (skip={skip}, limit={limit})")
            results = self._session.query(entity_class).offset(skip).limit(limit).all()
            return results
        except SQLAlchemyError as e:
            logger.error(f"Error finding entities: {str(e)}")
            raise

    def find_by_filter(
        self,
        entity_class: Type[T],
        filter_func: Callable[[Any], bool]
    ) -> List[T]:
        """
        Find entities matching a filter function.

        Args:
            entity_class: The entity class to query
            filter_func: Function that returns SQLAlchemy filter expression

        Returns:
            List of matching entity instances
        """
        try:
            logger.debug(f"Finding {entity_class.__name__} with custom filter")
            query = self._session.query(entity_class)
            results = query.filter(filter_func(entity_class)).all()
            return results
        except SQLAlchemyError as e:
            logger.error(f"Error finding entities with filter: {str(e)}")
            raise

    def exists(self, entity_class: Type[T], entity_id: Any) -> bool:
        """
        Check if an entity exists by ID.

        Args:
            entity_class: The entity class to check
            entity_id: Primary key value

        Returns:
            True if entity exists, False otherwise
        """
        try:
            logger.debug(f"Checking if {entity_class.__name__} exists with id={entity_id}")
            result = self._session.query(entity_class).filter(
                entity_class.id == entity_id
            ).first()
            return result is not None
        except SQLAlchemyError as e:
            logger.error(f"Error checking entity existence: {str(e)}")
            raise

    # ========================================================================
    # Mutation Operations (Create, Update, Delete)
    # ========================================================================

    def add(self, entity: T) -> T:
        """
        Add a new entity to the database.

        Args:
            entity: Entity instance to add

        Returns:
            The added entity
        """
        try:
            logger.debug(f"Adding entity: {type(entity).__name__}")
            self._session.add(entity)
            return entity
        except SQLAlchemyError as e:
            logger.error(f"Error adding entity: {str(e)}")
            raise

    def update(self, entity: T) -> T:
        """
        Update an existing entity.

        Args:
            entity: Entity instance to update

        Returns:
            The updated entity
        """
        try:
            logger.debug(f"Updating entity: {type(entity).__name__}")
            self._session.merge(entity)
            return entity
        except SQLAlchemyError as e:
            logger.error(f"Error updating entity: {str(e)}")
            raise

    def delete(self, entity: T) -> bool:
        """
        Delete an entity from the database.

        Args:
            entity: Entity instance to delete

        Returns:
            True if deleted successfully
        """
        try:
            logger.debug(f"Deleting entity: {type(entity).__name__}")
            self._session.delete(entity)
            return True
        except SQLAlchemyError as e:
            logger.error(f"Error deleting entity: {str(e)}")
            raise

    # ========================================================================
    # Transaction Management
    # ========================================================================

    def commit(self):
        """
        Commit the current transaction.

        Raises:
            SQLAlchemyError: If commit fails
        """
        try:
            logger.debug("Committing transaction")
            self._session.commit()
        except SQLAlchemyError as e:
            logger.error(f"Error committing transaction: {str(e)}")
            self.rollback()
            raise

    def rollback(self):
        """
        Rollback the current transaction.
        """
        try:
            logger.debug("Rolling back transaction")
            self._session.rollback()
        except SQLAlchemyError as e:
            logger.error(f"Error rolling back transaction: {str(e)}")
            raise

    def refresh(self, entity: T) -> T:
        """
        Refresh an entity from the database.

        Args:
            entity: Entity instance to refresh

        Returns:
            The refreshed entity
        """
        try:
            logger.debug(f"Refreshing entity: {type(entity).__name__}")
            self._session.refresh(entity)
            return entity
        except SQLAlchemyError as e:
            logger.error(f"Error refreshing entity: {str(e)}")
            raise

    @contextmanager
    def transaction(self):
        """
        Context manager for transactional operations.

        Usage:
            with facade.transaction():
                facade.add(entity1)
                facade.add(entity2)
                # Auto-commits on success, auto-rollback on error
        """
        try:
            yield self
            self.commit()
            logger.debug("Transaction completed successfully")
        except Exception as e:
            self.rollback()
            logger.error(f"Transaction failed: {str(e)}")
            raise

    # ========================================================================
    # Utility Methods
    # ========================================================================

    def flush(self):
        """
        Flush pending changes to database without committing.
        """
        try:
            logger.debug("Flushing session")
            self._session.flush()
        except SQLAlchemyError as e:
            logger.error(f"Error flushing session: {str(e)}")
            raise

    def close(self):
        """
        Close the database session.
        """
        try:
            logger.debug("Closing database session")
            self._session.close()
        except SQLAlchemyError as e:
            logger.error(f"Error closing session: {str(e)}")
            raise


class DatabaseFacadeFactory:
    """
    Factory for creating DatabaseFacade instances.
    This ensures consistent facade creation across the application.
    """

    @staticmethod
    def create(session: Session) -> DatabaseFacade:
        """
        Create a new DatabaseFacade instance.

        Args:
            session: SQLAlchemy session

        Returns:
            DatabaseFacade instance
        """
        return DatabaseFacade(session)

