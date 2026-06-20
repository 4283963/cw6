<template>
  <div>
    <div ref="chartRef" class="chart-container"></div>
    <div v-if="recentViralHints.length > 0" class="viral-hint-panel">
      <div v-for="(hint, idx) in recentViralHints" :key="idx" class="viral-hint">
        <span class="viral-emoji">🔥</span>
        <span class="viral-text"><strong>{{ hint.title }}</strong>（{{ hint.date }}）：{{ hint.tip }}</span>
      </div>
    </div>
  </div>
</template>

<script>
import * as echarts from 'echarts'

export default {
  name: 'PlayTrendChart',
  props: {
    dailyStats: {
      type: Array,
      required: true,
    },
    viralPoints: {
      type: Array,
      default: () => [],
    },
  },
  data() {
    return {
      chart: null,
    }
  },
  computed: {
    recentViralHints() {
      if (!Array.isArray(this.viralPoints)) return []
      return this.viralPoints.filter((p) => p && p.is_recent).map((p) => ({
        date: p.date || '',
        title: p.title || '🔥 近期爆款',
        tip: p.tip || '快去评论区互动吧~',
      }))
    },
  },
  watch: {
    dailyStats: {
      deep: true,
      handler() {
        this.updateChart()
      },
    },
    viralPoints: {
      deep: true,
      handler() {
        this.updateChart()
      },
    },
  },
  mounted() {
    this.initChart()
    this.updateChart()
    window.addEventListener('resize', this.handleResize)
  },
  beforeUnmount() {
    window.removeEventListener('resize', this.handleResize)
    if (this.chart) {
      this.chart.dispose()
    }
  },
  methods: {
    initChart() {
      this.chart = echarts.init(this.$refs.chartRef)
    },
    handleResize() {
      if (this.chart) {
        this.chart.resize()
      }
    },
    _buildMarkPoints(validStats) {
      const markPoints = []
      if (!Array.isArray(this.viralPoints) || this.viralPoints.length === 0) {
        return markPoints
      }
      const dateToIndex = new Map()
      validStats.forEach((d, i) => {
        dateToIndex.set(String(d.date), i)
      })
      for (const vp of this.viralPoints) {
        if (!vp) continue
        const dateStr = String(vp.date || '')
        const idx = dateToIndex.get(dateStr)
        if (idx === undefined || !Number.isFinite(idx)) continue
        const isRecent = !!vp.is_recent
        const mult = Number(vp.multiplier) || 0
        const growth = Number(vp.growth_rate) || 0
        const tip = String(vp.tip || (isRecent ? '近期爆款，快去互动！' : '爆款点'))
        const symbolSize = isRecent ? 36 : Math.min(30, 22 + mult * 2)
        markPoints.push({
          name: vp.title || (isRecent ? '🔥 近期爆款' : '🔥 爆款'),
          coord: [idx, Number(vp.views) || 0],
          value: isRecent ? '🔥近期' : '🔥爆款',
          symbol: 'pin',
          symbolSize,
          symbolRotate: 0,
          itemStyle: {
            color: isRecent ? '#ff1f1f' : '#ff7a45',
            borderColor: isRecent ? '#8b0000' : '#d4380d',
            borderWidth: isRecent ? 3 : 2,
            shadowBlur: 15,
            shadowColor: isRecent ? 'rgba(255, 31, 31, 0.65)' : 'rgba(255, 122, 69, 0.5)',
          },
          label: {
            show: true,
            formatter: isRecent ? '🔥新' : '🔥',
            color: '#fff',
            fontWeight: 'bold',
            fontSize: isRecent ? 13 : 11,
          },
          tooltip: {
            formatter: () => {
              const multText = mult >= 1 ? mult.toFixed(1) + 'x' : '—'
              const growthText = growth >= 10000 ? (growth / 10000).toFixed(2) + '万' : Number(growth).toLocaleString()
              return `
<div style="font-weight:bold;color:${isRecent ? '#ff1f1f' : '#ff7a45'};margin-bottom:4px;">
  ${isRecent ? '🔥 近期爆款点' : '🔥 爆款检测点'}
</div>
<div style="font-size:12px;line-height:1.6;">
  <div><b>日期</b>：${dateStr}</div>
  <div><b>当日播放</b>：${(Number(vp.views) || 0).toLocaleString()}</div>
  <div><b>当日增速</b>：+${growthText}</div>
  <div><b>历史平均增速</b>：${(Number(vp.baseline_avg) || 0).toLocaleString()}</div>
  <div><b>超基线</b>：${multText}</div>
  <hr style="margin:4px 0;border:none;border-top:1px dashed #ccc;"/>
  <div style="color:${isRecent ? '#cf1322' : '#d4380d'};font-weight:500;">${tip}</div>
</div>`
            },
          },
        })
      }
      return markPoints
    },
    updateChart() {
      if (!this.chart) return
      if (!Array.isArray(this.dailyStats) || this.dailyStats.length === 0) {
        this.chart.clear()
        return
      }

      const validStats = this.dailyStats.filter(
        (d) => d && d.date && Number.isFinite(d.views)
      )
      if (validStats.length === 0) {
        this.chart.clear()
        return
      }

      const dates = validStats.map((d) => String(d.date).slice(5))
      const views = validStats.map((d) => Number(d.views) || 0)
      const likes = validStats.map((d) => (Number.isFinite(d.likes) ? Number(d.likes) : 0))
      const comments = validStats.map((d) => (Number.isFinite(d.comments) ? Number(d.comments) : 0))

      const maxViews = Math.max(...views, 1)
      const markPoints = this._buildMarkPoints(validStats)

      const option = {
        tooltip: {
          trigger: 'axis',
          axisPointer: {
            type: 'cross',
          },
          formatter: (params) => {
            if (!params || !params.length) return ''
            const rows = params
              .filter((p) => p && Number.isFinite(p.value) && typeof p.data !== 'object')
              .map((p) => {
                const v = p.value
                const fmt = v >= 10000 ? (v / 10000).toFixed(1) + '万' : v.toLocaleString()
                return `${p.marker}${p.seriesName}: ${fmt}`
              })
            const name = params[0]?.name || ''
            return `${name}<br/>${rows.join('<br/>')}`
          },
        },
        legend: {
          data: ['播放量', '点赞量', '评论量'],
          top: 0,
        },
        grid: {
          left: '3%',
          right: '4%',
          bottom: '3%',
          top: markPoints.length > 0 ? '18%' : '15%',
          containLabel: true,
        },
        xAxis: {
          type: 'category',
          boundaryGap: false,
          data: dates,
          axisLabel: {
            rotate: 45,
            fontSize: 10,
          },
        },
        yAxis: [
          {
            type: 'value',
            name: '播放量',
            position: 'left',
            min: 0,
            axisLabel: {
              formatter: (value) => {
                if (!Number.isFinite(value)) return '0'
                if (value >= 10000) return (value / 10000).toFixed(1) + '万'
                return String(value)
              },
            },
          },
          {
            type: 'value',
            name: '互动量',
            position: 'right',
            min: 0,
            axisLabel: {
              formatter: (value) => {
                if (!Number.isFinite(value)) return '0'
                if (value >= 10000) return (value / 10000).toFixed(1) + '万'
                return String(value)
              },
            },
          },
        ],
        series: [
          {
            name: '播放量',
            type: 'line',
            smooth: true,
            symbol: 'circle',
            symbolSize: 6,
            yAxisIndex: 0,
            data: views,
            lineStyle: {
              width: 3,
              color: '#1890ff',
            },
            itemStyle: {
              color: '#1890ff',
            },
            areaStyle: {
              color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: 'rgba(24, 144, 255, 0.3)' },
                { offset: 1, color: 'rgba(24, 144, 255, 0.05)' },
              ]),
            },
            markPoint: markPoints.length > 0 ? {
              symbol: 'pin',
              silent: false,
              data: markPoints,
            } : undefined,
          },
          {
            name: '点赞量',
            type: 'line',
            smooth: true,
            symbol: 'circle',
            symbolSize: 5,
            yAxisIndex: 1,
            data: likes,
            lineStyle: {
              width: 2,
              color: '#ff4d4f',
            },
            itemStyle: {
              color: '#ff4d4f',
            },
          },
          {
            name: '评论量',
            type: 'line',
            smooth: true,
            symbol: 'circle',
            symbolSize: 5,
            yAxisIndex: 1,
            data: comments,
            lineStyle: {
              width: 2,
              color: '#52c41a',
            },
            itemStyle: {
              color: '#52c41a',
            },
          },
        ],
      }

      try {
        this.chart.setOption(option, true)
      } catch (e) {
        console.error('PlayTrendChart render error:', e)
        this.chart.clear()
      }
    },
  },
}
</script>

<style scoped>
.chart-container {
  width: 100%;
  height: 400px;
}

.viral-hint-panel {
  margin-top: 10px;
  padding: 10px 14px;
  background: linear-gradient(90deg, #fff1f0 0%, #fff2e8 100%);
  border: 1px solid #ffa39e;
  border-radius: 8px;
  animation: viral-pulse 2s ease-in-out infinite;
}

.viral-hint {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 4px 0;
}

.viral-hint + .viral-hint {
  border-top: 1px dashed #ffccc7;
  padding-top: 8px;
  margin-top: 4px;
}

.viral-emoji {
  font-size: 18px;
  flex-shrink: 0;
  animation: fire-flicker 0.8s ease-in-out infinite alternate;
}

.viral-text {
  font-size: 13px;
  color: #5c0011;
  line-height: 1.6;
}

@keyframes viral-pulse {
  0%, 100% {
    box-shadow: 0 0 0 rgba(255, 77, 79, 0.15);
  }
  50% {
    box-shadow: 0 0 12px rgba(255, 77, 79, 0.35);
  }
}

@keyframes fire-flicker {
  from {
    transform: scale(1) rotate(-2deg);
    filter: brightness(1);
  }
  to {
    transform: scale(1.15) rotate(2deg);
    filter: brightness(1.3);
  }
}
</style>
