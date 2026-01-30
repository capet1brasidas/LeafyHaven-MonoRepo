<script setup lang="ts">
import { ref } from 'vue'

// 卡片数据
const cards = ref([
  {
    id: 1,
    title: "Extensive Green",
    description: "A thin, lightweight green roof with shallow soil (6–20 cm). Supports hardy plants like sedum and grasses. Low cost and low maintenance, ideal for covering large roof area.",
    beforeImage: "/images/Extensive before.png",
    afterImage: "/images/Extensive after.png",
    detailedContent: "Extensive green roofs are designed to provide maximum environmental benefits with minimal structural impact and maintenance needs. Unlike intensive green roofs, which often resemble elevated parks or gardens, extensive systems are much simpler in design. They typically consist of a shallow growing medium, usually between 6–20 cm, and are planted with hardy, drought-tolerant species such as sedum, mosses, and certain grasses. These plants are well adapted to survive with little irrigation, making the system highly sustainable.\n\nOne of the key advantages of extensive green roofs is their lightweight construction. Because they add relatively little load (about 60–150 kg/m² depending on depth and moisture), they can be installed on a wide range of existing buildings without requiring major structural reinforcement. This makes them a practical and cost-effective option for retrofitting rooftops across urban areas, where space for greenery is limited.\n\nIn addition to being affordable, extensive green roofs deliver significant environmental benefits. They help regulate indoor temperatures by reducing heat gain in summer and retaining warmth in winter, lowering energy bills for residents. They also absorb rainfall, easing pressure on stormwater systems and reducing the risk of urban flooding. Moreover, they play a role in combating the urban heat island effect, cooling cities and improving resilience to climate change.\n\nWhile they are not designed as social or recreational spaces — people generally cannot walk or sit on them — extensive green roofs contribute to urban biodiversity by providing habitats for pollinators and other small wildlife. Their understated presence across many rooftops collectively creates a greener, healthier city.\n\nHowever, the trade-off is that these roofs have limited plant diversity compared to intensive systems, and they do not provide the same opportunities for human interaction or community gathering. Despite this, their low cost, ease of maintenance, and scalability make them one of the most effective strategies for quickly greening large urban areas."
  },
  {
    id: 2,
    title: "Semi Intensive Green",
    description: "A hybrid system combining features of extensive and intensive roofs. Medium soil depth (12–25 cm), supports a wider range of plants while still being lighter and easier to maintain than intensive roofs.",
    beforeImage: "/images/Semi before.png",
    afterImage: "/images/Semi after.png",
    detailedContent: "Semi-intensive green roofs occupy the middle ground between lightweight extensive systems and fully developed intensive green roofs. With substrate depths typically ranging between 12–25 cm, they are able to host a wider variety of plants, including grasses, perennials, and small shrubs, while still being lighter and easier to maintain than intensive roofs.\n\nOne of the defining features of semi-intensive roofs is their flexibility in design. They can be adapted to both aesthetic and ecological goals, allowing buildings to achieve biodiversity improvements, stormwater retention, and urban cooling without the heavy structural requirements of intensive systems. Semi-intensive roofs also enhance visual appeal and can contribute to residents' wellbeing by creating greener views, even if they are not intended for recreational use.\n\nHowever, these systems do require regular maintenance compared to extensive roofs. Irrigation and fertilisation are often necessary to sustain plant diversity, especially during hot and dry summers. Structural considerations are also more demanding, as semi-intensive roofs weigh more when saturated.\n\nSemi-intensive green roofs are best suited for mid-rise apartments or commercial buildings where aesthetics and ecological benefits are priorities, but where the cost and weight of intensive green roofs are not feasible."
  },
  {
    id: 3,
    title: "Intensive Green",
    description: "A deep-soil rooftop garden (25 cm–1 m+). Can support trees, lawns, and recreational spaces, essentially turning rooftops into elevated parks.",
    beforeImage: "/images/Intensive before.png",
    afterImage: "/images/Intesive after.png",
    detailedContent: "Intensive green roofs are the most ambitious form of rooftop greening, often described as \"roof gardens\" or \"elevated parks.\" With substrate depths ranging from 25 cm to over 1 meter, they support a wide range of vegetation including lawns, perennial gardens, shrubs, and even full-sized trees. These roofs are designed to be accessible and are often used as social or recreational spaces, complete with pathways, benches, and sometimes even playgrounds.\n\nThe environmental benefits of intensive roofs are extensive: they significantly reduce building heat loads, manage stormwater effectively, and create urban biodiversity hotspots. They also provide major social value by transforming otherwise unused rooftops into communal spaces that foster wellbeing and social interaction.\n\nHowever, these benefits come with high costs and structural demands. Intensive roofs are very heavy, especially when wet, and require reinforced building structures as well as irrigation and ongoing maintenance. Their installation is typically integrated into new builds rather than retrofits.\n\nIntensive green roofs are particularly suited for large-scale developments, hospitals, universities, and high-rise residential projects where the creation of communal green spaces is a key goal."
  },
  {
    id: 4,
    title: "Solar Garden",
    description: "A dual-use rooftop combining solar panels with vegetation. Plants cool the panels, increasing efficiency, while the panels provide shade for vegetation.",
    beforeImage: "/images/Solar before.png",
    afterImage: "/images/Solar after.png",
    detailedContent: "Solar garden roofs combine photovoltaic (PV) energy systems with green roof technology, creating a synergy between renewable energy generation and ecological benefits. By planting vegetation beneath and around solar panels, these systems provide natural cooling that increases panel efficiency, while the panels themselves offer partial shading that supports plant growth.\n\nThe result is a highly efficient dual-use rooftop: energy output can improve by up to 10–15% compared to panels on bare roofs, while the vegetation contributes to cooling, stormwater management, and biodiversity. These systems also extend the lifespan of roof membranes and PV installations by reducing temperature fluctuations.\n\nSolar garden roofs require thoughtful design and integration. Panel placement must consider plant types, shade tolerance, and maintenance access. Typically, drought-resistant sedum or native groundcovers are chosen for their low water needs and compatibility with PV arrays.\n\nThese roofs are ideal for commercial buildings, schools, and residential complexes that aim to maximize rooftop use by combining sustainability strategies. The upfront investment may be higher, but the dual return in energy savings and ecological services makes them an increasingly popular choice in cities worldwide."
  },
  {
    id: 5,
    title: "Blue Green",
    description: "A system that combines vegetation (green) with water retention (blue), designed to store rainfall and reduce urban flooding.",
    beforeImage: "/images/Blue-green before.png",
    afterImage: "/images/Blue-green after.png",
    detailedContent: "Blue-green roofs merge traditional green roof systems with stormwater management infrastructure. Below the vegetation layer lies a storage system that temporarily retains rainfall, releasing it slowly into drainage systems or reusing it for irrigation. This design addresses one of the most pressing urban challenges: flooding caused by intense rainfall and overwhelmed stormwater networks.\n\nVegetation on blue-green roofs benefits directly from this stored water, ensuring sustained plant growth even during dry spells. At the same time, the water retention system helps mitigate urban flooding, reduce sewer overflow, and improve water quality. Combined with the cooling and biodiversity benefits of green roofs, blue-green systems offer a comprehensive approach to climate adaptation.\n\nThese systems are technically complex and require careful engineering. They involve smart monitoring systems, irrigation pumps, and durable waterproofing to ensure long-term performance. However, their benefits are long-lasting and extend beyond the building itself, contributing to city-wide resilience.\n\nBlue-green roofs are most beneficial in dense urban areas with high flood risk, making them particularly valuable for climate-resilient city planning. They represent the next generation of green infrastructure by integrating water management directly into rooftop ecosystems."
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
  <div class="types-greening">
    <!-- Hero Section -->
    <section class="hero">
      <div class="hero-background">
        <div class="hero-pattern"></div>
        <div class="hero-overlay"></div>
      </div>
      
      <div class="hero-content">
        <h1 class="hero-title">
          Types of <span class="highlight">Greening</span>
        </h1>
        <p class="hero-description">
          Explore different approaches and techniques for greening urban spaces and buildings.<br>
          Click on each card to see the transformation from before to after.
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
            class="card-container"
          >
            <!-- Card Title -->
            <h3 class="card-title">{{ card.title }}</h3>
            
            <!-- Flip Card -->
            <div 
              class="flip-card"
              :class="{ flipped: flippedCards.has(card.id) }"
              @click="flipCard(card.id)"
            >
                          <!-- Front Side (Before) -->
            <div class="card-front">
              <div class="card-image">
                <img :src="card.beforeImage" :alt="`${card.title} Before`">
                <div class="image-label before-label">BEFORE</div>
                <div class="click-hint">
                  <span class="hint-icon">👆</span>
                  <span class="hint-text">Click to see After</span>
                </div>
              </div>
            </div>

            <!-- Back Side (After) -->
            <div class="card-back">
              <div class="card-image">
                <img :src="card.afterImage" :alt="`${card.title} After`">
                <div class="image-label after-label">AFTER</div>
              </div>
            </div>
            </div>
            
            <!-- Card Description -->
            <p class="card-description">{{ card.description }}</p>
            
            <!-- Read More Button -->
            <button class="read-more-btn" @click="openModal(card)">
              Read More
            </button>
          </div>
        </div>
      </div>
    </section>

    <!-- Modal -->
    <div v-if="showModal" class="modal-overlay" @click="closeModal">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h2 class="modal-title">{{ selectedCard?.title }}</h2>
          <button class="modal-close" @click="closeModal">×</button>
        </div>
        <div class="modal-body">
          <div class="modal-text" v-html="selectedCard?.detailedContent?.replace(/\n\n/g, '<br><br>')"></div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.types-greening {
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
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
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
  margin-bottom: 1.5rem;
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
  font-size: 1.3rem;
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

/* Card Container */
.card-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  border: 2px solid #e5e7eb;
  border-radius: 16px;
  padding: 1rem;
  background: white;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  transition: background-color 0.3s ease, box-shadow 0.3s ease, border-color 0.3s ease;
}

.card-container:hover {
  background: #d4edda;
  box-shadow: 0 10px 35px rgba(44, 85, 48, 0.35);
  border-color: #4CAF50;
}

/* Card Title */
.card-title {
  font-size: 1.1rem;
  font-weight: 700;
  color: #2c5530;
  margin-bottom: 1rem;
  line-height: 1.3;
}

/* Flip Card Styles */
.flip-card {
  position: relative;
  width: 100%;
  height: 350px;
  perspective: 1000px;
  cursor: pointer;
  margin-bottom: 1rem;
}

.card-front,
.card-back {
  position: absolute;
  width: 100%;
  height: 100%;
  backface-visibility: hidden;
  border-radius: 8px;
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
}

.flip-card.flipped .card-front {
  transform: rotateY(180deg);
}

.flip-card.flipped .card-back {
  transform: rotateY(0deg);
}

.card-image {
  position: relative;
  width: 100%;
  height: 100%;
}

.card-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

/* Image Labels */
.image-label {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  padding: 0.5rem;
  font-size: 0.8rem;
  font-weight: 600;
  text-align: center;
  color: white;
  text-transform: uppercase;
  letter-spacing: 1px;
}

.before-label {
  background: linear-gradient(to top, rgba(0, 0, 0, 0.8), rgba(0, 0, 0, 0.4));
}

.after-label {
  background: linear-gradient(to top, rgba(0, 0, 0, 0.8), rgba(0, 0, 0, 0.4));
}

/* Click Hint Animation */
.click-hint {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  background: rgba(0, 0, 0, 0.8);
  color: white;
  padding: 0.8rem 1.2rem;
  border-radius: 25px;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.9rem;
  font-weight: 600;
  opacity: 0;
  transition: opacity 0.3s ease;
  pointer-events: none;
  backdrop-filter: blur(4px);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
}

.hint-icon {
  font-size: 1.2rem;
  animation: bounce 2s infinite;
}

.hint-text {
  white-space: nowrap;
}

@keyframes bounce {
  0%, 20%, 50%, 80%, 100% {
    transform: translateY(0);
  }
  40% {
    transform: translateY(-8px);
  }
  60% {
    transform: translateY(-4px);
  }
}

.card-front:hover .click-hint {
  opacity: 1;
}

/* Card Description */
.card-description {
  font-size: 0.9rem;
  line-height: 1.5;
  color: #6c757d;
  margin: 0 0 1rem 0;
  text-align: center;
}

/* Read More Button */
.read-more-btn {
  background: white;
  color: #2c5530;
  border: 2px solid #2c5530;
  padding: 0.6rem 1.2rem;
  border-radius: 8px;
  font-size: 0.85rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.read-more-btn:hover {
  background: #2c5530;
  color: white;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(44, 85, 48, 0.3);
}

.read-more-btn:active {
  transform: translateY(0);
}

/* Responsive Design */
@media (max-width: 1200px) {
  .cards-grid {
    grid-template-columns: repeat(3, 1fr);
    gap: 1.5rem;
  }
}

@media (max-width: 768px) {
  .hero-title {
    font-size: 2.5rem;
  }
  
  .hero-description {
    font-size: 1.1rem;
  }

  .cards-grid {
    grid-template-columns: repeat(2, 1fr);
    gap: 1.5rem;
  }

  .flip-card {
    height: 250px;
  }

  .card-title {
    font-size: 1.2rem;
  }

  .card-description {
    font-size: 0.85rem;
  }
}

@media (max-width: 480px) {
  .container {
    padding: 0 1rem;
  }

  .cards-grid {
    grid-template-columns: 1fr;
    gap: 2rem;
  }

  .flip-card {
    height: 220px;
  }

  .card-title {
    font-size: 1.1rem;
  }

  .card-description {
    font-size: 0.8rem;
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
  max-width: 700px;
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
  background: linear-gradient(135deg, #4CAF50 0%, #45a049 100%);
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