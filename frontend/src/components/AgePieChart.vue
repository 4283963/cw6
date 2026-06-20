<template>
  <div ref="chartRef" class="chart-container"></div>
</template>

<script>
import * as echarts from 'echarts'

export default {
  name: 'AgePieChart',
  props: {
    ageData: {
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
    ageData: {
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
      if (!Array.isArray(this.ageData) || this.ageData.length === 0) {
        this.chart.clear()
        return
      }

      const colors = ['#667eea', '#764ba2', '#f093fb', '#f5576c', '#fa709a', '#fee140']

      const pieData = this.ageData
        .filter((item) => item && Number.isFinite(item.count) && item.age_range)
        .map((item, index) => ({
          value: Number(item.count) || 0,
          name: String(item.age_range),
          percentage: Number.isFinite(item.percentage) ? Number(item.percentage) : 0,
          itemStyle: {
            color: colors[index % colors.length],
          },
        }))

      const totalCount = pieData.reduce((sum, i) => sum + i.value, 0)
      if (totalCount <= 0) {
        this.chart.clear()
        return
      }

      const option = {
        tooltip: {
          trigger: 'item',
          formatter: (params) => {
            if (!params || !params.data) return ''
            const name = params.data.name || ''
            const value = params.data.value || 0
            const pct = Number.isFinite(params.percent) ? params.percent : 0
            return `${name}: ${value}人 (${pct.toFixed(1)}%)`
          },
        },
        legend: {
          orient: 'vertical',
          right: '5%',
          top: 'center',
        },
        series: [
          {
            name: '年龄分布',
            type: 'pie',
            radius: ['45%', '70%'],
            center: ['40%', '50%'],
            avoidLabelOverlap: false,
            itemStyle: {
              borderRadius: 8,
              borderColor: '#fff',
              borderWidth: 2,
            },
            label: {
              show: true,
              formatter: (p) => {
                if (!p || !p.data) return ''
                const pct = Number.isFinite(p.percent) ? p.percent.toFixed(1) : '0'
                return `${p.data.name || ''}\n${pct}%`
              },
              fontSize: 12,
            },
            emphasis: {
              label: {
                show: true,
                fontSize: 14,
                fontWeight: 'bold',
              },
            },
            labelLine: {
              show: true,
            },
            data: pieData,
          },
        ],
      }

      try {
        this.chart.setOption(option, true)
      } catch (e) {
        console.error('AgePieChart render error:', e)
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
