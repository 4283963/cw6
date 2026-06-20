from pydantic import BaseModel
from typing import List, Dict, Tuple
from datetime import date


class DailyStats(BaseModel):
    date: str
    views: int
    likes: int
    comments: int


class VideoStats(BaseModel):
    video_id: str
    title: str
    publish_date: str
    views: int
    likes: int
    comments: int


class RetentionRate(BaseModel):
    date: str
    rate: float
    description: str


class AgeDistribution(BaseModel):
    age_range: str
    count: int
    percentage: float


class RegionData(BaseModel):
    region: str
    count: int
    percentage: float


class FanProfile(BaseModel):
    age_distribution: List[AgeDistribution]
    region_distribution: List[RegionData]
    heatmap_data: List[List]


class ViralPoint(BaseModel):
    date: str
    views: int
    growth_rate: float
    baseline_avg: float
    multiplier: float
    is_recent: bool
    title: str
    tip: str


class AnalyticsResponse(BaseModel):
    creator_id: str
    period_days: int
    start_date: str
    end_date: str
    daily_stats: List[DailyStats]
    total_views: int
    total_likes: int
    total_comments: int
    avg_engagement_rate: float
    retention_rates: List[RetentionRate]
    fan_profile: FanProfile
    top_videos: List[VideoStats]
    viral_points: List[ViralPoint]
