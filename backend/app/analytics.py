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
    ViralPoint,
)


def calculate_daily_stats(video_df: pd.DataFrame) -> List[DailyStats]:
    daily_stats = []
    if video_df is None or video_df.empty:
        return daily_stats
    required_cols = {"date", "views", "likes", "comments"}
    if not required_cols.issubset(video_df.columns):
        return daily_stats
    for _, row in video_df.iterrows():
        try:
            daily_stats.append(DailyStats(
                date=str(row["date"]),
                views=int(row["views"]) if pd.notna(row["views"]) else 0,
                likes=int(row["likes"]) if pd.notna(row["likes"]) else 0,
                comments=int(row["comments"]) if pd.notna(row["comments"]) else 0,
            ))
        except (ValueError, TypeError):
            continue
    return daily_stats


def calculate_retention_rates(video_df: pd.DataFrame, window: int = 7) -> List[RetentionRate]:
    rates = []
    if video_df is None or video_df.empty:
        return rates
    required_cols = {"date", "views"}
    if not required_cols.issubset(video_df.columns):
        return rates

    try:
        views_series = video_df["views"].fillna(0)
        views = views_series.values.astype(float)
        dates = video_df["date"].values
    except (ValueError, TypeError):
        return rates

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
            elif current == 0:
                rate = 100.0
            else:
                rate = round(current * 100, 2)
        else:
            rate = 100.0

        if not np.isfinite(rate):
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
            rate=float(rate),
            description=description,
        ))

    return rates


def calculate_engagement_metrics(video_df: pd.DataFrame) -> Tuple[int, int, int, float]:
    if video_df is None or video_df.empty:
        return 0, 0, 0, 0.0
    required_cols = {"views", "likes", "comments"}
    if not required_cols.issubset(video_df.columns):
        return 0, 0, 0, 0.0

    try:
        total_views = int(video_df["views"].fillna(0).sum())
        total_likes = int(video_df["likes"].fillna(0).sum())
        total_comments = int(video_df["comments"].fillna(0).sum())
    except (ValueError, TypeError):
        return 0, 0, 0, 0.0

    if total_views > 0:
        avg_engagement = round(((total_likes + total_comments) / total_views) * 100, 2)
    else:
        avg_engagement = 0.0

    if not np.isfinite(avg_engagement):
        avg_engagement = 0.0

    return total_views, total_likes, total_comments, float(avg_engagement)


def calculate_fan_profile(age_df: pd.DataFrame, region_df: pd.DataFrame) -> FanProfile:
    age_distribution = []
    required_age_cols = {"age_range", "count", "percentage"}
    if age_df is not None and not age_df.empty and required_age_cols.issubset(age_df.columns):
        for _, row in age_df.iterrows():
            try:
                count_val = int(row["count"]) if pd.notna(row["count"]) else 0
                pct_val = float(row["percentage"]) if pd.notna(row["percentage"]) else 0.0
                if not np.isfinite(pct_val):
                    pct_val = 0.0
                age_distribution.append(AgeDistribution(
                    age_range=str(row["age_range"]),
                    count=count_val,
                    percentage=pct_val,
                ))
            except (ValueError, TypeError):
                continue

    region_distribution = []
    required_region_cols = {"region", "count", "percentage"}
    if region_df is not None and not region_df.empty and required_region_cols.issubset(region_df.columns):
        for _, row in region_df.iterrows():
            try:
                count_val = int(row["count"]) if pd.notna(row["count"]) else 0
                pct_val = float(row["percentage"]) if pd.notna(row["percentage"]) else 0.0
                if not np.isfinite(pct_val):
                    pct_val = 0.0
                region_distribution.append(RegionData(
                    region=str(row["region"]),
                    count=count_val,
                    percentage=pct_val,
                ))
            except (ValueError, TypeError):
                continue

    try:
        heatmap_data = _build_heatmap_matrix(age_df, region_df)
    except Exception:
        heatmap_data = []

    return FanProfile(
        age_distribution=age_distribution,
        region_distribution=region_distribution,
        heatmap_data=heatmap_data,
    )


def _build_heatmap_matrix(age_df: pd.DataFrame, region_df: pd.DataFrame) -> List[List]:
    if age_df is None or age_df.empty or region_df is None or region_df.empty:
        return []
    if "age_range" not in age_df.columns or "percentage" not in age_df.columns:
        return []
    if "region" not in region_df.columns or "percentage" not in region_df.columns:
        return []

    try:
        age_ranges = age_df["age_range"].tolist()
        regions = region_df["region"].tolist()

        age_percentages = age_df.fillna(0).set_index("age_range")["percentage"].to_dict()
        region_percentages = region_df.fillna(0).set_index("region")["percentage"].to_dict()
    except (ValueError, TypeError, KeyError):
        return []

    np.random.seed(42)
    heatmap_data = []

    for region_idx, region in enumerate(regions):
        region_weight = region_percentages.get(region, 0)
        try:
            region_weight = float(region_weight)
            if not np.isfinite(region_weight):
                region_weight = 0.0
        except (ValueError, TypeError):
            region_weight = 0.0

        for age_idx, age_range in enumerate(age_ranges):
            age_weight = age_percentages.get(age_range, 0)
            try:
                age_weight = float(age_weight)
                if not np.isfinite(age_weight):
                    age_weight = 0.0
            except (ValueError, TypeError):
                age_weight = 0.0

            base_value = (region_weight * age_weight) / 100.0
            noise = np.random.normal(0, 0.3)
            raw_value = base_value + noise
            value = round(max(0.0, raw_value if np.isfinite(raw_value) else 0.0), 2)

            heatmap_data.append([age_idx, region_idx, value])

    return heatmap_data


def detect_viral_points(video_df: pd.DataFrame, threshold_multiplier: float = 3.0,
                       min_abs_growth: float = 500.0, recent_days: int = 2) -> List[ViralPoint]:
    viral_points: List[ViralPoint] = []
    if video_df is None or video_df.empty:
        return viral_points
    required_cols = {"date", "views"}
    if not required_cols.issubset(video_df.columns):
        return viral_points
    if len(video_df) < 4:
        return viral_points

    try:
        views = video_df["views"].fillna(0).astype(float).values
        dates = video_df["date"].astype(str).values
    except (ValueError, TypeError, KeyError):
        return viral_points

    if np.all(views <= 0):
        return viral_points

    growth = np.zeros_like(views, dtype=float)
    growth[1:] = np.diff(views)
    for i in range(1, len(growth)):
        if growth[i] < 0:
            growth[i] = 0.0

    warmup = min(2, max(0, len(views) - 3))
    if warmup >= len(views) - 1:
        return viral_points

    historical = growth[warmup:]
    valid_history = historical[historical > 0]
    if len(valid_history) == 0:
        baseline_avg = max(min_abs_growth, np.mean(views[views > 0]) * 0.05 if np.any(views > 0) else min_abs_growth)
    else:
        baseline_avg = float(np.mean(valid_history))
        if baseline_avg < min_abs_growth * 0.5:
            baseline_avg = min_abs_growth * 0.5

    threshold = baseline_avg * threshold_multiplier
    recent_cutoff = len(views) - recent_days

    for i in range(warmup, len(views)):
        daily_growth = float(growth[i])
        if not np.isfinite(daily_growth):
            continue
        if daily_growth >= threshold and daily_growth >= min_abs_growth:
            if baseline_avg > 0:
                multiplier = round(daily_growth / baseline_avg, 2)
            else:
                multiplier = round(daily_growth / max(min_abs_growth, 1.0), 2)

            is_recent = i >= recent_cutoff
            current_views = int(views[i]) if np.isfinite(views[i]) else 0

            if is_recent:
                title = "🔥 近期爆款"
                tip = (f"该日播放量增速 {int(daily_growth):,}，是历史平均增速 {int(baseline_avg):,} 的"
                       f" {multiplier}倍！快去评论区与粉丝互动吧~")
            else:
                title = "🔥 爆款点"
                tip = (f"该日播放量增速 {int(daily_growth):,}，是历史平均增速 {int(baseline_avg):,} 的"
                       f" {multiplier}倍")

            try:
                viral_points.append(ViralPoint(
                    date=str(dates[i]),
                    views=current_views,
                    growth_rate=round(daily_growth, 2),
                    baseline_avg=round(baseline_avg, 2),
                    multiplier=float(multiplier),
                    is_recent=bool(is_recent),
                    title=title,
                    tip=tip,
                ))
            except (ValueError, TypeError):
                continue

    return viral_points


def build_video_stats(video_list_df: pd.DataFrame) -> List[VideoStats]:
    videos = []
    if video_list_df is None or video_list_df.empty:
        return videos
    required_cols = {"video_id", "title", "publish_date", "views", "likes", "comments"}
    if not required_cols.issubset(video_list_df.columns):
        return videos

    for _, row in video_list_df.head(5).iterrows():
        try:
            videos.append(VideoStats(
                video_id=str(row["video_id"]),
                title=str(row["title"]),
                publish_date=str(row["publish_date"]),
                views=int(row["views"]) if pd.notna(row["views"]) else 0,
                likes=int(row["likes"]) if pd.notna(row["likes"]) else 0,
                comments=int(row["comments"]) if pd.notna(row["comments"]) else 0,
            ))
        except (ValueError, TypeError):
            continue
    return videos


def get_full_analytics(creator_id: str, days: int = 30) -> AnalyticsResponse:
    from datetime import datetime, timedelta

    video_df = generate_mock_video_data(creator_id, days)
    video_list_df = generate_mock_video_list(creator_id)
    age_df = generate_mock_fan_age_data(creator_id)
    region_df = generate_mock_fan_region_data(creator_id)

    daily_stats = calculate_daily_stats(video_df)
    retention_rates = calculate_retention_rates(video_df)
    total_views, total_likes, total_comments, avg_engagement = calculate_engagement_metrics(video_df)
    fan_profile = calculate_fan_profile(age_df, region_df)
    top_videos = build_video_stats(video_list_df)
    viral_points = detect_viral_points(video_df)

    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days - 1)

    try:
        if video_df is not None and not video_df.empty and "date" in video_df.columns:
            start_date = str(video_df["date"].iloc[0])
            end_date = str(video_df["date"].iloc[-1])
    except (IndexError, KeyError, ValueError):
        start_date = start_date.strftime("%Y-%m-%d")
        end_date = end_date.strftime("%Y-%m-%d")

    if not isinstance(start_date, str):
        start_date = start_date.strftime("%Y-%m-%d")
    if not isinstance(end_date, str):
        end_date = end_date.strftime("%Y-%m-%d")

    return AnalyticsResponse(
        creator_id=creator_id,
        period_days=days,
        start_date=start_date,
        end_date=end_date,
        daily_stats=daily_stats,
        total_views=total_views,
        total_likes=total_likes,
        total_comments=total_comments,
        avg_engagement_rate=avg_engagement,
        retention_rates=retention_rates,
        fan_profile=fan_profile,
        top_videos=top_videos,
        viral_points=viral_points,
    )
