import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000,
})

export const getCreatorAnalytics = async (creatorId, days = 30) => {
  try {
    const response = await api.get(`/analytics/${creatorId}`, {
      params: { days },
    })
    return response.data
  } catch (error) {
    console.error('获取数据分析失败:', error)
    throw error
  }
}

export const healthCheck = async () => {
  try {
    const response = await api.get('/health')
    return response.data
  } catch (error) {
    console.error('健康检查失败:', error)
    throw error
  }
}
