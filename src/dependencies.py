"""
Dependency Injection container for FastAPI routes.
All service instantiation and dependency management happens here.
Routes should only receive injected dependencies via this module.

Updated to use Facade pattern:
- DatabaseFacade abstracts SQLAlchemy Session
- Repositories depend on DatabaseFacade (not Session)
- Only this file and DatabaseFacade know about SQLAlchemy
"""
import logging
from typing import Annotated
from fastapi import Depends
from sqlalchemy.orm import Session
from src.config.database import session as SessionLocal
from src.facades.database_facade import DatabaseFacade, DatabaseFacadeFactory
from src.repositories.tea_db_repository import TeaDatabaseRepository
from src.repositories.tea_inmem_repository import TeaInMemoryRepository
from src.services.tea_service import TeaService

logger = logging.getLogger(__name__)

# ============================================================================
# Database dependencies
# ============================================================================

def get_db():
    """
    Get database session for route handlers.

    NOTE: This is now only used internally to create DatabaseFacade.
    Routes and repositories should NOT use this directly!
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_database_facade(db: Session = Depends(get_db)) -> DatabaseFacade:
    """
    Get DatabaseFacade instance.

    This is the recommended way to access database operations.
    The facade hides SQLAlchemy Session details and provides
    a clean, abstract interface.

    Args:
        db: Database session (injected by FastAPI)

    Returns:
        DatabaseFacade instance
    """
    logger.debug("Creating DatabaseFacade")
    return DatabaseFacadeFactory.create(db)


# ============================================================================
# Service dependencies - Database implementation
# ============================================================================

def get_tea_db_service(db_facade: DatabaseFacade = Depends(get_database_facade)) -> TeaService:
    """
    Factory for database-backed Tea service using DatabaseFacade.

    Repository and database facade are created here, NOT in routes.
    Routes never see database implementation details.

    Args:
        db_facade: DatabaseFacade instance (injected by FastAPI)

    Returns:
        TeaService with database repository (using facade)
    """
    logger.debug("Creating database-backed tea service with facade")
    repository = TeaDatabaseRepository(db_facade)  # ← Now uses facade!
    return TeaService(repository)


# ============================================================================
# Service dependencies - In-memory implementation
# ============================================================================

# Global in-memory repository (created once at startup)
_inmem_tea_repository = TeaInMemoryRepository()


def get_tea_inmem_service() -> TeaService:
    """
    Factory for in-memory Tea service.
    Uses shared in-memory repository.
    Routes never see this implementation detail.
    
    Returns:
        TeaService with in-memory repository
    """
    logger.debug("Creating in-memory tea service")
    return TeaService(_inmem_tea_repository)


# ============================================================================
# Type Aliases for Cleaner Route Signatures
# ============================================================================

# Instead of: service: TeaService = Depends(get_tea_db_service)
# Use: service: TeaServiceDB
TeaServiceDB = Annotated[TeaService, Depends(get_tea_db_service)]

# Instead of: service: TeaService = Depends(get_tea_inmem_service)
# Use: service: TeaServiceMem
TeaServiceMem = Annotated[TeaService, Depends(get_tea_inmem_service)]


