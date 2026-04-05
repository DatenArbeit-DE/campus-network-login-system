<template>
  <div class="dashboard-container">
    <!-- 导航栏 -->
    <el-header class="dashboard-header">
      <div class="header-left">
        <h1>校园网登录系统</h1>
      </div>
      <div class="header-right">
        <el-dropdown @command="handleCommand">
          <span class="user-info">
            <el-avatar :size="32" :src="user?.avatar_url">
              {{ user?.full_name?.charAt(0) || 'U' }}
            </el-avatar>
            <span class="user-name">{{ user?.full_name }}</span>
            <el-icon><arrow-down /></el-icon>
          </span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="profile">
                <el-icon><user /></el-icon>
                个人资料
              </el-dropdown-item>
              <el-dropdown-item command="loginHistory">
                <el-icon><clock /></el-icon>
                登录历史
              </el-dropdown-item>
              <el-dropdown-item command="devices">
                <el-icon><monitor /></el-icon>
                设备管理
              </el-dropdown-item>
              <el-dropdown-item divided command="logout">
                <el-icon><switch-button /></el-icon>
                退出登录
              </el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </el-header>

    <!-- 主内容区 -->
    <el-container class="main-container">
      <!-- 侧边栏 -->
      <el-aside width="200px" class="sidebar">
        <el-menu
          :default-active="activeMenu"
          class="sidebar-menu"
          @select="handleMenuSelect"
        >
          <el-menu-item index="dashboard">
            <el-icon><house /></el-icon>
            <span>仪表板</span>
          </el-menu-item>
          <el-menu-item index="profile">
            <el-icon><user /></el-icon>
            <span>个人资料</span>
          </el-menu-item>
          <el-menu-item index="loginHistory">
            <el-icon><clock /></el-icon>
            <span>登录历史</span>
          </el-menu-item>
          <el-menu-item index="devices">
            <el-icon><monitor /></el-icon>
            <span>设备管理</span>
          </el-menu-item>
          <el-menu-item v-if="isAdmin" index="admin">
            <el-icon><setting /></el-icon>
            <span>管理员面板</span>
          </el-menu-item>
        </el-menu>
      </el-aside>

      <!-- 内容区 -->
      <el-main class="content">
        <div class="welcome-card">
          <h2>欢迎回来，{{ user?.full_name }}！</h2>
          <p>上次登录时间：{{ formatLastLogin(user?.last_login) }}</p>
        </div>

        <div class="stats-grid">
          <el-card class="stat-card">
            <div class="stat-content">
              <el-icon class="stat-icon" color="#409eff"><user /></el-icon>
              <div class="stat-info">
                <div class="stat-value">{{ user?.role === 'student' ? '学生' : user?.role === 'teacher' ? '教师' : user?.role === 'staff' ? '职员' : '管理员' }}</div>
                <div class="stat-label">用户角色</div>
              </div>
            </div>
          </el-card>

          <el-card class="stat-card">
            <div class="stat-content">
              <el-icon class="stat-icon" color="#67c23a"><school /></el-icon>
              <div class="stat-info">
                <div class="stat-value">{{ user?.department || '未设置' }}</div>
                <div class="stat-label">院系/部门</div>
              </div>
            </div>
          </el-card>

          <el-card class="stat-card">
            <div class="stat-content">
              <el-icon class="stat-icon" color="#e6a23c"><document /></el-icon>
              <div class="stat-info">
                <div class="stat-value">{{ user?.student_id || '未设置' }}</div>
                <div class="stat-label">学号/工号</div>
              </div>
            </div>
          </el-card>

          <el-card class="stat-card">
            <div class="stat-content">
              <el-icon class="stat-icon" color="#f56c6c"><warning /></el-icon>
              <div class="stat-info">
                <div class="stat-value">{{ user?.failed_login_attempts || 0 }}</div>
                <div class="stat-label">失败登录次数</div>
              </div>
            </div>
          </el-card>
        </div>

        <div class="quick-actions">
          <h3>快速操作</h3>
          <div class="actions-grid">
            <el-card class="action-card" @click="goToProfile">
              <div class="action-content">
                <el-icon class="action-icon"><edit /></el-icon>
                <div class="action-text">编辑个人资料</div>
              </div>
            </el-card>

            <el-card class="action-card" @click="goToLoginHistory">
              <div class="action-content">
                <el-icon class="action-icon"><histogram /></el-icon>
                <div class="action-text">查看登录历史</div>
              </div>
            </el-card>

            <el-card class="action-card" @click="goToDevices">
              <div class="action-content">
                <el-icon class="action-icon"><monitor /></el-icon>
                <div class="action-text">管理设备</div>
              </div>
            </el-card>

            <el-card v-if="isAdmin" class="action-card" @click="goToAdmin">
              <div class="action-content">
                <el-icon class="action-icon"><setting /></el-icon>
                <div class="action-text">管理员面板</div>
              </div>
            </el-card>
          </div>
        </div>
      </el-main>
    </el-container>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import {
  House,
  User,
  Clock,
  Monitor,
  Setting,
  ArrowDown,
  SwitchButton,
  Edit,
  Histogram,
  School,
  Document,
  Warning
} from '@element-plus/icons-vue'

const router = useRouter()
const authStore = useAuthStore()
const activeMenu = ref('dashboard')

const user = computed(() => authStore.user)
const isAdmin = computed(() => authStore.isAdmin)

const formatLastLogin = (dateString) => {
  if (!dateString) return '从未登录'

  const date = new Date(dateString)
  return date.toLocaleString('zh-CN')
}

const handleCommand = (command) => {
  switch (command) {
    case 'profile':
      router.push('/profile')
      break
    case 'loginHistory':
      router.push('/login-history')
      break
    case 'devices':
      router.push('/devices')
      break
    case 'logout':
      authStore.logout()
      break
  }
}

const handleMenuSelect = (index) => {
  switch (index) {
    case 'dashboard':
      router.push('/dashboard')
      break
    case 'profile':
      router.push('/profile')
      break
    case 'loginHistory':
      router.push('/login-history')
      break
    case 'devices':
      router.push('/devices')
      break
    case 'admin':
      router.push('/admin')
      break
  }
}

const goToProfile = () => router.push('/profile')
const goToLoginHistory = () => router.push('/login-history')
const goToDevices = () => router.push('/devices')
const goToAdmin = () => router.push('/admin')

onMounted(() => {
  // 确保用户信息已加载
  if (!authStore.user) {
    authStore.fetchUserInfo()
  }
})
</script>

<style scoped>
.dashboard-container {
  min-height: 100vh;
  background-color: #f5f7fa;
}

.dashboard-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: white;
  border-bottom: 1px solid #e4e7ed;
  padding: 0 24px;
  height: 60px;
}

.header-left h1 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: #303133;
}

.user-info {
  display: flex;
  align-items: center;
  cursor: pointer;
  padding: 8px 12px;
  border-radius: 6px;
  transition: background-color 0.3s;
}

.user-info:hover {
  background-color: #f5f7fa;
}

.user-name {
  margin: 0 8px;
  font-weight: 500;
  color: #303133;
}

.main-container {
  height: calc(100vh - 60px);
}

.sidebar {
  background: white;
  border-right: 1px solid #e4e7ed;
}

.sidebar-menu {
  border-right: none;
  height: 100%;
}

.content {
  padding: 24px;
}

.welcome-card {
  background: white;
  border-radius: 8px;
  padding: 24px;
  margin-bottom: 24px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.welcome-card h2 {
  margin: 0 0 8px 0;
  color: #303133;
}

.welcome-card p {
  margin: 0;
  color: #909399;
  font-size: 14px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card {
  cursor: default;
}

.stat-card:hover {
  transform: translateY(-2px);
  transition: transform 0.3s;
}

.stat-content {
  display: flex;
  align-items: center;
}

.stat-icon {
  font-size: 40px;
  margin-right: 16px;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 14px;
  color: #909399;
}

.quick-actions h3 {
  margin: 0 0 16px 0;
  color: #303133;
}

.actions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
}

.action-card {
  cursor: pointer;
  transition: all 0.3s;
}

.action-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
}

.action-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20px;
}

.action-icon {
  font-size: 48px;
  color: #409eff;
  margin-bottom: 12px;
}

.action-text {
  font-size: 16px;
  font-weight: 500;
  color: #303133;
  text-align: center;
}

@media (max-width: 768px) {
  .sidebar {
    width: 60px;
  }

  .sidebar-menu :deep(.el-menu-item span) {
    display: none;
  }

  .stats-grid {
    grid-template-columns: 1fr;
  }

  .actions-grid {
    grid-template-columns: 1fr;
  }
}
</style>