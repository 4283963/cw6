from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from .analytics import get_full_analytics
from .models import AnalyticsResponse
import logging
from datetime import datetime, timedelta
from typing import Optional

logger = logging.getLogger("creator-analytics")
logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="创作者数据分析API",
    description="短视频社区创作者后台数据分析系统",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _build_fallback_response(creator_id: str, days: int, error_msg: Optional[str] = None) -> dict:
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days - 1)
    if error_msg:
        logger.warning(f"Fallback response for creator={creator_id}: {error_msg}")
    return {
        "creator_id": creator_id,
        "period_days": days,
        "start_date": start_date.strftime("%Y-%m-%d"),
        "end_date": end_date.strftime("%Y-%m-%d"),
        "daily_stats": [],
        "total_views": 0,
        "total_likes": 0,
        "total_comments": 0,
        "avg_engagement_rate": 0.0,
        "retention_rates": [],
        "fan_profile": {
            "age_distribution": [],
            "region_distribution": [],
            "heatmap_data": [],
        },
        "top_videos": [],
        "viral_points": [],
    }


@app.get("/")
def root():
    return {
        "message": "创作者数据分析系统 API",
        "version": "1.0.0",
        "endpoints": {
            "full_analytics": "/api/analytics/{creator_id}",
            "health": "/api/health",
        },
    }


@app.get("/api/health")
def health_check():
    return {"status": "healthy", "service": "creator-analytics"}


@app.get("/api/analytics/{creator_id}", response_model=AnalyticsResponse)
def get_creator_analytics(
    creator_id: str,
    days: int = Query(30, ge=7, le=90, description="统计天数，范围7-90天"),
):
    if not creator_id or not creator_id.strip():
        raise HTTPException(status_code=400, detail="creator_id 不能为空")

    try:
        cid = creator_id.strip()
        result = get_full_analytics(cid, days)
        if result is None:
            return JSONResponse(
                status_code=200,
                content=_build_fallback_response(cid, days, "result is None"),
            )
        return result
    except HTTPException:
        raise
    except ValueError as ve:
        logger.error(f"ValueError processing creator={creator_id}: {ve}")
        return JSONResponse(
            status_code=200,
            content=_build_fallback_response(creator_id.strip(), days, f"ValueError: {ve}"),
        )
    except IndexError as ie:
        logger.error(f"IndexError processing creator={creator_id}: {ie}")
        return JSONResponse(
            status_code=200,
            content=_build_fallback_response(creator_id.strip(), days, f"IndexError: {ie}"),
        )
    except KeyError as ke:
        logger.error(f"KeyError processing creator={creator_id}: {ke}")
        return JSONResponse(
            status_code=200,
            content=_build_fallback_response(creator_id.strip(), days, f"KeyError: {ke}"),
        )
    except Exception as e:
        logger.exception(f"Unexpected error processing creator={creator_id}")
        return JSONResponse(
            status_code=200,
            content=_build_fallback_response(creator_id.strip(), days, f"{type(e).__name__}: {e}"),
        )
