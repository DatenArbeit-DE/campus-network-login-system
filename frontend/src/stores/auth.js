import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import axios from 'axios'
import router from '@/router'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const token = ref(localStorage.getItem('access_token') || null)
  const isLoading = ref(false)
  const error = ref(null)

  // 计算属性
  const isAuthenticated = computed(() => !!token.value)
  const isAdmin = computed(() => user.value?.role === 'admin')

  // 设置token
  const setToken = (newToken) => {
    token.value = newToken
    localStorage.setItem('access_token', newToken)
    // 设置axios默认请求头
    if (newToken) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${newToken}`
    } else {
      delete axios.defaults.headers.common['Authorization']
    }
  }

  // 清除token
  const clearToken = () => {
    token.value = null
    localStorage.removeItem('access_token')
    delete axios.defaults.headers.common['Authorization']
  }

  // 登录
  const login = async (username, password) => {
    isLoading.value = true
    error.value = null

    try {
      const formData = new FormData()
      formData.append('username', username)
      formData.append('password', password)

      const response = await axios.post(`${API_BASE_URL}/auth/login`, formData, {
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded'
        }
      })

      const { access_token, refresh_token } = response.data
      setToken(access_token)
      localStorage.setItem('refresh_token', refresh_token)

      // 获取用户信息
      await fetchUserInfo()

      // 跳转到仪表板
      router.push('/dashboard')

      return { success: true }
    } catch (err) {
      error.value = err.response?.data?.detail || '登录失败'
      return { success: false, error: error.value }
    } finally {
      isLoading.value = false
    }
  }

  // 注册
  const register = async (userData) => {
    isLoading.value = true
    error.value = null

    try {
      const response = await axios.post(`${API_BASE_URL}/auth/register`, userData)

      // 自动登录
      await login(userData.username, userData.password)

      return { success: true, data: response.data }
    } catch (err) {
      error.value = err.response?.data?.detail || '注册失败'
      return { success: false, error: error.value }
    } finally {
      isLoading.value = false
    }
  }

  // 获取用户信息
  const fetchUserInfo = async () => {
    if (!token.value) return

    try {
      const response = await axios.get(`${API_BASE_URL}/auth/me`)
      user.value = response.data
    } catch (err) {
      console.error('获取用户信息失败:', err)
      // token可能已过期，清除token
      if (err.response?.status === 401) {
        logout()
      }
    }
  }

  // 登出
  const logout = () => {
    clearToken()
    user.value = null
    localStorage.removeItem('refresh_token')
    router.push('/login')
  }

  // 刷新token
  const refreshToken = async () => {
    const refreshToken = localStorage.getItem('refresh_token')
    if (!refreshToken) {
      logout()
      return false
    }

    try {
      const response = await axios.post(`${API_BASE_URL}/auth/refresh`, {
        refresh_token: refreshToken
      })

      const { access_token, refresh_token } = response.data
      setToken(access_token)
      localStorage.setItem('refresh_token', refresh_token)

      return true
    } catch (err) {
      console.error('刷新token失败:', err)
      logout()
      return false
    }
  }

  // 修改密码
  const changePassword = async (oldPassword, newPassword) => {
    try {
      await axios.put(`${API_BASE_URL}/users/me/password`, {
        old_password: oldPassword,
        new_password: newPassword
      })
      return { success: true }
    } catch (err) {
      return {
        success: false,
        error: err.response?.data?.detail || '修改密码失败'
      }
    }
  }

  // 更新用户信息
  const updateProfile = async (profileData) => {
    try {
      const response = await axios.put(`${API_BASE_URL}/users/me`, profileData)
      user.value = response.data
      return { success: true, data: response.data }
    } catch (err) {
      return {
        success: false,
        error: err.response?.data?.detail || '更新失败'
      }
    }
  }

  // 初始化axios拦截器
  const setupAxiosInterceptors = () => {
    // 请求拦截器
    axios.interceptors.request.use(
      (config) => {
        // 添加token到请求头
        if (token.value) {
          config.headers.Authorization = `Bearer ${token.value}`
        }
        return config
      },
      (error) => {
        return Promise.reject(error)
      }
    )

    // 响应拦截器
    axios.interceptors.response.use(
      (response) => response,
      async (error) => {
        const originalRequest = error.config

        // 如果是401错误且不是刷新token的请求
        if (error.response?.status === 401 && !originalRequest._retry) {
          originalRequest._retry = true

          // 尝试刷新token
          const refreshed = await refreshToken()
          if (refreshed) {
            // 重新发起原始请求
            originalRequest.headers.Authorization = `Bearer ${token.value}`
            return axios(originalRequest)
          }
        }

        return Promise.reject(error)
      }
    )
  }

  // 初始化
  setupAxiosInterceptors()

  return {
    user,
    token,
    isLoading,
    error,
    isAuthenticated,
    isAdmin,
    setToken,
    clearToken,
    login,
    register,
    fetchUserInfo,
    logout,
    refreshToken,
    changePassword,
    updateProfile
  }
})