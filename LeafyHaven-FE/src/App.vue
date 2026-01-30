<script setup lang="ts">
import { RouterView } from 'vue-router'
import Navigation from './components/Navigation.vue'
import Footer from './components/Footer.vue'
import PasswordProtection from './components/PasswordProtection.vue'
</script>

<template>
  <PasswordProtection>
    <div id="app">
      <!-- 导航栏 -->
      <Navigation />
      
      <!-- 主要内容区域 -->
      <main class="main-content">
        <RouterView />
      </main>
      
      <!-- 底部导航 -->
      <Footer />
    </div>
  </PasswordProtection>
</template>

<style scoped>
#app {
  min-height: 100vh;
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
  display: flex;
  flex-direction: column;
  background: linear-gradient(135deg, #f8fffe 0%, #f0f9ff 100%);
}

.main-content {
  flex: 1;
}
</style>
