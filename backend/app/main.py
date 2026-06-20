from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from .analytics import get_full_analytics
from .models import AnalyticsResponse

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
    try:
        result = get_full_analytics(creator_id, days)
        return result
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"数据分析计算失败: {str(e)}",
        )
