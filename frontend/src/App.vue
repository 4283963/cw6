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

    <main v-if="analyticsData && !loading" class="main-content">
      <section class="stats-section">
        <StatsCard title="总播放量" :value="analyticsData.total_views" icon="▶" color="#1890ff" />
        <StatsCard title="总点赞量" :value="analyticsData.total_likes" icon="♥" color="#ff4d4f" />
        <StatsCard title="总评论量" :value="analyticsData.total_comments" icon="💬" color="#52c41a" />
        <StatsCard title="平均互动率" :value="analyticsData.avg_engagement_rate + '%'" icon="📊" color="#faad14" />
      </section>

      <section class="charts-section">
        <div class="chart-card full-width">
          <div class="card-header">
            <h2 class="card-title">播放趋势分析</h2>
          </div>
          <div class="card-body">
            <PlayTrendChart :daily-stats="analyticsData.daily_stats" />
          </div>
        </div>

        <div class="chart-row">
          <div class="chart-card">
            <div class="card-header">
              <h2 class="card-title">每日留存率趋势</h2>
            </div>
            <div class="card-body">
              <RetentionChart :retention-rates="analyticsData.retention_rates" />
            </div>
          </div>

          <div class="chart-card">
            <div class="card-header">
              <h2 class="card-title">粉丝年龄分布</h2>
            </div>
            <div class="card-body">
              <AgePieChart :age-data="analyticsData.fan_profile.age_distribution" />
            </div>
          </div>
        </div>

        <div class="chart-card full-width">
          <div class="card-header">
            <h2 class="card-title">粉丝画像热力图（地域 × 年龄）</h2>
          </div>
          <div class="card-body">
            <FanHeatmap :fan-profile="analyticsData.fan_profile" />
          </div>
        </div>

        <div class="chart-card full-width">
          <div class="card-header">
            <h2 class="card-title">热门视频 Top 5</h2>
          </div>
          <div class="card-body">
            <VideoList :videos="analyticsData.top_videos" />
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
    }
  },
  computed: {
    dateRange() {
      if (!this.analyticsData) return ''
      return `${this.analyticsData.start_date} 至 ${this.analyticsData.end_date}`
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
      try {
        this.analyticsData = await getCreatorAnalytics(this.creatorId, this.days)
      } catch (e) {
        this.error = '加载数据失败，请检查后端服务是否正常运行'
      } finally {
        this.loading = false
      }
    },
    handleSearch() {
      this.creatorId = this.inputCreatorId.trim()
      this.fetchAnalytics()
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
