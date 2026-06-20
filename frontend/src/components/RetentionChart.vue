<template>
  <div ref="chartRef" class="chart-container"></div>
</template>

<script>
import * as echarts from 'echarts'

export default {
  name: 'RetentionChart',
  props: {
    retentionRates: {
      type: Array,
      required: true,
    },
  },
  data() {
    return {
      chart: null,
    }
  },
  watch: {
    retentionRates: {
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
    updateChart() {
      if (!this.chart) return
      if (!Array.isArray(this.retentionRates) || this.retentionRates.length === 0) {
        this.chart.clear()
        return
      }

      const dates = this.retentionRates
        .map((d) => (d && d.date ? String(d.date).slice(5) : ''))
      const rates = this.retentionRates
        .map((d) => (d && Number.isFinite(d.rate) ? Number(d.rate) : 100.0))

      if (dates.length === 0 || rates.length === 0) {
        this.chart.clear()
        return
      }

      const safeThis = this
      const option = {
        tooltip: {
          trigger: 'axis',
          formatter: (params) => {
            if (!params || !params.length) return ''
            const data = params[0]
            if (!data || !Number.isFinite(data.dataIndex)) return ''
            const item = safeThis.retentionRates[data.dataIndex]
            if (!item) return ''
            const value = Number.isFinite(data.value) ? data.value : 0
            const desc = item.description || '—'
            return `${data.name}<br/>留存率: ${value}%<br/>状态: ${desc}`
          },
        },
        grid: {
          left: '3%',
          right: '4%',
          bottom: '3%',
          top: '10%',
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
        yAxis: {
          type: 'value',
          name: '留存率 (%)',
          min: 0,
          max: 150,
          axisLabel: {
            formatter: '{value}%',
          },
          splitLine: {
            lineStyle: {
              type: 'dashed',
            },
          },
        },
        series: [
          {
            name: '留存率',
            type: 'line',
            smooth: true,
            symbol: 'circle',
            symbolSize: 6,
            data: rates,
            lineStyle: {
              width: 3,
              color: '#faad14',
            },
            itemStyle: {
              color: (params) => {
                const v = Number.isFinite(params.value) ? params.value : 100
                if (v >= 100) return '#52c41a'
                if (v >= 80) return '#faad14'
                if (v >= 60) return '#fa8c16'
                return '#ff4d4f'
              },
            },
            areaStyle: {
              color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: 'rgba(250, 173, 20, 0.3)' },
                { offset: 1, color: 'rgba(250, 173, 20, 0.05)' },
              ]),
            },
            markLine: {
              silent: true,
              lineStyle: {
                type: 'dashed',
              },
              data: [
                {
                  yAxis: 100,
                  label: {
                    formatter: '基准线 100%',
                  },
                },
              ],
            },
          },
        ],
      }

      try {
        this.chart.setOption(option, true)
      } catch (e) {
        console.error('RetentionChart render error:', e)
        this.chart.clear()
      }
    },
  },
}
</script>

<style scoped>
.chart-container {
  width: 100%;
  height: 350px;
}
</style>
