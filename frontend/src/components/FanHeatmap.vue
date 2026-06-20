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

      const xData = this.fanProfile.age_distribution.map((d) => d.age_range)
      const yData = this.fanProfile.region_distribution.slice(0, 15).map((d) => d.region)
      const heatData = this.fanProfile.heatmap_data

      const option = {
        tooltip: {
          position: 'top',
          formatter: (params) => {
            const [x, y, value] = params.data
            return `${xData[x]} × ${yData[y]}<br/>粉丝浓度指数: ${value}`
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
          max: 3,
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
            data: heatData,
            label: {
              show: true,
              fontSize: 10,
              formatter: (params) => params.data[2].toFixed(1),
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

      this.chart.setOption(option, true)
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
