<template>
  <div class="not-found">
    <h1>404</h1>
    <p>页面未找到</p>
    <router-link to="/dashboard">返回仪表盘</router-link>
  </div>
</template>

<script setup>
</script>

<style scoped>
.not-found {
  text-align: center;
  padding: 100px 20px;
}
h1 {
  font-size: 72px;
  color: #e74c3c;
}
p {
  font-size: 24px;
  color: #7f8c8d;
}
a {
  color: #3498db;
  text-decoration: none;
}
</style>
