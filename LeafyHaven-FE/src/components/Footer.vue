<script setup lang="ts">
import { RouterLink } from 'vue-router'
</script>

<template>
  <footer class="footer">
    <div class="footer-content">
      <div class="footer-section">
        <div class="brand">
          <div class="brand-logo">
            <img src="/images/logo2.png" alt="LeafyHaven Logo" class="logo-img" />
            <span class="logo-text">LeafyHaven</span>
          </div>
          <p class="brand-description">
            Discover your building's green potential through advanced heat island analysis and vegetation assessment tools.
          </p>
        </div>
      </div>

      <div class="footer-section">
        <h3 class="footer-title">Tools</h3>
        <ul class="footer-links">
          <li><RouterLink to="/explore/green-rooftop" class="footer-link">Green Rooftop Suitability</RouterLink></li>
          <li><RouterLink to="/explore/heat-island" class="footer-link">Heat Insights</RouterLink></li>
          <li><RouterLink to="/green-simulator/static" class="footer-link">Green Simulator</RouterLink></li>
          <li><RouterLink to="/resources" class="footer-link">Encyclopedia</RouterLink></li>
        </ul>
      </div>

      <div class="footer-section">
        <h3 class="footer-title">Support</h3>
        <ul class="footer-links">
          <li><RouterLink to="/sitemap" class="footer-link">Explore Site</RouterLink></li>
          <li><span class="footer-link">Watch Video</span></li>
        </ul>
      </div>
    </div>

    <div class="footer-bottom">
      <div class="footer-divider"></div>
      <p class="copyright">All Rights Reserved: TP37</p>
    </div>
  </footer>
</template>

<style scoped>
.footer {
  background: #f8f9fa;
  padding: 2rem 0 0;
  margin-top: auto;
  position: relative;
  z-index: 1000;
}

.footer-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 2rem;
  display: grid;
  grid-template-columns: 2fr 1fr 1fr;
  gap: 3rem;
  margin-bottom: 1rem;
}

.footer-section {
  display: flex;
  flex-direction: column;
}

.brand-logo {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 1rem;
}

.logo-img {
  height: 32px;
  width: auto;
}

.logo-text {
  font-size: 1.5rem;
  font-weight: bold;
  color: #2c5530;
}

.brand-description {
  color: #6c757d;
  line-height: 1.6;
  margin-bottom: 1.5rem;
  font-size: 0.95rem;
}


.footer-title {
  font-size: 1.1rem;
  font-weight: 700;
  color: #2c3e50;
  margin-bottom: 1rem;
}

.footer-links {
  list-style: none;
  padding: 0;
  margin: 0;
}

.footer-links li {
  margin-bottom: 0.5rem;
}

.footer-link {
  color: #6c757d;
  text-decoration: none;
  font-size: 0.95rem;
  transition: color 0.3s ease;
  display: inline-block;
}

.footer-link:hover {
  color: #4CAF50;
}

.footer-bottom {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 2rem 1rem;
}

.footer-divider {
  height: 1px;
  background: #e9ecef;
  margin-bottom: 1rem;
}

.copyright {
  text-align: center;
  color: #6c757d;
  font-size: 0.9rem;
  margin: 0;
}

/* Responsive Design */
@media (max-width: 768px) {
  .footer-content {
    grid-template-columns: 1fr;
    gap: 2rem;
  }
  
  .footer {
    padding: 1.5rem 0 0;
  }
  
  .footer-content {
    padding: 0 1rem;
  }
  
  .footer-bottom {
    padding: 0 1rem;
  }
}
</style> 