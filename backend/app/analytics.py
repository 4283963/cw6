import pandas as pd
import numpy as np
from typing import List, Dict, Tuple
from .data_loader import (
    generate_mock_video_data,
    generate_mock_video_list,
    generate_mock_fan_age_data,
    generate_mock_fan_region_data,
)
from .models import (
    DailyStats,
    VideoStats,
    RetentionRate,
    AgeDistribution,
    RegionData,
    FanProfile,
    AnalyticsResponse,
)


def calculate_daily_stats(video_df: pd.DataFrame) -> List[DailyStats]:
    daily_stats = []
    for _, row in video_df.iterrows():
        daily_stats.append(DailyStats(
            date=str(row["date"]),
            views=int(row["views"]),
            likes=int(row["likes"]),
            comments=int(row["comments"]),
        ))
    return daily_stats


def calculate_retention_rates(video_df: pd.DataFrame, window: int = 7) -> List[RetentionRate]:
    rates = []
    views = video_df["views"].values.astype(float)
    dates = video_df["date"].values

    for i in range(len(views)):
        if i < window:
            start_idx = 0
        else:
            start_idx = i - window

        window_views = views[start_idx:i + 1]

        if len(window_views) >= 2:
            baseline = window_views[0]
            current = window_views[-1]
            if baseline > 0:
                rate = round((current / baseline) * 100, 2)
            else:
                rate = 100.0
        else:
            rate = 100.0

        if rate >= 100:
            description = "增长趋势"
        elif rate >= 80:
            description = "稳定"
        elif rate >= 60:
            description = "轻微下降"
        else:
            description = "需要关注"

        rates.append(RetentionRate(
            date=str(dates[i]),
            rate=rate,
            description=description,
        ))

    return rates


def calculate_engagement_metrics(video_df: pd.DataFrame) -> Tuple[int, int, int, float]:
    total_views = int(video_df["views"].sum())
    total_likes = int(video_df["likes"].sum())
    total_comments = int(video_df["comments"].sum())

    if total_views > 0:
        avg_engagement = round(((total_likes + total_comments) / total_views) * 100, 2)
    else:
        avg_engagement = 0.0

    return total_views, total_likes, total_comments, avg_engagement


def calculate_fan_profile(age_df: pd.DataFrame, region_df: pd.DataFrame) -> FanProfile:
    age_distribution = []
    for _, row in age_df.iterrows():
        age_distribution.append(AgeDistribution(
            age_range=str(row["age_range"]),
            count=int(row["count"]),
            percentage=float(row["percentage"]),
        ))

    region_distribution = []
    for _, row in region_df.iterrows():
        region_distribution.append(RegionData(
            region=str(row["region"]),
            count=int(row["count"]),
            percentage=float(row["percentage"]),
        ))

    heatmap_data = _build_heatmap_matrix(age_df, region_df)

    return FanProfile(
        age_distribution=age_distribution,
        region_distribution=region_distribution,
        heatmap_data=heatmap_data,
    )


def _build_heatmap_matrix(age_df: pd.DataFrame, region_df: pd.DataFrame) -> List[List]:
    age_ranges = age_df["age_range"].tolist()
    regions = region_df["region"].tolist()

    age_percentages = age_df.set_index("age_range")["percentage"].to_dict()
    region_percentages = region_df.set_index("region")["percentage"].to_dict()

    np.random.seed(42)
    heatmap_data = []

    for region_idx, region in enumerate(regions):
        region_weight = region_percentages.get(region, 0)
        for age_idx, age_range in enumerate(age_ranges):
            age_weight = age_percentages.get(age_range, 0)
            base_value = (region_weight * age_weight) / 100.0
            noise = np.random.normal(0, 0.3)
            value = round(max(0, base_value + noise), 2)

            heatmap_data.append([age_idx, region_idx, value])

    return heatmap_data


def build_video_stats(video_list_df: pd.DataFrame) -> List[VideoStats]:
    videos = []
    for _, row in video_list_df.iterrows():
        videos.append(VideoStats(
            video_id=str(row["video_id"]),
            title=str(row["title"]),
            publish_date=str(row["publish_date"]),
            views=int(row["views"]),
            likes=int(row["likes"]),
            comments=int(row["comments"]),
        ))
    return videos


def get_full_analytics(creator_id: str, days: int = 30) -> AnalyticsResponse:
    video_df = generate_mock_video_data(creator_id, days)
    video_list_df = generate_mock_video_list(creator_id)
    age_df = generate_mock_fan_age_data(creator_id)
    region_df = generate_mock_fan_region_data(creator_id)

    daily_stats = calculate_daily_stats(video_df)
    retention_rates = calculate_retention_rates(video_df)
    total_views, total_likes, total_comments, avg_engagement = calculate_engagement_metrics(video_df)
    fan_profile = calculate_fan_profile(age_df, region_df)
    top_videos = build_video_stats(video_list_df.head(5))

    return AnalyticsResponse(
        creator_id=creator_id,
        period_days=days,
        start_date=str(video_df["date"].iloc[0]),
        end_date=str(video_df["date"].iloc[-1]),
        daily_stats=daily_stats,
        total_views=total_views,
        total_likes=total_likes,
        total_comments=total_comments,
        avg_engagement_rate=avg_engagement,
        retention_rates=retention_rates,
        fan_profile=fan_profile,
        top_videos=top_videos,
    )
