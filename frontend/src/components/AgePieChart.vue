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
      if (!this.chart || !this.ageData.length) return

      const colors = ['#667eea', '#764ba2', '#f093fb', '#f5576c', '#fa709a', '#fee140']

      const pieData = this.ageData.map((item, index) => ({
        value: item.count,
        name: item.age_range,
        percentage: item.percentage,
        itemStyle: {
          color: colors[index % colors.length],
        },
      }))

      const option = {
        tooltip: {
          trigger: 'item',
          formatter: '{b}: {c}人 ({d}%)',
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
              formatter: '{b}\n{d}%',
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

      this.chart.setOption(option, true)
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
