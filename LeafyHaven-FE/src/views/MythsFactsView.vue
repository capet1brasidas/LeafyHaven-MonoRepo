<script setup lang="ts">
import { ref } from 'vue'

// 卡片数据
const cards = ref([
    {
      id: 1,
      myth: '"Green roofs are too expensive to install?"',
      fact: "While initial costs exist, many cities offer rebates and incentives. Over time, energy savings and longer roof lifespan often make them cost-effective.",
      image: "/images/tp1.jpg",
      detailedContent: "Up-front cost is real, but cities and utilities frequently cut it with <strong>grants, tax rebates, development bonuses, or storm-water fee credits</strong>. More importantly, green roofs change the lifecycle math: vegetation and substrate add <strong>insulation and drive evapotranspiration</strong>, reducing summer cooling and winter heating loads; at the same time the green layer shields the waterproofing from UV and extreme temperature swings, so the membrane is cycled less and typically lasts much longer than a bare roof. Many owners also capture operational wins—<strong>lower peak runoff</strong> (and sometimes fee reductions), <strong>better comfort on top floors</strong>, and <strong>improved asset value or leasing appeal</strong>. When you add incentives + energy savings + extended membrane life, the <strong>total cost of ownership</strong> often beats a conventional roof over the service life."
    },
    {
      id: 2,
      myth: '"Green roofs will cause leaks and damage?"',
      fact: "Modern waterproofing and drainage systems are designed to protect buildings. Studies show properly installed green roofs are actually less prone to leaks than conventional ones.",
      image: "/images/tp2.jpg",
      detailedContent: "Today's green roofs are built as <strong>layered systems</strong>: a root-resistant waterproofing or a distinct root barrier; a protection layer; drainage mats and inspection channels; filter fabric; and growing media above. Outlets include <strong>inspection boxes and overflows</strong> to prevent ponding, and many builds use <strong>electronic leak-detection (e.g., EFVM)</strong> so a breach can be pinpointed without ripping up the whole roof. Because the membrane is protected from <strong>puncture, UV, hail, and thermal shock</strong>, properly installed systems reduce failure modes seen on exposed roofs; scheduled inspections focus on keeping outlets clear and checking flashings. As always, <strong>structural loading and detailing</strong> are engineered up front so that the assembly is safe and serviceable throughout its life."
    },
    {
      id: 3,
      myth: '"They\'re high-maintenance and need constant care?"',
      fact: "Not all green roofs are the same. Many use hardy, drought-tolerant plants like sedum mixes that require minimal upkeep — often just seasonal checks.",
      image: "/images/tp3.jpg",
      detailedContent: "\"Green roof\" is a family of systems. <strong>Extensive roofs</strong> use shallow growing media and hardy, <strong>drought-tolerant plants</strong>—often sedum mixes or native groundcovers—chosen to thrive with minimal inputs. After a short establishment period (irrigation and weeding), ongoing care is typically <strong>seasonal</strong>: clear drains, remove volunteers, check edges and wind-uplift zones, spot-water in extreme heat, and apply light nutrients if needed. <strong>Intensive roofs</strong> (deep soil, shrubs/trees, public access) need garden-like care and planned access. Picking the right type for the structure, climate, and access requirements keeps maintenance <strong>predictable and affordable</strong>."
    },
    {
      id: 4,
      myth: '"Renters can\'t do anything about rooftop greening?"',
      fact: "Even renters can advocate for greening through body corporates, owners' corporations, or by supporting community-driven rooftop and facade projects.",
      image: "/images/tp4.jpg",
      detailedContent: "Even without owning the property, tenants can work through the <strong>body corporate/owners' corporation (strata, HOA)</strong> to table a motion, circulate a petition, or request a feasibility study. Strong proposals include: a <strong>small pilot area or façade trellis</strong> with visual mock-ups; basic <strong>cost–benefit (energy, comfort, stormwater)</strong>; safety/maintenance plan; and potential funding (city grants, utility rebates, community or sustainability funds). Renters can also support <strong>community-led actions</strong>—balcony planters, shared roof planters, or vertical greening in common areas—building momentum toward larger upgrades and demonstrating demand to owners."
    },
    {
      id: 5,
      myth: '"Green roofs are only for large or new buildings?"',
      fact: "Greening solutions can be scaled to fit many spaces — from small retrofits on older apartments to large commercial towers. Even balconies and facades can be transformed.",
      image: "/images/tp5.jpg",
      detailedContent: "Solutions are <strong>modular and adaptable</strong>: lightweight \"extensive\" trays suit older buildings with limited capacity; <strong>partial coverage</strong> (e.g., over plant rooms or along parapets) still cools surfaces and manages runoff; <strong>blue-green roofs</strong> add controlled water storage to boost resilience. On towers, <strong>façade greening</strong> ranges from low-maintenance trellises with climbers to irrigated living-wall panels; on small dwellings, <strong>balconies and podiums</strong> can host planters or micro-habitats that connect to street trees below. A <strong>phased roadmap</strong>—pilot → expand → integrate with maintenance cycles—lets owners match budget and structure while still delivering real <strong>heat-, water-, and biodiversity benefits</strong>."
    }
])

// 翻转状态
const flippedCards = ref<Set<number>>(new Set())

// 翻转卡片
const flipCard = (cardId: number) => {
  if (flippedCards.value.has(cardId)) {
    flippedCards.value.delete(cardId)
  } else {
    flippedCards.value.add(cardId)
  }
}

// 模态框状态
const showModal = ref(false)
const selectedCard = ref<any>(null)

// 打开模态框
const openModal = (card: any) => {
  selectedCard.value = card
  showModal.value = true
}

// 关闭模态框
const closeModal = () => {
  showModal.value = false
  selectedCard.value = null
}
</script>

<template>
  <div class="myths-facts">
    <!-- Hero Section -->
    <section class="hero">
      <div class="hero-background">
        <div class="hero-pattern"></div>
        <div class="hero-overlay"></div>
      </div>
      
      <div class="hero-content">
        <h1 class="hero-title">
          Myths & <span class="highlight">Facts</span>
        </h1>
        <h2 class="hero-subtitle">Rooftop Greening</h2>
        <p class="hero-description">
          Hover over each card to reveal the truth<br>
          behind common misconceptions about green building and sustainable development.
        </p>
      </div>
    </section>

    <!-- Flip Cards Section -->
    <section class="cards-section">
      <div class="container">
        <div class="cards-grid">
          <div 
            v-for="card in cards" 
            :key="card.id"
            class="flip-card"
            :class="{ flipped: flippedCards.has(card.id) }"
            @mouseenter="flipCard(card.id)"
            @mouseleave="flipCard(card.id)"
          >
            <!-- Front Side (Myth) -->
            <div class="card-front">
              <div class="card-image">
                <img :src="card.image" :alt="`Myth ${card.id}`">
                <div class="image-overlay">
                  <div class="overlay-content">
                    <h3 class="card-title">Myth {{ card.id }}</h3>
                    <p class="card-text">{{ card.myth }}</p>
                  </div>
                </div>
              </div>
            </div>

            <!-- Back Side (Fact) -->
            <div class="card-back">
              <div class="card-content">
                <div class="fact-icon">✅</div>
                <h3 class="card-title">Fact {{ card.id }}</h3>
                <p class="card-text">{{ card.fact }}</p>
                <div class="read-more" @click.stop="openModal(card)">
                  <span class="read-more-text">Read More</span>
                  <div class="read-more-button">→</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Modal -->
    <div v-if="showModal" class="modal-overlay" @click="closeModal">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h2 class="modal-title">Fact {{ selectedCard?.id }}</h2>
          <button class="modal-close" @click="closeModal">×</button>
        </div>
        <div class="modal-body">
          <p class="modal-text" v-html="selectedCard?.detailedContent"></p>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.myths-facts {
  min-height: 100vh;
}

/* Hero Section */
.hero {
  position: relative;
  height: 60vh;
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
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.hero-pattern {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-image: 
    radial-gradient(circle at 20% 80%, rgba(255, 255, 255, 0.1) 0%, transparent 50%),
    radial-gradient(circle at 80% 20%, rgba(255, 255, 255, 0.1) 0%, transparent 50%);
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
  background: rgba(0, 0, 0, 0.3);
}

.hero-content {
  position: relative;
  z-index: 2;
  text-align: center;
  max-width: 800px;
  padding: 0 2rem;
  margin-top: 80px;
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

.hero-subtitle {
  font-size: 2rem;
  font-weight: 600;
  color: white;
  margin-bottom: 1.5rem;
  text-shadow: 0 2px 10px rgba(0, 0, 0, 0.3);
}

.hero-description {
  font-size: 1.2rem;
  color: rgba(255, 255, 255, 0.95);
  line-height: 1.6;
  max-width: 600px;
  margin: 0 auto;
}

/* Cards Section */
.cards-section {
  padding: 3rem 0;
  background: #f8f9fa;
}

.container {
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 2rem;
}

.cards-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 1.5rem;
  margin-top: 2rem;
}

/* Flip Card Styles */
.flip-card {
  position: relative;
  width: 100%;
  height: 450px;
  perspective: 1000px;
  cursor: pointer;
}

.card-front,
.card-back {
  position: absolute;
  width: 100%;
  height: 100%;
  backface-visibility: hidden;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  transition: transform 0.6s ease;
}

.card-front {
  background: white;
  transform: rotateY(0deg);
}

.card-back {
  background: white;
  transform: rotateY(180deg);
  color: #333;
  border: 1px solid #e5e7eb;
}

.flip-card.flipped .card-front {
  transform: rotateY(180deg);
}

.flip-card.flipped .card-back {
  transform: rotateY(0deg);
}

/* Card Image */
.card-image {
  position: relative;
  width: 100%;
  height: 100%;
  overflow: hidden;
}

.card-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.flip-card:hover .card-image img {
  transform: scale(1.05);
}

.image-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, rgba(0, 0, 0, 0.7) 0%, rgba(0, 0, 0, 0.4) 100%);
  display: flex;
  align-items: flex-end;
  padding: 1.5rem;
}

/* Overlay Content */
.overlay-content {
  width: 100%;
}

.card-title {
  font-size: 1.4rem;
  font-weight: 700;
  margin-bottom: 0.8rem;
  color: white;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.5);
}

.card-text {
  font-size: 1rem;
  line-height: 1.5;
  color: rgba(255, 255, 255, 0.95);
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.5);
}

/* Card Content */
.card-content {
  padding: 2rem;
  height: 100%;
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
  text-align: center;
}

.card-back .card-title {
  color: #2c5530;
  font-size: 1.2rem;
  font-weight: 700;
  margin: 1rem 0;
  text-shadow: none;
}

.card-back .card-text {
  color: #6c757d;
  font-size: 0.9rem;
  line-height: 1.5;
  margin-bottom: 1.5rem;
  flex: 1;
  text-shadow: none;
}

.fact-icon {
  font-size: 2rem;
  color: #4CAF50;
  margin-bottom: 0.5rem;
}

/* Read More */
.read-more {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  margin-top: auto;
}

.read-more-text {
  color: #667eea;
  font-size: 0.9rem;
  font-weight: 500;
}

.read-more-button {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: #667eea;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.8rem;
  font-weight: bold;
}

/* Responsive Design */
@media (max-width: 768px) {
  .hero-title {
    font-size: 2.5rem;
  }
  
  .hero-subtitle {
    font-size: 1.5rem;
  }
  
  .hero-description {
    font-size: 1rem;
  }

  .cards-grid {
    grid-template-columns: repeat(2, 1fr);
    gap: 1rem;
  }

  .flip-card {
    height: 400px;
  }

  .card-content {
    padding: 1.5rem;
  }
}

@media (max-width: 480px) {
  .container {
    padding: 0 1rem;
  }

  .cards-grid {
    grid-template-columns: 1fr;
    gap: 1rem;
  }

  .flip-card {
    height: 350px;
  }

  .card-content {
    padding: 1rem;
  }

  .card-title {
    font-size: 1.1rem;
  }

  .card-text {
    font-size: 0.85rem;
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
}

.modal-content {
  background: white;
  border-radius: 12px;
  max-width: 600px;
  width: 100%;
  max-height: 80vh;
  overflow-y: auto;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1.5rem 2rem;
  border-bottom: 1px solid #e5e7eb;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-radius: 12px 12px 0 0;
}

.modal-title {
  font-size: 1.5rem;
  font-weight: 700;
  margin: 0;
}

.modal-close {
  background: none;
  border: none;
  color: white;
  font-size: 2rem;
  cursor: pointer;
  padding: 0;
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  transition: background-color 0.3s;
}

.modal-close:hover {
  background: rgba(255, 255, 255, 0.2);
}

.modal-body {
  padding: 2rem;
}

.modal-text {
  font-size: 1rem;
  line-height: 1.7;
  color: #374151;
  margin: 0;
}

/* 确保关键词样式能够正确应用 */
.modal-text :deep(strong) {
  font-weight: 700 !important;
  color: #2c5530 !important;
  transition: all 0.3s ease !important;
}

.modal-text :deep(strong:hover) {
  color: #1a472a !important;
}

/* Responsive Modal */
@media (max-width: 768px) {
  .modal-overlay {
    padding: 1rem;
  }
  
  .modal-content {
    max-height: 90vh;
  }
  
  .modal-header {
    padding: 1rem 1.5rem;
  }
  
  .modal-title {
    font-size: 1.3rem;
  }
  
  .modal-body {
    padding: 1.5rem;
  }
  
  .modal-text {
    font-size: 0.95rem;
  }
}
</style> 