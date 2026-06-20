<template>
  <div class="dashboard">
    <header class="header">
      <div class="header-left">
        <h1 class="title">创作者数据分析中心</h1>
        <p class="subtitle" v-if="analyticsData">{{ dateRange }} · 近{{ analyticsData.period_days }}天</p>
      </div>
      <div class="header-right">
        <div class="search-bar">
          <input
            v-model="inputCreatorId"
            type="text"
            placeholder="输入创作者ID"
            class="search-input"
            @keyup.enter="handleSearch"
          />
          <select v-model="days" class="days-select">
            <option :value="7">近7天</option>
            <option :value="15">近15天</option>
            <option :value="30">近30天</option>
          </select>
          <button @click="handleSearch" class="search-btn" :disabled="loading">
            {{ loading ? '加载中...' : '查询' }}
          </button>
        </div>
      </div>
    </header>

    <div v-if="error" class="error-banner">
      {{ error }}
    </div>
    <div v-if="componentError" class="warn-banner">
      {{ componentError }}
    </div>
    <div v-if="recentViralBanner" class="viral-banner">
      <span class="viral-fire">🔥</span>
      <span>{{ recentViralBanner }}</span>
    </div>

    <main v-if="analyticsData && !loading" class="main-content">
      <section class="stats-section">
        <StatsCard title="总播放量" :value="safeTotalViews" icon="▶" color="#1890ff" />
        <StatsCard title="总点赞量" :value="safeTotalLikes" icon="♥" color="#ff4d4f" />
        <StatsCard title="总评论量" :value="safeTotalComments" icon="💬" color="#52c41a" />
        <StatsCard title="平均互动率" :value="safeAvgEngagement + '%'" icon="📊" color="#faad14" />
      </section>

      <section class="charts-section">
        <div class="chart-card full-width">
          <div class="card-header">
            <h2 class="card-title">播放趋势分析</h2>
          </div>
          <div class="card-body">
            <div v-if="safeDailyStats.length === 0" class="empty-state">
              <div class="empty-icon">📭</div>
              <p>暂无播放数据，发布第一条视频后即可查看趋势</p>
            </div>
            <PlayTrendChart v-else :daily-stats="safeDailyStats" :viral-points="safeViralPoints" />
          </div>
        </div>

        <div class="chart-row">
          <div class="chart-card">
            <div class="card-header">
              <h2 class="card-title">每日留存率趋势</h2>
            </div>
            <div class="card-body">
              <div v-if="safeRetentionRates.length === 0" class="empty-state">
                <div class="empty-icon">📊</div>
                <p>暂无留存率数据</p>
              </div>
              <RetentionChart v-else :retention-rates="safeRetentionRates" />
            </div>
          </div>

          <div class="chart-card">
            <div class="card-header">
              <h2 class="card-title">粉丝年龄分布</h2>
            </div>
            <div class="card-body">
              <div v-if="safeAgeData.length === 0" class="empty-state">
                <div class="empty-icon">👥</div>
                <p>暂无粉丝数据</p>
              </div>
              <AgePieChart v-else :age-data="safeAgeData" />
            </div>
          </div>
        </div>

        <div class="chart-card full-width">
          <div class="card-header">
            <h2 class="card-title">粉丝画像热力图（地域 × 年龄）</h2>
          </div>
          <div class="card-body">
            <div v-if="safeFanProfile.heatmap_data.length === 0 || safeFanProfile.age_distribution.length === 0" class="empty-state">
              <div class="empty-icon">🗺️</div>
              <p>暂无粉丝画像数据，积累粉丝后可查看地域×年龄热力图</p>
            </div>
            <FanHeatmap v-else :fan-profile="safeFanProfile" />
          </div>
        </div>

        <div class="chart-card full-width">
          <div class="card-header">
            <h2 class="card-title">热门视频 Top 5</h2>
          </div>
          <div class="card-body">
            <div v-if="safeTopVideos.length === 0" class="empty-state">
              <div class="empty-icon">🎬</div>
              <p>还没有发布视频，快去创作吧！</p>
            </div>
            <VideoList v-else :videos="safeTopVideos" />
          </div>
        </div>
      </section>
    </main>

    <div v-else-if="loading" class="loading-state">
      <div class="spinner"></div>
      <p>正在加载数据分析...</p>
    </div>
  </div>
</template>

<script>
import { getCreatorAnalytics } from './api/analytics.js'
import PlayTrendChart from './components/PlayTrendChart.vue'
import FanHeatmap from './components/FanHeatmap.vue'
import RetentionChart from './components/RetentionChart.vue'
import StatsCard from './components/StatsCard.vue'
import VideoList from './components/VideoList.vue'
import AgePieChart from './components/AgePieChart.vue'

export default {
  name: 'App',
  components: {
    PlayTrendChart,
    FanHeatmap,
    RetentionChart,
    StatsCard,
    VideoList,
    AgePieChart,
  },
  data() {
    return {
      creatorId: 'creator_001',
      inputCreatorId: 'creator_001',
      days: 30,
      loading: false,
      analyticsData: null,
      error: null,
      componentError: null,
    }
  },
  errorCaptured(err, vm, info) {
    console.error('子组件渲染错误:', err, info)
    this.componentError = '部分图表渲染失败，请刷新页面重试'
    return false
  },
  computed: {
    dateRange() {
      if (!this.analyticsData) return ''
      const start = this.analyticsData.start_date || ''
      const end = this.analyticsData.end_date || ''
      return `${start} 至 ${end}`
    },
    safeDailyStats() {
      return (this.analyticsData && this.analyticsData.daily_stats) || []
    },
    safeRetentionRates() {
      return (this.analyticsData && this.analyticsData.retention_rates) || []
    },
    safeFanProfile() {
      if (!this.analyticsData || !this.analyticsData.fan_profile) {
        return {
          age_distribution: [],
          region_distribution: [],
          heatmap_data: [],
        }
      }
      return {
        age_distribution: this.analyticsData.fan_profile.age_distribution || [],
        region_distribution: this.analyticsData.fan_profile.region_distribution || [],
        heatmap_data: this.analyticsData.fan_profile.heatmap_data || [],
      }
    },
    safeAgeData() {
      return this.safeFanProfile.age_distribution
    },
    safeTopVideos() {
      return (this.analyticsData && this.analyticsData.top_videos) || []
    },
    safeTotalViews() {
      return Number(this.analyticsData?.total_views) || 0
    },
    safeTotalLikes() {
      return Number(this.analyticsData?.total_likes) || 0
    },
    safeTotalComments() {
      return Number(this.analyticsData?.total_comments) || 0
    },
    safeAvgEngagement() {
      const v = Number(this.analyticsData?.avg_engagement_rate)
      return Number.isFinite(v) ? v : 0
    },
    safeViralPoints() {
      const arr = this.analyticsData?.viral_points
      return Array.isArray(arr) ? arr : []
    },
    recentViralBanner() {
      const recent = this.safeViralPoints.filter((p) => p && p.is_recent)
      if (recent.length === 0) return null
      const dates = [...new Set(recent.map((p) => p.date).filter(Boolean))]
      return `发现 ${recent.length} 个近期爆款点（${dates.join('、')}），增速超过历史平均3倍！快去评论区互动抓住流量窗口`
    },
  },
  mounted() {
    this.fetchAnalytics()
  },
  methods: {
    async fetchAnalytics() {
      if (!this.creatorId.trim()) {
        this.error = '请输入创作者ID'
        return
      }
      this.loading = true
      this.error = null
      this.componentError = null
      this.analyticsData = null
      try {
        const data = await getCreatorAnalytics(this.creatorId, this.days)
        if (data && typeof data === 'object') {
          this.analyticsData = data
        } else {
          this.error = '后端返回数据格式异常'
          this.analyticsData = this._buildEmptyData()
        }
      } catch (e) {
        console.error('请求失败:', e)
        if (e.response && e.response.status === 400) {
          this.error = e.response.data?.detail || '请求参数错误'
        } else {
          this.error = '加载数据失败，请检查后端服务是否正常运行'
        }
        this.analyticsData = this._buildEmptyData()
      } finally {
        this.loading = false
      }
    },
    handleSearch() {
      this.creatorId = this.inputCreatorId.trim()
      this.fetchAnalytics()
    },
    _buildEmptyData() {
      const today = new Date()
      const start = new Date()
      start.setDate(today.getDate() - (this.days - 1))
      const fmt = (d) => d.toISOString().slice(0, 10)
      return {
        creator_id: this.creatorId,
        period_days: this.days,
        start_date: fmt(start),
        end_date: fmt(today),
        daily_stats: [],
        total_views: 0,
        total_likes: 0,
        total_comments: 0,
        avg_engagement_rate: 0,
        retention_rates: [],
        fan_profile: {
          age_distribution: [],
          region_distribution: [],
          heatmap_data: [],
        },
        top_videos: [],
        viral_points: [],
      }
    },
  },
}
</script>

<style scoped>
.dashboard {
  min-height: 100vh;
  padding: 24px;
  max-width: 1600px;
  margin: 0 auto;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  padding: 20px 24px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.title {
  font-size: 24px;
  font-weight: 700;
  color: #1a1a1a;
}

.subtitle {
  font-size: 14px;
  color: #888;
  margin-top: 4px;
}

.search-bar {
  display: flex;
  gap: 10px;
  align-items: center;
}

.search-input {
  padding: 10px 16px;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  font-size: 14px;
  width: 200px;
  outline: none;
  transition: border-color 0.2s;
}

.search-input:focus {
  border-color: #1890ff;
}

.days-select {
  padding: 10px 12px;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  font-size: 14px;
  background: #fff;
  outline: none;
  cursor: pointer;
}

.search-btn {
  padding: 10px 24px;
  background: #1890ff;
  color: #fff;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.2s;
}

.search-btn:hover:not(:disabled) {
  background: #40a9ff;
}

.search-btn:disabled {
  background: #bfbfbf;
  cursor: not-allowed;
}

.error-banner {
  padding: 16px 24px;
  background: #fff2f0;
  border: 1px solid #ffccc7;
  color: #ff4d4f;
  border-radius: 8px;
  margin-bottom: 24px;
}

.warn-banner {
  padding: 16px 24px;
  background: #fffbe6;
  border: 1px solid #ffe58f;
  color: #d48806;
  border-radius: 8px;
  margin-bottom: 24px;
}

.empty-state {
  width: 100%;
  min-height: 280px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #999;
  background: #fafafa;
  border-radius: 8px;
  border: 1px dashed #e0e0e0;
}

.empty-icon {
  font-size: 56px;
  margin-bottom: 16px;
  opacity: 0.5;
}

.empty-state p {
  font-size: 15px;
  margin: 0;
}

.stats-section {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}

.charts-section {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.chart-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
}

.chart-card {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  overflow: hidden;
}

.full-width {
  width: 100%;
}

.card-header {
  padding: 16px 24px;
  border-bottom: 1px solid #f0f0f0;
}

.card-title {
  font-size: 16px;
  font-weight: 600;
  color: #1a1a1a;
}

.card-body {
  padding: 24px;
}

.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 24px;
  color: #888;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 3px solid #f0f0f0;
  border-top-color: #1890ff;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 16px;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.viral-banner {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 20px;
  padding: 14px 20px;
  background: linear-gradient(90deg, #fff1f0 0%, #ffccc7 50%, #fff2e8 100%);
  border: 2px solid #ff4d4f;
  border-radius: 10px;
  color: #5c0011;
  font-weight: 600;
  font-size: 14px;
  box-shadow: 0 0 0 rgba(255, 77, 79, 0.2);
  animation: viral-banner-pulse 1.6s ease-in-out infinite;
}

.viral-fire {
  font-size: 22px;
  animation: fire-jump 0.6s ease-in-out infinite alternate;
}

@keyframes viral-banner-pulse {
  0%, 100% {
    box-shadow: 0 0 0 rgba(255, 77, 79, 0.15);
    border-color: #ff4d4f;
  }
  50% {
    box-shadow: 0 0 20px rgba(255, 77, 79, 0.45);
    border-color: #ff1f1f;
  }
}

@keyframes fire-jump {
  from {
    transform: scale(1) rotate(-5deg) translateY(0);
    filter: brightness(1);
  }
  to {
    transform: scale(1.3) rotate(5deg) translateY(-2px);
    filter: brightness(1.4);
  }
}

@media (max-width: 1200px) {
  .stats-section {
    grid-template-columns: repeat(2, 1fr);
  }
  .chart-row {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .header {
    flex-direction: column;
    gap: 16px;
    align-items: stretch;
  }
  .search-bar {
    flex-wrap: wrap;
  }
  .search-input {
    width: 100%;
  }
  .stats-section {
    grid-template-columns: 1fr;
  }
}
</style>
