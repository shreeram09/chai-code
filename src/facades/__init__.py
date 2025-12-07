"""
Facades package - Provides simplified interfaces to complex subsystems.

The Facade pattern is used to:
- Hide complex subsystem details
- Provide a unified interface
- Reduce coupling between layers
- Make subsystems easier to use
"""
from src.facades.database_facade import DatabaseFacade, DatabaseFacadeFactory

__all__ = ["DatabaseFacade", "DatabaseFacadeFactory"]

