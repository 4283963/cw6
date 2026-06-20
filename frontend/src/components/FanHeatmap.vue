<template>
  <div ref="chartRef" class="chart-container"></div>
</template>

<script>
import * as echarts from 'echarts'

export default {
  name: 'FanHeatmap',
  props: {
    fanProfile: {
      type: Object,
      required: true,
    },
  },
  data() {
    return {
      chart: null,
    }
  },
  watch: {
    fanProfile: {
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
      if (!this.chart || !this.fanProfile) return

      const ageDist = Array.isArray(this.fanProfile.age_distribution) ? this.fanProfile.age_distribution : []
      const regionDist = Array.isArray(this.fanProfile.region_distribution) ? this.fanProfile.region_distribution : []
      const heatmapData = Array.isArray(this.fanProfile.heatmap_data) ? this.fanProfile.heatmap_data : []

      if (ageDist.length === 0 || regionDist.length === 0) {
        this.chart.clear()
        return
      }

      const xData = ageDist.map((d) => d.age_range).filter(Boolean)
      const yData = regionDist.slice(0, 15).map((d) => d.region).filter(Boolean)
      const validHeatData = heatmapData.filter((item) => {
        return Array.isArray(item) && item.length === 3
          && Number.isFinite(item[0]) && Number.isFinite(item[1]) && Number.isFinite(item[2])
          && item[0] >= 0 && item[0] < xData.length
          && item[1] >= 0 && item[1] < yData.length
      })

      if (xData.length === 0 || yData.length === 0) {
        this.chart.clear()
        return
      }

      const maxHeatValue = validHeatData.length > 0
        ? Math.max(...validHeatData.map((d) => d[2]), 1)
        : 1

      const option = {
        tooltip: {
          position: 'top',
          formatter: (params) => {
            if (!params || !params.data) return ''
            const data = params.data
            if (!Array.isArray(data) || data.length < 3) return ''
            const [x, y, value] = data
            const xName = xData[x] || '未知'
            const yName = yData[y] || '未知'
            const v = Number.isFinite(value) ? Number(value).toFixed(2) : '0.00'
            return `${xName} × ${yName}<br/>粉丝浓度指数: ${v}`
          },
        },
        grid: {
          left: '12%',
          right: '8%',
          bottom: '15%',
          top: '5%',
        },
        xAxis: {
          type: 'category',
          data: xData,
          splitArea: {
            show: true,
          },
          axisLabel: {
            fontSize: 12,
          },
          name: '年龄段',
          nameLocation: 'middle',
          nameGap: 35,
        },
        yAxis: {
          type: 'category',
          data: yData,
          splitArea: {
            show: true,
          },
          axisLabel: {
            fontSize: 11,
          },
          name: '地域',
          nameLocation: 'middle',
          nameGap: 60,
        },
        visualMap: {
          min: 0,
          max: Math.max(maxHeatValue, 0.5),
          calculable: true,
          orient: 'horizontal',
          left: 'center',
          bottom: '0%',
          inRange: {
            color: [
              '#313695',
              '#4575b4',
              '#74add1',
              '#abd9e9',
              '#e0f3f8',
              '#ffffbf',
              '#fee090',
              '#fdae61',
              '#f46d43',
              '#d73027',
              '#a50026',
            ],
          },
        },
        series: [
          {
            name: '粉丝浓度',
            type: 'heatmap',
            data: validHeatData,
            label: {
              show: true,
              fontSize: 10,
              formatter: (params) => {
                if (!params || !params.data) return ''
                const v = params.data[2]
                return Number.isFinite(v) ? Number(v).toFixed(1) : '0'
              },
            },
            emphasis: {
              itemStyle: {
                shadowBlur: 10,
                shadowColor: 'rgba(0, 0, 0, 0.5)',
              },
            },
          },
        ],
      }

      try {
        this.chart.setOption(option, true)
      } catch (e) {
        console.error('FanHeatmap render error:', e)
        this.chart.clear()
      }
    },
  },
}
</script>

<style scoped>
.chart-container {
  width: 100%;
  height: 600px;
}
</style>
