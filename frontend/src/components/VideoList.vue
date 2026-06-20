<template>
  <div class="video-list">
    <table class="video-table">
      <thead>
        <tr>
          <th class="col-rank">排名</th>
          <th class="col-title">视频标题</th>
          <th class="col-date">发布日期</th>
          <th class="col-num">播放量</th>
          <th class="col-num">点赞量</th>
          <th class="col-num">评论量</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="(video, index) in videos" :key="video.video_id" class="video-row">
          <td class="col-rank">
            <span class="rank-badge" :class="'rank-' + (index + 1)">{{ index + 1 }}</span>
          </td>
          <td class="col-title">{{ video.title }}</td>
          <td class="col-date">{{ video.publish_date }}</td>
          <td class="col-num">{{ formatNum(video.views) }}</td>
          <td class="col-num like">{{ formatNum(video.likes) }}</td>
          <td class="col-num comment">{{ formatNum(video.comments) }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script>
export default {
  name: 'VideoList',
  props: {
    videos: {
      type: Array,
      required: true,
    },
  },
  methods: {
    formatNum(num) {
      if (num >= 10000) {
        return (num / 10000).toFixed(1) + '万'
      }
      return num.toLocaleString()
    },
  },
}
</script>

<style scoped>
.video-list {
  width: 100%;
  overflow-x: auto;
}

.video-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 14px;
}

.video-table th {
  background: #fafafa;
  padding: 14px 16px;
  text-align: left;
  font-weight: 600;
  color: #333;
  border-bottom: 2px solid #f0f0f0;
}

.video-table td {
  padding: 14px 16px;
  border-bottom: 1px solid #f5f5f5;
  color: #555;
}

.video-row:hover {
  background: #fafafa;
}

.col-rank {
  width: 80px;
  text-align: center;
}

.col-title {
  flex: 1;
}

.col-date {
  width: 120px;
  color: #999;
}

.col-num {
  width: 100px;
  text-align: right;
  font-weight: 500;
}

.col-num.like {
  color: #ff4d4f;
}

.col-num.comment {
  color: #52c41a;
}

.rank-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  font-weight: 700;
  font-size: 13px;
  background: #f0f0f0;
  color: #666;
}

.rank-1 {
  background: linear-gradient(135deg, #ffd700, #ffaa00);
  color: #fff;
}

.rank-2 {
  background: linear-gradient(135deg, #c0c0c0, #a0a0a0);
  color: #fff;
}

.rank-3 {
  background: linear-gradient(135deg, #cd7f32, #b8860b);
  color: #fff;
}
</style>
