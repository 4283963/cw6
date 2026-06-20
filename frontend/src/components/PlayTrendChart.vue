<template>
  <div ref="chartRef" class="chart-container"></div>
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
  },
  data() {
    return {
      chart: null,
    }
  },
  watch: {
    dailyStats: {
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
      if (!this.chart || !this.dailyStats.length) return

      const dates = this.dailyStats.map((d) => d.date.slice(5))
      const views = this.dailyStats.map((d) => d.views)
      const likes = this.dailyStats.map((d) => d.likes)
      const comments = this.dailyStats.map((d) => d.comments)

      const option = {
        tooltip: {
          trigger: 'axis',
          axisPointer: {
            type: 'cross',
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
          top: '15%',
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
            axisLabel: {
              formatter: (value) => {
                if (value >= 10000) return (value / 10000).toFixed(1) + '万'
                return value
              },
            },
          },
          {
            type: 'value',
            name: '互动量',
            position: 'right',
            axisLabel: {
              formatter: (value) => {
                if (value >= 10000) return (value / 10000).toFixed(1) + '万'
                return value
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

      this.chart.setOption(option, true)
    },
  },
}
</script>

<style scoped>
.chart-container {
  width: 100%;
  height: 400px;
}
</style>
