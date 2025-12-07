import logging
from fastapi import APIRouter, HTTPException
from typing import List
from src.model.tea import Tea, TeaUpdate
from src.dependencies import TeaServiceDB  # ← Cleaner import!
from src.exceptions.api_exceptions import (
    ResourceNotFoundError,
    ResourceAlreadyExistsError
)

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/home", operation_id="db_home")
async def root():
    logger.info("Home endpoint accessed for database API")
    return {"message": "Hello Chai Code World with database as ORM!!"}

@router.post("/teas", response_model=Tea, status_code=201, summary="Create a tea", operation_id="db_create_tea")
async def create_tea(tea: Tea, service: TeaServiceDB):  # ← Much cleaner!
    logger.info(f"Route: Creating tea in database - id={tea.id}, name={tea.name}")
    try:
        created_tea = await service.create_tea(tea)
        return created_tea
    except ValueError as e:
        logger.error(f"Route: Validation error - {str(e)}")
        raise ResourceAlreadyExistsError("Tea", tea.id)
    except Exception as e:
        logger.error(f"Route: Error creating tea - {str(e)}")
        raise HTTPException(status_code=500, detail="Error creating tea")

@router.get("/teas", response_model=List[Tea], summary="List teas", operation_id="db_get_teas")
async def get_teas(service: TeaServiceDB):  # ← Cleaner!
    logger.info("Route: Fetching all teas from database")
    try:
        teas = await service.get_all_teas()
        logger.info(f"Route: Retrieved {len(teas)} teas from database")
        return teas
    except Exception as e:
        logger.error(f"Route: Error fetching teas - {str(e)}")
        raise HTTPException(status_code=500, detail="Error fetching teas")

@router.get("/teas/{tea_id}", response_model=Tea, summary="Get a tea by id", operation_id="db_get_tea")
async def get_tea(tea_id: int, service: TeaServiceDB):  # ← Cleaner!
    logger.info(f"Route: Fetching tea from database - id={tea_id}")
    try:
        tea = await service.get_tea_by_id(tea_id)
        if not tea:
            logger.warning(f"Route: Tea not found - id={tea_id}")
            raise ResourceNotFoundError("Tea", tea_id)
        return tea
    except ResourceNotFoundError:
        raise
    except Exception as e:
        logger.error(f"Route: Error fetching tea - {str(e)}")
        raise HTTPException(status_code=500, detail="Error fetching tea")

@router.put("/teas/{tea_id}", response_model=Tea, operation_id="db_update_tea")
async def update_tea(tea_id: int, tea: Tea, service: TeaServiceDB):  # ← Cleaner!
    logger.info(f"Route: Updating tea in database - id={tea_id}")
    try:
        updated_tea = await service.update_tea(tea_id, tea)
        if not updated_tea:
            logger.warning(f"Route: Tea not found for update - id={tea_id}")
            raise ResourceNotFoundError("Tea", tea_id)
        logger.info(f"Route: Tea updated successfully - id={tea_id}")
        return updated_tea
    except ResourceNotFoundError:
        raise
    except Exception as e:
        logger.error(f"Route: Error updating tea - {str(e)}")
        raise HTTPException(status_code=500, detail="Error updating tea")

@router.patch("/teas/{tea_id}", response_model=Tea, summary="Update fields of a tea", operation_id="db_patch_tea")
async def patch_tea(tea_id: int, tea_update: TeaUpdate, service: TeaServiceDB):  # ← Cleaner!
    logger.info(f"Route: Patching tea in database - id={tea_id}")
    try:
        patched_tea = await service.patch_tea(tea_id, tea_update)
        if not patched_tea:
            logger.warning(f"Route: Tea not found for patch - id={tea_id}")
            raise ResourceNotFoundError("Tea", tea_id)
        logger.info(f"Route: Tea patched successfully - id={tea_id}")
        return patched_tea
    except ResourceNotFoundError:
        raise
    except Exception as e:
        logger.error(f"Route: Error patching tea - {str(e)}")
        raise HTTPException(status_code=500, detail="Error patching tea")

@router.delete("/teas/{tea_id}", summary="Delete a tea", operation_id="db_delete_tea")
async def delete_tea(tea_id: int, service: TeaServiceDB):  # ← Cleaner!
    logger.info(f"Route: Deleting tea from database - id={tea_id}")
    try:
        deleted = await service.delete_tea(tea_id)
        if not deleted:
            logger.warning(f"Route: Tea not found for deletion - id={tea_id}")
            raise ResourceNotFoundError("Tea", tea_id)
        logger.info(f"Route: Tea deleted successfully - id={tea_id}")
        return {"message": f"Tea deleted with id: {tea_id}"}
    except ResourceNotFoundError:
        raise
    except Exception as e:
        logger.error(f"Route: Error deleting tea - {str(e)}")
        raise HTTPException(status_code=500, detail="Error deleting tea")   
