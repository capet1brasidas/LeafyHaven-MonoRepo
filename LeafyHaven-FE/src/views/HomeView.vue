<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()

// 导航到不同页面的函数
const navigateToPage = (path: string) => {
  router.push(path)
}

// 轮播图相关数据
const currentSlide = ref(0)
const isTransitioning = ref(false)
const autoplayInterval = ref<number | null>(null)
const expandedCard = ref<number | null>(null)
const isAnimating = ref(false)
const animationType = ref<'expand' | 'shrink' | null>(null)

// 轮播图数据 - 对应不同页面
const carouselImages = ref([
  {
    id: 1,
    title: "Types of Greening",
    location: "Green Solutions",
    description: "Explore different types of greening solutions including extensive and intensive green roofs, vertical gardens, and sustainable landscaping options.",
    image: "/images/egg1.jpg",
    thumbnail: "/images/egg1.jpg",
    route: "/types-greening"
  },
  {
    id: 2,
    title: "Green Roof Simulator",
    location: "Interactive Tool",
    description: "Use our advanced simulator to visualize and plan green roof installations on your building with real-time 3D modeling.",
    image: "/images/egg2.jpg",
    thumbnail: "/images/egg2.jpg",
    route: "/green-simulator/static"
  },
  {
    id: 3,
    title: "Heat Island Analysis",
    location: "Urban Climate",
    description: "Analyze urban heat island effects and discover how green infrastructure can help reduce temperatures and improve urban climate conditions.",
    image: "/images/egg3.jpg",
    thumbnail: "/images/egg3.jpg",
    route: "/explore/heat-island"
  },
  {
    id: 4,
    title: "Green Rooftop Suitability",
    location: "Building Assessment",
    description: "Evaluate your building's potential for green roof installation with comprehensive suitability analysis and location-based recommendations.",
    image: "/images/egg4.webp",
    thumbnail: "/images/egg4.webp",
    route: "/explore/green-rooftop"
  },
  {
    id: 5,
    title: "Green Building Game",
    location: "Interactive Learning",
    description: "Engage with our interactive quiz to explore the benefits of green infrastructure. Learn why greener cities mean healthier, cooler, and more liveable communities.",
    image: "/images/egg5.jpg",
    thumbnail: "/images/egg5.jpg",
    route: "/games"
  }
])

// 计算属性：重新排序卡片，将展开的卡片放在最后
const sortedCarouselImages = computed(() => {
  if (expandedCard.value === null) {
    return carouselImages.value
  }
  
  const expandedIndex = expandedCard.value
  const sorted = [...carouselImages.value]
  const expandedCardItem = sorted.splice(expandedIndex, 1)[0]
  sorted.push(expandedCardItem)
  
  return sorted
})

// 轮播图控制函数
const goToSlide = (index: number) => {
  if (isTransitioning.value || index === currentSlide.value) return
  
  isTransitioning.value = true
  currentSlide.value = index
  expandedCard.value = null // Reset expanded card on slide change
  
  setTimeout(() => {
    isTransitioning.value = false
  }, 300)
}

const nextSlide = () => {
  const next = (currentSlide.value + 1) % carouselImages.value.length
  goToSlide(next)
}

const prevSlide = () => {
  const prev = currentSlide.value === 0 ? carouselImages.value.length - 1 : currentSlide.value - 1
  goToSlide(prev)
}

// 自动播放功能
const startAutoplay = () => {
  autoplayInterval.value = window.setInterval(() => {
    nextSlide()
  }, 5000) // 5秒自动切换
}

const stopAutoplay = () => {
  if (autoplayInterval.value) {
    clearInterval(autoplayInterval.value)
    autoplayInterval.value = null
  }
}

const toggleAutoplay = () => {
  if (autoplayInterval.value) {
    stopAutoplay()
  } else {
    startAutoplay()
  }
}

// 处理卡片点击
const handleCardClick = (index: number) => {
  if (isAnimating.value) return // 防止动画期间重复点击
  
  // 获取原始数组中的索引
  const originalIndex = carouselImages.value.findIndex(img => img.id === sortedCarouselImages.value[index].id)
  
  // 如果点击的是当前展开的卡片，则收起
  if (expandedCard.value === originalIndex) {
    expandedCard.value = null
  } else {
    // 开始动画
    isAnimating.value = true
    
    // 设置展开状态
    expandedCard.value = originalIndex
    
    // 立即切换大图
    goToSlide(originalIndex)
    
    // 动画完成后重置状态
    setTimeout(() => {
      isAnimating.value = false
    }, 400)
  }
}

// 图片错误处理
const handleImageError = (event: Event) => {
  const img = event.target as HTMLImageElement
  img.src = '/images/banner1.jpg' // 使用默认图片
}

const handleThumbnailError = (event: Event) => {
  const img = event.target as HTMLImageElement
  img.src = '/images/banner1.jpg' // 使用默认图片
}

// 组件挂载和卸载
onMounted(() => {
  startAutoplay()
})

onUnmounted(() => {
  stopAutoplay()
})
</script>

<template>
  <div class="home">
    <!-- Hero Section -->
    <section class="hero">
      <div class="hero-background">
        <video class="hero-video" autoplay muted loop playsinline>
          <source src="/images/banner.mp4" type="video/mp4">
          <!-- 如果视频无法播放，显示默认背景 -->
          <div class="hero-fallback-bg"></div>
        </video>
        <div class="hero-pattern"></div>
        <div class="hero-overlay"></div>
      </div>
      
      <div class="hero-content">
        <div class="hero-text">
                <h1 class="hero-title">
                  Discover Melbourne CBD
                  <span class="highlight">Green Potential</span>
                </h1>
          <p class="hero-description">
            Use real data to evaluate roof and facade greenability, simulate solutions and obtain implementable upgrade suggestions.
          </p>
          <div class="hero-buttons">
            <router-link to="/explore/green-rooftop" class="btn-primary">
              <span class="btn-icon">🏠</span>
              Explore Site
            </router-link>
            <button class="btn-secondary" @click="navigateToPage('/green-simulator/static')">
              <span class="btn-icon">🔍</span>
              Green Simulator
            </button>
          </div>
        </div>
      </div>
      
      <!-- 滚动指示器 -->
      <div class="scroll-indicator">
        <div class="scroll-dot"></div>
        <span class="scroll-text">Scroll to explore</span>
      </div>
    </section>

    <!-- Carousel Section -->
    <section class="carousel-section">
      <div class="container">
          <div class="section-header">
          <h2 class="section-title">Explore Green Building Solutions</h2>
          <p class="section-subtitle">Discover innovative sustainable building technologies and solutions</p>
          </div>
          
        <!-- Immersive Carousel -->
        <div class="immersive-carousel">
        <!-- Main Background Image -->
        <div class="main-background">
          <div class="background-slide" :class="{ 
            'transitioning': isTransitioning
          }">
            <img
              :src="carouselImages[currentSlide].image"
              :alt="carouselImages[currentSlide].title"
              @error="handleImageError"
            />
            <div class="background-overlay"></div>
          </div>
            
            <!-- Content Overlay -->
            <div class="content-overlay">
              <div class="destination-info">
                <div class="location-tag">{{ carouselImages[currentSlide].location }}</div>
                <h1 class="destination-title">{{ carouselImages[currentSlide].title.toUpperCase() }}</h1>
                <p class="destination-description">{{ carouselImages[currentSlide].description }}</p>
                <button class="discover-btn" @click="navigateToPage(carouselImages[currentSlide].route)">
                  <span class="btn-icon">🌱</span>
                  EXPLORE NOW
                </button>
              </div>
          </div>
        </div>

          <!-- Preview Cards Carousel -->
          <div class="preview-carousel">
            <div class="carousel-track">
              <div 
                v-for="(image, index) in sortedCarouselImages" 
                :key="image.id"
                class="preview-card"
                :class="{ 
                  'active': index === currentSlide,
                  'expanded': expandedCard === carouselImages.findIndex((img: any) => img.id === image.id),
                  'animating': isAnimating
                }"
                @click="handleCardClick(index)"
                @mouseenter="stopAutoplay" 
                @mouseleave="startAutoplay"
              >
            <div class="card-image">
                  <img 
                    :src="image.thumbnail" 
                    :alt="image.title"
                    @error="handleThumbnailError"
                  />
                  <div class="card-overlay"></div>
            </div>
              </div>
            </div>
          </div>

          <!-- Navigation Controls -->
          <div class="carousel-navigation">
            <button class="nav-btn prev-btn" @click="prevSlide" @mouseenter="stopAutoplay" @mouseleave="startAutoplay">
              <span class="nav-icon">‹</span>
            </button>
            <button class="nav-btn next-btn" @click="nextSlide" @mouseenter="stopAutoplay" @mouseleave="startAutoplay">
              <span class="nav-icon">›</span>
            </button>
            <div class="page-indicator">{{ String(currentSlide + 1).padStart(2, '0') }}</div>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.home {
  min-height: 100vh;
}

/* Hero Section */
.hero {
  position: relative;
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

.hero-background {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, #1e3c72 0%, #2a5298 50%, #667eea 100%);
}

.hero-video {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  z-index: 0;
}

.hero-fallback-bg {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-image: url('/images/banner1.jpg');
  background-size: cover;
  background-position: center;
  background-repeat: no-repeat;
}

.hero-pattern {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-image: 
    radial-gradient(circle at 20% 80%, rgba(120, 119, 198, 0.3) 0%, transparent 50%),
    radial-gradient(circle at 80% 20%, rgba(255, 119, 198, 0.3) 0%, transparent 50%),
    radial-gradient(circle at 40% 40%, rgba(120, 219, 255, 0.2) 0%, transparent 50%);
  animation: float 20s ease-in-out infinite;
}



@keyframes float {
  0%, 100% { transform: translateY(0px) rotate(0deg); }
  50% { transform: translateY(-20px) rotate(1deg); }
}

.hero-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.4);
}

.hero-content {
  position: relative;
  z-index: 2;
  text-align: center;
  max-width: 900px;
  padding: 0 2rem;
  margin-top: 80px;
}

.hero-title {
  font-size: 4rem;
  font-weight: 800;
  color: white;
  margin-bottom: 1.5rem;
  line-height: 1.1;
  text-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
  animation: fadeInUp 1s ease-out;
}

.highlight {
  background: linear-gradient(45deg, #4CAF50, #8BC34A);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  position: relative;
}

.highlight::after {
  content: '';
  position: absolute;
  bottom: -5px;
  left: 0;
  right: 0;
  height: 3px;
  background: linear-gradient(45deg, #4CAF50, #8BC34A);
  border-radius: 2px;
}

.hero-description {
  font-size: 1.4rem;
  color: rgba(255, 255, 255, 0.95);
  margin-bottom: 3rem;
  line-height: 1.6;
  max-width: 700px;
  margin-left: auto;
  margin-right: auto;
  animation: fadeInUp 1s ease-out 0.2s both;
}

.hero-buttons {
  display: flex;
  gap: 1.5rem;
  justify-content: center;
  flex-wrap: wrap;
  animation: fadeInUp 1s ease-out 0.4s both;
}

.btn-primary, .btn-secondary {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 1.2rem 2.5rem;
  font-size: 1.1rem;
  font-weight: 600;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  border: none;
  text-decoration: none;
  position: relative;
  overflow: hidden;
}

.btn-primary {
  background: linear-gradient(45deg, #4CAF50, #8BC34A);
  color: white;
  box-shadow: 0 8px 30px rgba(76, 175, 80, 0.3);
}

.btn-primary:hover {
  transform: translateY(-3px);
  box-shadow: 0 12px 40px rgba(76, 175, 80, 0.4);
}

.btn-secondary {
  background: rgba(255, 255, 255, 0.1);
  color: white;
  border: 2px solid rgba(255, 255, 255, 0.3);
  backdrop-filter: blur(10px);
}

.btn-secondary:hover {
  background: rgba(255, 255, 255, 0.2);
  border-color: rgba(255, 255, 255, 0.5);
  transform: translateY(-3px);
}

.btn-icon {
  font-size: 1.2rem;
}

/* 滚动指示器 */
.scroll-indicator {
  position: absolute;
  bottom: 2rem;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.5rem;
  color: rgba(255, 255, 255, 0.8);
  animation: fadeInUp 1s ease-out 0.6s both;
}

.scroll-dot {
  width: 8px;
  height: 8px;
  background: rgba(255, 255, 255, 0.6);
  border-radius: 50%;
  animation: bounce 2s infinite;
}

.scroll-text {
  font-size: 0.9rem;
  font-weight: 500;
}

@keyframes bounce {
  0%, 20%, 50%, 80%, 100% { transform: translateY(0); }
  40% { transform: translateY(-10px); }
  60% { transform: translateY(-5px); }
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* Carousel Section */
.carousel-section {
  padding: 6rem 0;
  background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
  position: relative;
}

.carousel-section::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 100px;
  background: linear-gradient(to bottom, transparent, rgba(248, 249, 250, 0.8));
}

.container {
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 2rem;
}

/* Immersive Carousel Styles */
.immersive-carousel {
  margin-top: 0;
  position: relative;
  height: 100vh;
  width: 100vw;
  margin-left: calc(-50vw + 50%);
  margin-right: calc(-50vw + 50%);
  overflow: hidden;
}

/* Main Background */
.main-background {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 1;
}

.background-slide {
  position: relative;
  width: 100%;
  height: 100%;
  transition: all 0.3s ease;
}

.background-slide.transitioning {
  opacity: 0.9;
}


.background-slide img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.8s ease;
}

.background-slide:hover img {
  transform: scale(1.05);
}

.background-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, rgba(0, 0, 0, 0.4) 0%, rgba(0, 0, 0, 0.2) 100%);
}

/* Content Overlay */
.content-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  display: flex;
  align-items: center;
  justify-content: flex-start;
  padding: 4rem;
  z-index: 2;
  transition: all 0.3s ease;
}


.destination-info {
  max-width: 600px;
  color: white;
  animation: fadeInUp 1s ease-out;
}

.location-tag {
  font-size: 1rem;
  color: rgba(255, 255, 255, 0.8);
  margin-bottom: 1rem;
  font-weight: 500;
  letter-spacing: 1px;
}

.destination-title {
  font-size: 4rem;
  font-weight: 900;
  margin-bottom: 1.5rem;
  line-height: 1.1;
  text-shadow: 0 4px 20px rgba(0, 0, 0, 0.7);
  letter-spacing: 2px;
}

.destination-description {
  font-size: 1.2rem;
  line-height: 1.6;
  margin-bottom: 2.5rem;
  color: rgba(255, 255, 255, 0.9);
  max-width: 500px;
}

.discover-btn {
  display: inline-flex;
  align-items: center;
  gap: 0.8rem;
  padding: 1.2rem 2.5rem;
  background: rgba(255, 255, 255, 0.1);
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-radius: 50px;
  color: white;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  backdrop-filter: blur(10px);
  letter-spacing: 1px;
}

.discover-btn:hover {
  background: rgba(255, 255, 255, 0.2);
  border-color: rgba(255, 255, 255, 0.5);
  transform: translateY(-2px);
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
}

.btn-icon {
  font-size: 1.2rem;
}

/* Preview Carousel */
.preview-carousel {
  position: absolute;
  bottom: 2rem;
  right: 1rem;
  width: 60%;
  max-width: 800px;
  z-index: 3;
  overflow: visible;
}

.carousel-track {
  display: flex;
  gap: 0.8rem;
  justify-content: flex-end;
  align-items: center;
  padding: 0 1rem;
  transition: all 0.3s ease;
}

.preview-card {
  flex: 1;
  max-width: 120px;
  height: 140px;
  background: white;
  border-radius: 12px;
  overflow: hidden;
  cursor: pointer;
  transition: all 0.5s cubic-bezier(0.4, 0, 0.2, 1);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  opacity: 0.8;
  position: relative;
}

.preview-card:hover {
  transform: translateY(-8px) scale(1.02);
  box-shadow: 0 15px 50px rgba(0, 0, 0, 0.25);
  opacity: 1;
}

.preview-card.active {
  transform: translateY(-12px) scale(1.05);
  box-shadow: 0 20px 60px rgba(76, 175, 80, 0.3);
  opacity: 1;
  border: 3px solid #4CAF50;
}

.preview-card.expanded {
  transform: translateY(-20px) scale(1.1);
  box-shadow: 0 30px 80px rgba(76, 175, 80, 0.4);
  opacity: 1;
  border: 4px solid #4CAF50;
  z-index: 10;
  max-width: 160px;
  height: 180px;
}

/* 简化的动画效果 */
.preview-card.animating {
  transition: all 0.4s ease;
}

.card-image {
  position: relative;
  height: 100%;
  overflow: hidden;
}

.card-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.preview-card:hover .card-image img {
  transform: scale(1.1);
}

.card-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.2);
  transition: background 0.3s ease;
}

.preview-card:hover .card-overlay {
  background: rgba(0, 0, 0, 0.1);
}


/* Navigation Controls */
.carousel-navigation {
  position: absolute;
  bottom: 2rem;
  left: 2rem;
  display: flex;
  align-items: center;
  gap: 1rem;
  z-index: 3;
}

.nav-btn {
  width: 50px;
  height: 50px;
  background: rgba(255, 255, 255, 0.9);
  border: none;
  border-radius: 50%;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
}

.nav-btn:hover {
  background: white;
  transform: scale(1.1);
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.2);
}

.nav-icon {
  font-size: 1.5rem;
  color: #2c3e50;
  font-weight: bold;
  line-height: 1;
}

.page-indicator {
  background: rgba(255, 255, 255, 0.9);
  padding: 0.5rem 1rem;
  border-radius: 20px;
  font-size: 0.9rem;
  font-weight: 600;
  color: #2c3e50;
  backdrop-filter: blur(10px);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
}







.section-header {
  text-align: center;
  margin-bottom: 5rem;
}

.section-title {
  font-size: 3rem;
  font-weight: 800;
  color: #2c3e50;
  margin-bottom: 1.5rem;
  position: relative;
}

.section-title::after {
  content: '';
  position: absolute;
  bottom: -10px;
  left: 50%;
  transform: translateX(-50%);
  width: 80px;
  height: 4px;
  background: linear-gradient(45deg, #4CAF50, #8BC34A);
  border-radius: 2px;
}

.section-subtitle {
  font-size: 1.3rem;
  color: #6c757d;
  max-width: 700px;
  margin: 0 auto;
  line-height: 1.6;
}

/* Responsive Design */
@media (max-width: 1200px) {
  .immersive-carousel {
    height: 100vh;
  }
  
  .destination-title {
    font-size: 3rem;
  }
  
  .preview-carousel {
    width: 85%;
  }
  
  .preview-card {
    max-width: 100px;
    height: 120px;
  }
  
  .preview-card.expanded {
    max-width: 130px;
    height: 160px;
  }
  
  .content-overlay {
    padding: 3rem;
  }
}

@media (max-width: 768px) {
  .hero-title {
    font-size: 2.5rem;
  }
  
  .hero-description {
    font-size: 1.1rem;
  }
  
  .hero-buttons {
    flex-direction: column;
    align-items: center;
  }
  
  .btn-primary,
  .btn-secondary {
    width: 100%;
    max-width: 300px;
  }
  
  .section-title {
    font-size: 2rem;
  }
  
  .immersive-carousel {
    height: 100vh;
  }
  
  .content-overlay {
    padding: 2rem;
  }
  
  .destination-title {
    font-size: 2.5rem;
  }
  
  .destination-description {
    font-size: 1rem;
  }
  
  .preview-carousel {
    width: 90%;
    bottom: 1rem;
    right: 1rem;
  }
  
  .preview-card {
    max-width: 80px;
    height: 100px;
  }
  
  .preview-card.expanded {
    max-width: 110px;
    height: 140px;
  }
  
  
  .carousel-navigation {
    bottom: 1rem;
    left: 1rem;
  }
  
  .nav-btn {
    width: 40px;
    height: 40px;
  }
  
  .nav-icon {
    font-size: 1.2rem;
  }
  
  .container {
    padding: 0 1rem;
  }
}

@media (max-width: 480px) {
  .hero-title {
    font-size: 2rem;
  }
  
  .hero-content {
    padding: 0 1rem;
  }
  
  .immersive-carousel {
    height: 100vh;
  }
  
  .content-overlay {
    padding: 1.5rem;
  }
  
  .destination-title {
    font-size: 2rem;
  }
  
  .destination-description {
    font-size: 0.9rem;
    margin-bottom: 1.5rem;
  }
  
  .discover-btn {
    padding: 1rem 2rem;
    font-size: 0.9rem;
  }
  
  .preview-carousel {
    width: 95%;
    bottom: 0.8rem;
    right: 0.8rem;
  }
  
  .preview-card {
    max-width: 60px;
    height: 80px;
  }
  
  .preview-card.expanded {
    max-width: 90px;
    height: 120px;
  }
  
  
  
  .carousel-navigation {
    bottom: 0.8rem;
    left: 0.8rem;
    gap: 0.8rem;
  }
  
  .nav-btn {
    width: 35px;
    height: 35px;
  }
  
  .nav-icon {
    font-size: 1rem;
  }
  
  .page-indicator {
    padding: 0.4rem 0.8rem;
    font-size: 0.8rem;
  }
}

/* Animations */
@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes float {
  0%, 100% { transform: translateY(0px) rotate(0deg); }
  50% { transform: translateY(-20px) rotate(1deg); }
}

@keyframes bounce {
  0%, 20%, 50%, 80%, 100% { transform: translateY(0); }
  40% { transform: translateY(-10px); }
  60% { transform: translateY(-5px); }
}


</style>
