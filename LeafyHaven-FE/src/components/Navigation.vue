<script setup lang="ts">
import { ref } from 'vue'
import { RouterLink } from 'vue-router'

// 下拉菜单状态
const isGreeningDropdownOpen = ref(false)
const isExploreDropdownOpen = ref(false)
const isSimulatorDropdownOpen = ref(false)

// 切换Greening Awareness下拉菜单
const toggleGreeningDropdown = () => {
  isGreeningDropdownOpen.value = !isGreeningDropdownOpen.value
  isExploreDropdownOpen.value = false // 关闭其他下拉菜单
}

// 切换Explore Map下拉菜单
const toggleExploreDropdown = () => {
  isExploreDropdownOpen.value = !isExploreDropdownOpen.value
  isGreeningDropdownOpen.value = false // 关闭其他下拉菜单
}

// 关闭所有下拉菜单
const closeAllDropdowns = () => {
  isGreeningDropdownOpen.value = false
  isExploreDropdownOpen.value = false
  isSimulatorDropdownOpen.value = false
}
</script>

<template>
  <nav class="navbar">
    <div class="nav-container">
      <RouterLink to="/" class="nav-logo">
        <div class="logo-icon">
            <img src="/images/logo2.png" alt="LeafyHaven Logo" class="logo-img" />
        </div>
        <span class="logo-text">LeafyHaven</span>
      </RouterLink>
      
      <div class="nav-links">
        <RouterLink to="/" class="nav-link">Home</RouterLink>
        
        <!-- Explore Map 下拉菜单 -->
        <div class="dropdown-container" @mouseenter="toggleExploreDropdown" @mouseleave="closeAllDropdowns">
          <button class="nav-link dropdown-toggle" :class="{ active: isExploreDropdownOpen }">
            Explore Map
          </button>
          
          <div class="dropdown-menu" :class="{ show: isExploreDropdownOpen }">
            <RouterLink to="/explore/green-rooftop" class="dropdown-item" @click="closeAllDropdowns">
              Green Rooftop Suitability
            </RouterLink>
            <RouterLink to="/explore/heat-island" class="dropdown-item" @click="closeAllDropdowns">
              Heat Island
            </RouterLink>
          </div>
        </div>
        
        <!-- Greening Awareness 下拉菜单 -->
        <div class="dropdown-container" @mouseenter="toggleGreeningDropdown" @mouseleave="closeAllDropdowns">
          <button class="nav-link dropdown-toggle" :class="{ active: isGreeningDropdownOpen }">
            Greening Awareness
          </button>
          
          <div class="dropdown-menu" :class="{ show: isGreeningDropdownOpen }">
            <RouterLink to="/myths-facts" class="dropdown-item" @click="closeAllDropdowns">
              Myths & Facts
            </RouterLink>
            <RouterLink to="/types-greening" class="dropdown-item" @click="closeAllDropdowns">
              Types of Greening
            </RouterLink>
            <RouterLink to="/global-inspirations" class="dropdown-item" @click="closeAllDropdowns">
              Global Inspirations
            </RouterLink>
            <RouterLink to="/games" class="dropdown-item" @click="closeAllDropdowns">
              Games
            </RouterLink>
          </div>
        </div>
        
        <!-- Green Simulator 下拉菜单 -->
        <div class="dropdown-container" @mouseenter="isSimulatorDropdownOpen = true" @mouseleave="isSimulatorDropdownOpen = false">
          <button class="nav-link dropdown-toggle" :class="{ active: isSimulatorDropdownOpen }">
            Green Simulator
          </button>
          
          <div class="dropdown-menu" :class="{ show: isSimulatorDropdownOpen }">
            <RouterLink to="/green-simulator/static" class="dropdown-item" @click="closeAllDropdowns">
              Static Solution
            </RouterLink>
            <RouterLink to="/green-simulator/customizable" class="dropdown-item" @click="closeAllDropdowns">
              Customizable Solution
            </RouterLink>
            <RouterLink to="/green-simulator/grow-my-roof" class="dropdown-item" @click="closeAllDropdowns">
              Grow My Roof
            </RouterLink>
          </div>
        </div>
        <RouterLink to="/resources" class="nav-link">Encyclopedia</RouterLink>
      </div>
    </div>
  </nav>
</template>

<style scoped>
.navbar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid rgba(0, 0, 0, 0.1);
  z-index: 1000;
  padding: 1rem 0;
}

.nav-container {
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 2rem;
}

.nav-logo {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  text-decoration: none;
  color: inherit;
  transition: opacity 0.3s ease;
}

.nav-logo:hover {
  opacity: 0.8;
}

.logo-icon {
  font-size: 1.5rem;
  transform: translateY(4px);
}

.logo-text {
  font-size: 1.5rem;
  font-weight: bold;
  color: #2c5530;
}

.nav-links {
  display: flex;
  gap: 2rem;
  align-items: center;
}

.nav-link {
  text-decoration: none;
  color: #333;
  font-weight: 700;
  transition: color 0.3s ease;
  padding: 0.5rem 1rem;
  border-radius: 6px;
  background: none;
  border: none;
  cursor: pointer;
  font-size: 1rem;
  font-family: inherit;
}

.nav-link:hover {
  color: #4CAF50;
  background: rgba(76, 175, 80, 0.1);
}

.nav-link.router-link-active {
  color: #4CAF50;
  background: rgba(76, 175, 80, 0.1);
}

/* 下拉菜单样式 */
.dropdown-container {
  position: relative;
}

.dropdown-toggle {
  display: flex;
  align-items: center;
  font-weight: 700 !important;
}

.dropdown-menu {
  position: absolute;
  top: 100%;
  left: 0;
  background: white;
  border-radius: 8px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.15);
  min-width: 200px;
  opacity: 0;
  visibility: hidden;
  transform: translateY(-10px);
  transition: all 0.3s ease;
  border: 1px solid rgba(0, 0, 0, 0.1);
  margin-top: 0.5rem;
}

.dropdown-menu.show {
  opacity: 1;
  visibility: visible;
  transform: translateY(0);
}

.dropdown-item {
  display: block;
  padding: 0.75rem 1rem;
  color: #333;
  text-decoration: none;
  font-weight: 400;
  transition: all 0.3s ease;
  border-bottom: 1px solid rgba(0, 0, 0, 0.05);
}

.dropdown-item:last-child {
  border-bottom: none;
}

.dropdown-item:hover {
  background: rgba(76, 175, 80, 0.1);
  color: #4CAF50;
  transform: translateX(5px);
}

.dropdown-item.router-link-active {
  background: rgba(76, 175, 80, 0.15);
  color: #4CAF50;
}

@media (max-width: 768px) {
  .nav-container {
    flex-direction: column;
    gap: 1rem;
  }
  
  .nav-links {
    gap: 1rem;
    flex-wrap: wrap;
    justify-content: center;
  }
  
  .dropdown-menu {
    position: static;
    box-shadow: none;
    border: none;
    margin-top: 0;
    opacity: 1;
    visibility: visible;
    transform: none;
    display: none;
  }
  
  .dropdown-menu.show {
    display: block;
  }
  
  .dropdown-item {
    padding: 0.5rem 1rem;
    border-bottom: 1px solid rgba(0, 0, 0, 0.1);
  }
}
</style> 
<style scoped>
.logo-img {
  height: 32px;
  width: auto;
}
</style>