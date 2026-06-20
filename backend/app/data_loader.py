import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random


NEW_USER_PREFIXES = ("new_", "fresh_", "test_", "empty_")
ZERO_USER_IDS = {"0", "nil", "null", "none", "zero"}


def _is_new_creator(creator_id: str) -> bool:
    cid = (creator_id or "").strip().lower()
    if not cid or cid in ZERO_USER_IDS:
        return True
    return any(cid.startswith(p) for p in NEW_USER_PREFIXES)


def generate_mock_video_data(creator_id: str, days: int = 30) -> pd.DataFrame:
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days - 1)
    date_range = pd.date_range(start=start_date, end=end_date, freq="D")

    np.random.seed(hash(creator_id) % 2**32)

    is_new = _is_new_creator(creator_id)
    data = []

    if is_new:
        for d in date_range:
            data.append({
                "date": d.strftime("%Y-%m-%d"),
                "views": 0,
                "likes": 0,
                "comments": 0,
            })
        return pd.DataFrame(data)

    base_views = np.random.randint(5000, 50000)

    for i, d in enumerate(date_range):
        trend_factor = 1 + 0.02 * i + np.random.normal(0, 0.05)
        weekend_bonus = 1.2 if d.dayofweek >= 5 else 1.0

        views = int(base_views * trend_factor * weekend_bonus * (1 + np.random.normal(0, 0.15)))
        likes = int(views * np.random.uniform(0.03, 0.08))
        comments = int(likes * np.random.uniform(0.1, 0.25))

        data.append({
            "date": d.strftime("%Y-%m-%d"),
            "views": max(0, views),
            "likes": max(0, likes),
            "comments": max(0, comments),
        })

    return pd.DataFrame(data)


def generate_mock_video_list(creator_id: str, count: int = 10) -> pd.DataFrame:
    end_date = datetime.now().date()
    np.random.seed(hash(creator_id + "_videos") % 2**32)

    columns = ["video_id", "title", "publish_date", "views", "likes", "comments"]

    if _is_new_creator(creator_id) or count <= 0:
        return pd.DataFrame(columns=columns)

    video_titles = [
        "每日分享 #生活vlog",
        "美食探店 - 这家店绝了",
        "教程：三分钟学会这个技巧",
        "旅行日记 - 海边日落",
        "开箱测评 - 最新款产品",
        "健身打卡 Day30",
        "萌宠日常 - 猫咪的一天",
        "穿搭分享 - 秋季新款",
        "科技数码 - 新品评测",
        "音乐翻唱 - 经典歌曲",
        "读书分享 - 本月推荐",
        "手工DIY - 家居改造",
    ]

    data = []
    for i in range(count):
        publish_date = end_date - timedelta(days=np.random.randint(1, 30))
        views = np.random.randint(1000, 200000)
        likes = int(views * np.random.uniform(0.02, 0.1))
        comments = int(likes * np.random.uniform(0.05, 0.3))

        data.append({
            "video_id": f"vid_{creator_id}_{i+1:03d}",
            "title": video_titles[i % len(video_titles)],
            "publish_date": publish_date.strftime("%Y-%m-%d"),
            "views": views,
            "likes": likes,
            "comments": comments,
        })

    df = pd.DataFrame(data)
    return df.sort_values("views", ascending=False).reset_index(drop=True)


def generate_mock_fan_age_data(creator_id: str, total_fans: int = 10000) -> pd.DataFrame:
    np.random.seed(hash(creator_id + "_age") % 2**32)

    age_ranges = ["<18", "18-24", "25-34", "35-44", "45-54", "55+"]
    result = pd.DataFrame({
        "age_range": age_ranges,
        "count": [0] * len(age_ranges),
    })

    is_new = _is_new_creator(creator_id) or total_fans <= 0

    if not is_new:
        weights = [0.08, 0.35, 0.30, 0.15, 0.08, 0.04]
        samples = np.random.choice(age_ranges, size=total_fans, p=weights)
        df = pd.DataFrame({"age_range": samples})
        counts = df["age_range"].value_counts().reindex(age_ranges).fillna(0).astype(int)
        result["count"] = counts.values

    total_count = int(result["count"].sum())
    if total_count > 0:
        result["percentage"] = (result["count"] / total_count * 100).round(2)
    else:
        result["percentage"] = 0.0

    return result


def generate_mock_fan_region_data(creator_id: str, total_fans: int = 10000) -> pd.DataFrame:
    np.random.seed(hash(creator_id + "_region") % 2**32)

    regions = [
        "北京", "上海", "广州", "深圳", "杭州", "成都", "武汉",
        "南京", "西安", "重庆", "苏州", "天津", "长沙", "郑州",
        "青岛", "厦门", "合肥", "福州", "济南", "大连",
    ]

    result = pd.DataFrame({
        "region": regions,
        "count": [0] * len(regions),
    })

    is_new = _is_new_creator(creator_id) or total_fans <= 0

    if not is_new:
        weights = np.array([
            0.12, 0.11, 0.09, 0.08, 0.07, 0.06, 0.05,
            0.05, 0.045, 0.045, 0.04, 0.04, 0.035, 0.035,
            0.03, 0.03, 0.025, 0.025, 0.025, 0.025,
        ])
        weights = weights / weights.sum()

        samples = np.random.choice(regions, size=total_fans, p=weights)
        df = pd.DataFrame({"region": samples})
        counts = df["region"].value_counts().reindex(regions).fillna(0).astype(int)
        result["count"] = counts.values

    total_count = int(result["count"].sum())
    if total_count > 0:
        result["percentage"] = (result["count"] / total_count * 100).round(2)
    else:
        result["percentage"] = 0.0

    return result.sort_values("count", ascending=False).reset_index(drop=True)
