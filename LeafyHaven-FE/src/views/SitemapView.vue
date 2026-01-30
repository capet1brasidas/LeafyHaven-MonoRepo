<template>
  <div class="sitemap">
    <!-- Hero Section -->
    <section class="hero">
      <div class="hero-background">
        <div class="hero-pattern"></div>
        <div class="hero-overlay"></div>
      </div>
      
      <div class="hero-content">
        <h1 class="hero-title">
          LeafyHaven <span class="highlight">Site Map</span>
        </h1>
        <p class="hero-description">
          Navigate through our comprehensive green building solutions and discover all available tools and resources
        </p>
      </div>
    </section>

    <!-- Sitemap Content -->
    <section class="sitemap-content">
      <div class="sitemap-container">
        <!-- Home Page Node -->
        <div class="home-page-node">
          <div class="node-box home-node">
            <h1>
              <RouterLink to="/" class="home-link">🏠 HOME PAGE</RouterLink>
            </h1>
          </div>
        </div>

        <!-- Main Categories -->
        <div class="main-categories">
          <!-- Explore Map -->
          <div class="category-section">
            <div class="main-category-node">
              <div class="node-box main-category-box explore-category">
                <img src="/images/111.png" alt="Explore Map" class="category-image" />
                <h2>EXPLORE MAP</h2>
                <p>Interactive mapping tools</p>
              </div>
            </div>
            
            <div class="subcategories">
              <div class="subcategory-item">
                <div 
                  class="node-box subcategory-box"
                >
                  <div class="bullet"></div>
                  <span>Green Rooftop Suitability MAP</span>
                </div>
              </div>
              <div class="sub-subcategories">
                <div class="sub-subcategory-item">
                  <div 
                    class="node-box sub-subcategory-box"
                  >
                    <div class="bullet"></div>
                    <span>Intensive Green rooftop</span>
                  </div>
                </div>
                <div class="sub-subcategory-item">
                  <div 
                    class="node-box sub-subcategory-box"
                  >
                    <div class="bullet"></div>
                    <span>Extensive Green rooftop</span>
                  </div>
                </div>
              </div>
              <div class="subcategory-item">
                <div 
                  class="node-box subcategory-box"
                >
                  <div class="bullet"></div>
                  <span>Heat Island Map</span>
                </div>
              </div>
              <div class="sub-subcategories">
                <div class="sub-subcategory-item">
                  <div 
                    class="node-box sub-subcategory-box"
                  >
                    <div class="bullet"></div>
                    <span>Heat Map</span>
                  </div>
                </div>
                <div class="sub-subcategory-item">
                  <div 
                    class="node-box sub-subcategory-box"
                  >
                    <div class="bullet"></div>
                    <span>Greenery Overlay Map</span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- Greening Awareness -->
          <div class="category-section">
            <div class="main-category-node">
              <div 
                class="node-box main-category-box awareness-category"
              >
                <img src="/images/222.png" alt="Greening Awareness" class="category-image" />
                <h2>GREENING AWARENESS</h2>
                <p>Educational content</p>
              </div>
            </div>
            
            <div class="subcategories">
              <div class="subcategory-item">
                <div 
                  class="node-box subcategory-box"
                >
                  <div class="bullet"></div>
                  <span>Myth&Facts</span>
                </div>
              </div>
              <div class="subcategory-item">
                <div 
                  class="node-box subcategory-box"
                >
                  <div class="bullet"></div>
                  <span>Type of Greening</span>
                </div>
              </div>
              <div class="subcategory-item">
                <div 
                  class="node-box subcategory-box"
                >
                  <div class="bullet"></div>
                  <span>Global Inspiration</span>
                </div>
              </div>
              <div class="subcategory-item">
                <div 
                  class="node-box subcategory-box"
                >
                  <div class="bullet"></div>
                  <span>Games</span>
                </div>
              </div>
            </div>
          </div>

          <!-- Green Simulator -->
          <div class="category-section">
            <div class="main-category-node">
              <div 
                class="node-box main-category-box simulator-category"
              >
                <img src="/images/333.png" alt="Green Simulator" class="category-image" />
                <h2>GREEN SIMULATOR</h2>
                <p>Interactive tools</p>
              </div>
            </div>
            
            <div class="subcategories">
              <div class="subcategory-item">
                <div 
                  class="node-box subcategory-box"
                >
                  <div class="bullet"></div>
                  <span>Static Solution</span>
                </div>
              </div>
              <div class="subcategory-item">
                <div 
                  class="node-box subcategory-box"
                >
                  <div class="bullet"></div>
                  <span>Customizable Solution</span>
                </div>
              </div>
            </div>
          </div>

          <!-- Encyclopedia -->
          <div class="category-section">
            <div class="main-category-node">
              <div 
                class="node-box main-category-box encyclopedia-category"
              >
                <img src="/images/444.png" alt="Encyclopedia" class="category-image" />
                <h2>ENCYCLOPEDIA</h2>
                <p>Knowledge base</p>
              </div>
            </div>
            
            <div class="subcategories">
              <div class="subcategory-item">
                <div 
                  class="node-box subcategory-box"
                >
                  <div class="bullet"></div>
                  <span>Plant Encyclopedia</span>
                </div>
              </div>
            </div>
          </div>
        </div>

      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
// 思维导图页面
</script>

<style scoped>
.sitemap {
  min-height: 100vh;
  background: white;
  color: #2c3e50;
}

/* Hero Section */
.hero {
  position: relative;
  height: 30vh;
  min-height: 300px;
  display: flex;
  align-items: flex-end;
  justify-content: center;
  overflow: hidden;
  padding-bottom: 2rem;
}

.hero-background {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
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
  max-width: 800px;
  padding: 0 2rem;
}

.hero-title {
  font-size: 3.5rem;
  font-weight: 800;
  color: white;
  margin-bottom: 1rem;
  line-height: 1.1;
  text-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
}

.highlight {
  background: linear-gradient(45deg, #4ECDC4, #44A08D);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.hero-description {
  font-size: 1.2rem;
  color: rgba(255, 255, 255, 0.95);
  line-height: 1.6;
  max-width: 600px;
  margin: 0 auto;
}

/* Sitemap Content */
.sitemap-content {
  padding: 4rem 2rem;
  background: white;
}

.sitemap-container {
  max-width: 1400px;
  margin: 0 auto;
}

/* Home Page Node */
.home-page-node {
  text-align: center;
  margin-bottom: 4rem;
  position: relative;
}


.home-node {
  background: linear-gradient(135deg, #4CAF50 0%, #8BC34A 100%);
  color: white;
  padding: 2rem;
  border-radius: 20px;
  box-shadow: 0 10px 40px rgba(76, 175, 80, 0.3);
  max-width: 300px;
  margin: 0 auto;
  cursor: pointer;
  transition: all 0.3s ease;
  border: 3px solid transparent;
}

.home-node:hover {
  transform: scale(1.05);
  box-shadow: 0 15px 50px rgba(76, 175, 80, 0.4);
}


.home-node h1 {
  font-size: 1.8rem;
  font-weight: 800;
  margin: 0;
  letter-spacing: 2px;
  text-shadow: 1px 1px 2px rgba(0, 0, 0, 0.2);
}

/* Main Categories */
.main-categories {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 3rem;
  margin-bottom: 4rem;
}

.category-section {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.main-category-node {
  margin-bottom: 2rem;
  position: relative;
}


.main-category-box {
  background: white;
  color: #2c3e50;
  padding: 1.5rem;
  border-radius: 16px;
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.1);
  text-align: center;
  min-width: 200px;
  transition: all 0.3s ease;
  overflow: hidden;
  position: relative;
  cursor: pointer;
  border: 3px solid transparent;
}

.main-category-box:hover {
  background: linear-gradient(135deg, #4CAF50 0%, #8BC34A 100%);
  color: white;
  border-color: #4CAF50;
  transform: translateY(-8px);
  box-shadow: 0 15px 50px rgba(76, 175, 80, 0.3);
}

.category-image {
  width: 100%;
  height: 80px;
  object-fit: contain;
  border-radius: 12px;
  margin-bottom: 1rem;
}

.main-category-box h2 {
  font-size: 1.2rem;
  font-weight: 700;
  margin-bottom: 0.5rem;
  color: #2c3e50;
  text-shadow: 1px 1px 2px rgba(0, 0, 0, 0.1);
  letter-spacing: 0.5px;
}

.main-category-box p {
  font-size: 0.9rem;
  color: #6c757d;
  margin: 0;
  font-weight: 500;
  letter-spacing: 0.3px;
}


/* Subcategories */
.subcategories {
  width: 100%;
  max-width: 250px;
}

/* Category-specific colors based on images */
.explore-category .subcategory-box {
  background: rgba(76, 175, 80, 0.1);
  border-color: rgba(76, 175, 80, 0.2);
}

.explore-category .subcategory-box:hover {
  background: rgba(76, 175, 80, 0.15);
}

.explore-category .sub-subcategory-box {
  background: rgba(76, 175, 80, 0.05);
  border-color: rgba(76, 175, 80, 0.1);
}

.explore-category .sub-subcategory-box:hover {
  background: rgba(76, 175, 80, 0.08);
}

.awareness-category .subcategory-box {
  background: rgba(33, 150, 243, 0.1);
  border-color: rgba(33, 150, 243, 0.2);
}

.awareness-category .subcategory-box:hover {
  background: rgba(33, 150, 243, 0.15);
}

.awareness-category .sub-subcategory-box {
  background: rgba(33, 150, 243, 0.05);
  border-color: rgba(33, 150, 243, 0.1);
}

.awareness-category .sub-subcategory-box:hover {
  background: rgba(33, 150, 243, 0.08);
}

.simulator-category .subcategory-box {
  background: rgba(255, 152, 0, 0.1);
  border-color: rgba(255, 152, 0, 0.2);
}

.simulator-category .subcategory-box:hover {
  background: rgba(255, 152, 0, 0.15);
}

.simulator-category .sub-subcategory-box {
  background: rgba(255, 152, 0, 0.05);
  border-color: rgba(255, 152, 0, 0.1);
}

.simulator-category .sub-subcategory-box:hover {
  background: rgba(255, 152, 0, 0.08);
}

.encyclopedia-category .subcategory-box {
  background: rgba(156, 39, 176, 0.1);
  border-color: rgba(156, 39, 176, 0.2);
}

.encyclopedia-category .subcategory-box:hover {
  background: rgba(156, 39, 176, 0.15);
}

.encyclopedia-category .sub-subcategory-box {
  background: rgba(156, 39, 176, 0.05);
  border-color: rgba(156, 39, 176, 0.1);
}

.encyclopedia-category .sub-subcategory-box:hover {
  background: rgba(156, 39, 176, 0.08);
}

.subcategory-item {
  margin-bottom: 1rem;
  position: relative;
}

.subcategory-box {
  background: rgba(0, 0, 0, 0.05);
  border: 2px solid rgba(0, 0, 0, 0.1);
  padding: 1rem;
  border-radius: 8px;
  display: flex;
  align-items: center;
  transition: all 0.3s ease;
  cursor: pointer;
}

.subcategory-box:hover {
  background: linear-gradient(135deg, #4CAF50 0%, #8BC34A 100%);
  border-color: #4CAF50;
  color: white;
  transform: translateX(8px);
  box-shadow: 0 4px 15px rgba(76, 175, 80, 0.3);
}

.sub-subcategories {
  margin-left: 1.5rem;
  margin-top: 0.5rem;
}

.sub-subcategory-item {
  margin-bottom: 0.5rem;
}

.sub-subcategory-box {
  background: rgba(0, 0, 0, 0.03);
  border: 2px solid rgba(0, 0, 0, 0.05);
  padding: 0.8rem;
  border-radius: 6px;
  display: flex;
  align-items: center;
  transition: all 0.3s ease;
  cursor: pointer;
}

.sub-subcategory-box:hover {
  background: linear-gradient(135deg, #4CAF50 0%, #8BC34A 100%);
  border-color: #4CAF50;
  color: white;
  transform: translateX(5px);
  box-shadow: 0 3px 10px rgba(76, 175, 80, 0.3);
}

.bullet {
  width: 8px;
  height: 8px;
  background: #4CAF50;
  border-radius: 50%;
  margin-right: 0.5rem;
  display: inline-block;
  flex-shrink: 0;
}

.subcategory-box span,
.sub-subcategory-box span {
  color: #2c3e50;
  font-size: 0.9rem;
  font-weight: 600;
  letter-spacing: 0.3px;
  text-shadow: 0.5px 0.5px 1px rgba(0, 0, 0, 0.1);
}


/* Responsive Design */
@media (max-width: 1200px) {
  .main-categories {
    grid-template-columns: repeat(2, 1fr);
    gap: 2rem;
  }
}

@media (max-width: 768px) {
  .hero {
    height: 25vh;
    min-height: 250px;
  }
  
  .hero-title {
    font-size: 2.5rem;
  }
  
  .hero-description {
    font-size: 1rem;
  }
  
  .main-categories {
    grid-template-columns: 1fr;
    gap: 2rem;
  }
  
  .footer-columns {
    grid-template-columns: repeat(2, 1fr);
    gap: 1.5rem;
  }
  
  .sitemap-content {
    padding: 2rem 1rem;
  }
}

@media (max-width: 480px) {
  .hero {
    height: 50vh;
  }
  
  .hero-title {
    font-size: 2rem;
  }
  
  .main-category-box {
    padding: 1.5rem;
  }
  
  .footer-columns {
    grid-template-columns: 1fr;
  }
}
</style>
