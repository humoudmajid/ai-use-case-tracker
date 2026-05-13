from fastapi import APIRouter
from services.stats_service import get_stats_summary

router = APIRouter()


@router.get("/api/stats")
def get_stats():
    return get_stats_summary()
