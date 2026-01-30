<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'

const BASE_API_URL = 'https://api.toughtomatoproj.org/api/plants'

interface Plant {
  id: number
  commonName: string
  scientificName: string
  type: 'flower' | 'herb' | 'vegetable' | 'shrub'
  sunExposure: string
  waterNeeds: string
  image: string
  description: string
  benefits: string[]
  maintenance: string
  climate: string
  suitableForRoof: boolean
  lowMaintenance: boolean
  providesShade: boolean
  airPurifying: boolean
}

// --- 状态管理 ---
const isLoading = ref(true) 
const selectedListType = ref<'intensive' | 'extensive'>('extensive') 
// 💡 恢复搜索状态
const searchQuery = ref('') 

// 植物数据：从后端加载
const plants = ref<Plant[]>([]) 
const selectedPlant = ref<number | null>(null)

// --- 数据获取和切换逻辑 (保持不变) ---
const fetchPlants = async (type: 'intensive' | 'extensive') => {
  isLoading.value = true
  plants.value = []

  const endpoint = `${BASE_API_URL}/${type}`
  try {
    const response = await axios.get<Plant[]>(endpoint)
    plants.value = response.data
  } catch (error) {
    console.error(`Error fetching ${type} plants from ${endpoint}:`, error)
  } finally {
    isLoading.value = false
  }
}

const setListType = (type: 'intensive' | 'extensive') => {
  if (selectedListType.value === type) return
  
  selectedListType.value = type
  // 切换列表时，保留搜索状态不变
  fetchPlants(type)
}


// --- 核心变化：恢复搜索筛选逻辑 ---

const filteredPlants = computed(() => {
  // 如果搜索框为空，则返回全部植物
  if (!searchQuery.value) {
    return plants.value
  }
  
  const query = searchQuery.value.toLowerCase()

  return plants.value.filter(plant => {
    // 搜索逻辑：匹配常用名或科学名
    const matchesSearch = plant.commonName.toLowerCase().includes(query) ||
                         plant.scientificName.toLowerCase().includes(query)
    
    // 仅基于搜索框进行筛选
    return matchesSearch
  })
})


const showPlantDetail = (plantId: number) => {
  selectedPlant.value = plantId
}

const closePlantDetail = () => {
  selectedPlant.value = null
}


// --- 生命周期钩子 (保持不变) ---
onMounted(() => {
  fetchPlants(selectedListType.value) 
  
  const video = document.querySelector('.plants-background-video') as HTMLVideoElement
  if (video) {
    video.playbackRate = 1.0
    video.defaultPlaybackRate = 1.0
    
    const ensurePlayback = () => {
      if (video.paused || video.ended) {
        video.currentTime = 0
        video.play().catch(() => {})
      }
    }
    
    video.addEventListener('ended', () => {
      video.currentTime = 0
      video.play().catch(() => {})
    })
    
    video.addEventListener('loadstart', () => {
      video.play().catch(() => {})
    })
    
    video.addEventListener('canplay', () => {
      video.play().catch(() => {})
    })
    
    setInterval(ensurePlayback, 2000)
    
    document.addEventListener('visibilitychange', () => {
      if (!document.hidden) {
        ensurePlayback()
      }
    })
    
    video.play().catch(() => {})
  }
})
</script>

<template>
  <div class="encyclopedia">
    <section class="hero">
      <div class="hero-background">
        <div class="hero-pattern"></div>
        <div class="hero-overlay"></div>
      </div>
      
      <div class="hero-content">
        <h1 class="hero-title">
          Plant <span class="highlight">Encyclopedia</span>
        </h1>
        <p class="hero-description">
          Discover the perfect plants for your green rooftop. Learn about their care requirements, benefits, and ideal growing conditions.
        </p>
      </div>
    </section>

    <div class="main-content">
      <div class="search-section">
        
        <div class="search-container">
          <input 
            v-model="searchQuery"
            type="text" 
            placeholder="Search plants by name..."
            class="search-input"
          />
        </div>
        
        <div class="filter-buttons list-selector">
          <button 
            @click="setListType('extensive')"
            :class="{ active: selectedListType === 'extensive' }"
            class="filter-btn"
          >
            Extensive Plants
          </button>
          <button 
            @click="setListType('intensive')"
            :class="{ active: selectedListType === 'intensive' }"
            class="filter-btn"
          >
            Intensive Plants
          </button>
        </div>
        
        </div>

      <div class="plants-grid">
        <video 
          class="plants-background-video" 
          autoplay 
          muted 
          loop 
          playsinline
          preload="auto"
          webkit-playsinline
          x5-playsinline
          x5-video-player-type="h5"
          x5-video-player-fullscreen="true"
        >
          <source src="/images/plant2.mp4" type="video/mp4">
        </video>
        
        <div class="plants-overlay"></div>
        
        <div class="plants-content">
          <div v-if="isLoading" class="loading-message">
            Loading {{ selectedListType }} plants... 🌱
          </div>
          <div v-else-if="filteredPlants.length === 0" class="no-results-message">
            No plants found matching your search in the {{ selectedListType }} list.
          </div>

          <div 
            v-else
            v-for="plant in filteredPlants" 
            :key="plant.id"
            class="plant-card"
          >
            <div class="plant-image">
              <img :src="plant.image" :alt="plant.commonName">
            </div>
            <div class="plant-info">
              <h3 class="plant-name">{{ plant.commonName }}</h3>
              <p class="plant-scientific">{{ plant.scientificName }}</p>
              <div class="plant-tags">
                <span class="tag tag-type">{{ plant.type }}</span>
                <span class="tag tag-sun">☀️ {{ plant.sunExposure }}</span>
                <span class="tag tag-water">💧 {{ plant.waterNeeds }}</span>
                
              </div>
              <div class="plant-cta">
                <button @click="showPlantDetail(plant.id)" class="cta-button">
                  Explore More →
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div v-if="selectedPlant" class="modal-overlay" @click="closePlantDetail">
      <div class="modal-content" @click.stop>
        <button class="modal-close" @click="closePlantDetail">×</button>
        <div class="modal-body">
          <div class="modal-image">
            <img :src="plants.find((p: Plant) => p.id === selectedPlant)?.image" :alt="plants.find((p: Plant) => p.id === selectedPlant)?.commonName">
          </div>
          <div class="modal-text">
            <h2 class="modal-title">{{ plants.find((p: Plant) => p.id === selectedPlant)?.commonName }}</h2>
            <p class="modal-scientific">{{ plants.find((p: Plant) => p.id === selectedPlant)?.scientificName }}</p>
            
            <div class="modal-quick-info">
              <div class="modal-info-item">
                <span class="info-label">☀️ Sun:</span>
                <span class="info-value">{{ plants.find((p: Plant) => p.id === selectedPlant)?.sunExposure }}</span>
              </div>
              <div class="modal-info-item">
                <span class="info-label">💧 Water:</span>
                <span class="info-value">{{ plants.find((p: Plant) => p.id === selectedPlant)?.waterNeeds }}</span>
              </div>
              <div class="modal-info-item">
                <span class="info-label">🗺️ Region:</span>
                <span class="info-value">{{ plants.find((p: Plant) => p.id === selectedPlant)?.climate }}</span>
              </div>
            </div>

            <div class="modal-section">
              <h3>About This Plant</h3>
              <p>{{ plants.find((p: Plant) => p.id === selectedPlant)?.description }}</p>
            </div>

            

            <div class="modal-section">
              <h3>Special Features</h3>
              <div class="modal-features">
                <span v-if="plants.find((p: Plant) => p.id === selectedPlant)?.suitableForRoof" class="feature-tag">🏠 Roof Suitable</span>
                <span v-if="plants.find((p: Plant) => p.id === selectedPlant)?.lowMaintenance" class="feature-tag">✨ Low Maintenance</span>
                <span v-if="plants.find((p: Plant) => p.id === selectedPlant)?.providesShade" class="feature-tag">🌳 Provides Shade</span>
                <span v-if="plants.find((p: Plant) => p.id === selectedPlant)?.airPurifying" class="feature-tag">🌿 Air Purifying</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.search-section {
  position: relative;
  z-index: 2;
  padding: 3rem 2rem 2rem;
  max-width: 1400px;
  margin: 0 auto;
}

.search-container {
  margin-bottom: 2rem; 
}

.loading-message, .no-results-message {
  grid-column: 1 / -1; 
  text-align: center;
  padding: 4rem 2rem;
  font-size: 1.5rem;
  font-weight: 600;
  color: #2c5530;
  background: rgba(255, 255, 255, 0.9);
  border-radius: 20px;
  margin: 2rem auto;
  width: fit-content;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
  display: flex;
  align-items: center;
  gap: 1rem;
}

.list-selector {
  margin-top: 1rem;
}


.encyclopedia {
  min-height: auto;
  background: transparent;
}

/* Hero Section */
.hero {
  position: relative;
  height: 30vh;
  min-height: 300px;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  z-index: 10;
}

.hero-background {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, #ffc107 0%, #ffb300 100%);
}

.hero-pattern {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-image: 
    radial-gradient(circle at 20% 80%, rgba(255, 193, 7, 0.3) 0%, transparent 50%),
    radial-gradient(circle at 80% 20%, rgba(255, 179, 0, 0.3) 0%, transparent 50%);
}

.hero-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.2);
  z-index: 1;
}

.hero-content {
  position: relative;
  z-index: 2;
  text-align: center;
  max-width: 800px;
  padding: 0 2rem;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: flex-end;
  height: 100%;
  padding-bottom: 2rem;
}

.hero-title {
  font-size: 3.5rem;
  font-weight: 800;
  color: white;
  margin-bottom: 1.5rem;
  line-height: 1.1;
}

.highlight {
  color: #ffc107;
  font-weight: 800;
}

.hero-description {
  font-size: 1.3rem;
  color: white;
  line-height: 1.6;
  max-width: 600px;
  margin: 0 auto;
}

/* Main Content */
.main-content {
  position: relative;
  background: transparent;
  z-index: 1;
}

.search-input {
  width: 100%;
  max-width: 600px;
  padding: 1rem 1.5rem;
  font-size: 1rem;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-radius: 50px;
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(10px);
  transition: all 0.3s ease;
  display: block;
  margin: 0 auto;
}

.search-input:focus {
  outline: none;
  border-color: #4CAF50;
  box-shadow: 0 4px 20px rgba(76, 175, 80, 0.2);
}

.filter-buttons {
  display: flex;
  gap: 1rem;
  justify-content: center;
  flex-wrap: wrap;
}

.filter-btn {
  padding: 0.8rem 1.5rem;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-radius: 50px;
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(10px);
  color: #333;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.filter-btn:hover {
  background: rgba(76, 175, 80, 0.1);
  border-color: #4CAF50;
  transform: translateY(-2px);
}

.filter-btn.active {
  background: #4CAF50;
  color: white;
  border-color: #4CAF50;
}

/* Plants Grid with Video Background */
.plants-grid {
  position: relative;
  min-height: 100vh;
  padding: 2rem;
}

/* Video Background */
.plants-background-video {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  object-fit: cover;
  z-index: -10;
  pointer-events: none;
  will-change: transform;
  transform: translateZ(0);
  -webkit-transform: translateZ(0);
  -moz-transform: translateZ(0);
  -ms-transform: translateZ(0);
  -o-transform: translateZ(0);
  backface-visibility: hidden;
  -webkit-backface-visibility: hidden;
}

/* Overlay */
.plants-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  background: rgba(255, 255, 255, 0.3);
  z-index: -5;
  pointer-events: none;
}

/* Plants Content Grid */
.plants-content {
  position: relative;
  z-index: 3;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 2rem;
  max-width: 1400px;
  margin: 0 auto;
}

/* Plant Card */
.plant-card {
  background: rgba(255, 255, 255, 0.95);
  border-radius: 20px;
  overflow: hidden;
  transition: all 0.3s ease;
  border: 2px solid rgba(255, 255, 255, 0.3);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  backdrop-filter: blur(20px);
  display: flex;
  flex-direction: column;
}

.plant-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, rgba(76, 175, 80, 0.05) 0%, rgba(139, 195, 74, 0.05) 100%);
  opacity: 0;
  transition: opacity 0.3s ease;
  pointer-events: none;
  z-index: 1;
}

.plant-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.15);
  border-color: rgba(76, 175, 80, 0.5);
  background: #d4edda;
}

.plant-card:hover::before {
  background: transparent;
}

.plant-image {
  width: 100%;
  height: 250px;
  overflow: hidden;
  position: relative;
}

.plant-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.plant-card:hover .plant-image img {
  transform: scale(1.05);
}

.plant-info {
  padding: 1.5rem;
  flex: 1;
  display: flex;
  flex-direction: column;
  position: relative;
  z-index: 2;
}

.plant-name {
  font-size: 1.4rem;
  font-weight: 700;
  color: #2c5530;
  margin-bottom: 0.5rem;
  line-height: 1.3;
}

.plant-scientific {
  font-size: 1rem;
  color: #6c757d;
  font-style: italic;
  margin-bottom: 1rem;
}

.plant-tags {
  display: flex;
  gap: 0.5rem;
  margin-bottom: 1rem;
  flex-wrap: wrap;
}

.tag {
  padding: 0.4rem 0.8rem;
  background: rgba(76, 175, 80, 0.1);
  color: #2e7d32;
  border-radius: 20px;
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: capitalize;
  transition: all 0.3s ease;
  white-space: nowrap;
}

.tag-type {
  background: rgba(76, 175, 80, 0.15);
  color: #2e7d32;
  text-transform: capitalize;
}

.tag-sun {
  background: rgba(255, 193, 7, 0.15);
  color: #f57c00;
}

.tag-water {
  background: rgba(33, 150, 243, 0.15);
  color: #1976d2;
}

.tag-roof {
  background: rgba(156, 39, 176, 0.15);
  color: #7b1fa2;
}

.tag-maintenance {
  background: rgba(255, 152, 0, 0.15);
  color: #e65100;
}

.tag-air {
  background: rgba(76, 175, 80, 0.15);
  color: #388e3c;
}

.plant-card:hover .tag {
  transform: translateY(-2px);
}

.plant-cta {
  margin-top: auto;
}

.cta-button {
  width: 100%;
  padding: 0.8rem 1.2rem;
  background: #4CAF50;
  color: white;
  border: none;
  border-radius: 12px;
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
}

.cta-button:hover {
  background: #45a049;
  transform: translateX(4px);
}

/* Responsive Design */
@media (max-width: 1200px) {
  .plants-content {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .hero-title {
    font-size: 2.5rem;
  }
  
  .hero-description {
    font-size: 1.1rem;
  }
  
  .plants-content {
    grid-template-columns: repeat(2, 1fr);
    gap: 1.5rem;
  }
  
  .search-section {
    padding: 2rem 1rem 1rem;
  }
  
  .plants-grid {
    padding: 1rem;
  }
}

@media (max-width: 480px) {
  .plants-content {
    grid-template-columns: 1fr;
  }
  
  .hero-title {
    font-size: 2rem;
  }
}

/* Modal Styles */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 2rem;
  overflow-y: auto;
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

.modal-content {
  background: white;
  border-radius: 20px;
  max-width: 900px;
  width: 100%;
  max-height: 90vh;
  overflow-y: auto;
  position: relative;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  animation: slideUp 0.3s ease;
}

@keyframes slideUp {
  from {
    transform: translateY(50px);
    opacity: 0;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}

.modal-close {
  position: absolute;
  top: 1.5rem;
  right: 1.5rem;
  background: rgba(0, 0, 0, 0.5);
  color: white;
  border: none;
  width: 3rem;
  height: 3rem;
  border-radius: 50%;
  font-size: 2rem;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 10;
  transition: all 0.3s ease;
  line-height: 1;
  padding: 0;
}

.modal-close:hover {
  background: rgba(0, 0, 0, 0.8);
  transform: rotate(90deg);
}

.modal-body {
  display: grid;
  grid-template-columns: 350px 1fr;
  gap: 0;
}

.modal-image {
  width: 100%;
  height: 100%;
  overflow: hidden;
  border-radius: 20px 0 0 20px;
}

.modal-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.modal-text {
  padding: 3rem 3rem 3rem 2.5rem;
  overflow-y: auto;
  max-height: 90vh;
}

.modal-title {
  font-size: 2rem;
  font-weight: 800;
  color: #2c5530;
  margin-bottom: 0.5rem;
  line-height: 1.2;
}

.modal-scientific {
  font-size: 1.2rem;
  font-style: italic;
  color: #6c757d;
  margin-bottom: 1.5rem;
}

.modal-quick-info {
  display: flex;
  flex-direction: column;
  gap: 0.8rem;
  padding: 1.5rem;
  background: linear-gradient(135deg, rgba(76, 175, 80, 0.1) 0%, rgba(139, 195, 74, 0.05) 100%);
  border-radius: 12px;
  margin-bottom: 2rem;
  border-left: 4px solid #4CAF50;
}

.modal-info-item {
  display: flex;
  align-items: center;
  gap: 0.8rem;
}

.info-label {
  font-weight: 700;
  color: #2c5530;
  min-width: 80px;
}

.info-value {
  color: #495057;
  font-weight: 500;
}

.modal-section {
  margin-bottom: 2rem;
}

.modal-section h3 {
  font-size: 1.4rem;
  font-weight: 700;
  color: #2c5530;
  margin-bottom: 1rem;
  padding-bottom: 0.5rem;
  border-bottom: 2px solid rgba(76, 175, 80, 0.2);
}

.modal-section p {
  font-size: 1.05rem;
  line-height: 1.7;
  color: #495057;
}

.benefits-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.benefits-list li {
  padding: 0.8rem 1rem;
  margin-bottom: 0.5rem;
  background: linear-gradient(135deg, rgba(76, 175, 80, 0.1) 0%, rgba(139, 195, 74, 0.05) 100%);
  border-radius: 8px;
  position: relative;
  padding-left: 2.5rem;
  font-weight: 500;
  color: #2c5530;
}

.benefits-list li::before {
  content: '✓';
  position: absolute;
  left: 1rem;
  color: #4CAF50;
  font-weight: bold;
  font-size: 1.2rem;
}

.modal-features {
  display: flex;
  flex-wrap: wrap;
  gap: 0.8rem;
}

.feature-tag {
  padding: 0.6rem 1.2rem;
  background: #4CAF50;
  color: white;
  border-radius: 50px;
  font-size: 0.95rem;
  font-weight: 600;
  box-shadow: 0 4px 12px rgba(76, 175, 80, 0.2);
}

/* Responsive Modal */
@media (max-width: 768px) {
  .modal-overlay {
    padding: 1rem;
  }
  
  .modal-body {
    grid-template-columns: 1fr;
  }
  
  .modal-image {
    height: 250px;
    border-radius: 20px 20px 0 0;
  }
  
  .modal-text {
    padding: 2rem 1.5rem;
  }
  
  .modal-title {
    font-size: 1.6rem;
  }
  
  .modal-close {
    width: 2.5rem;
    height: 2.5rem;
    font-size: 1.5rem;
    top: 1rem;
    right: 1rem;
  }
}
</style>