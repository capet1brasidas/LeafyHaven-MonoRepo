<script setup lang="ts">
import { ref } from 'vue'

// 文章数据
const articles = ref([
  {
    id: 1,
    title: "SINGAPORE – Skyrise Greenery Incentive Scheme",
    intro: "Singapore's SGIS offsets part of the cost of rooftop and façade greening, turning hard surfaces into cool, biodiverse spaces across the city.",
    image: "/images/gi1.webp",
    fullContent: `The Skyrise Greenery Incentive Scheme is administered by NParks to accelerate the adoption of green roofs and vertical greenery on both new and existing buildings. The scheme helps owners overcome the biggest barrier—up-front capital—by providing grants against eligible design, installation, and establishment costs. Applicants submit a simple package (site plan, greening concept, maintenance plan), after which projects are assessed for feasibility, structural safety, local microclimate, and long-term upkeep. Typical solutions range from extensive green roofs and planters to green façades and trellises.

Beyond aesthetics, SGIS targets measurable outcomes: lower surface and indoor temperatures through shading and evapotranspiration; stormwater retention that reduces peak runoff; habitat creation for urban biodiversity; and better streetscape quality for residents. Case studies span schools, malls, hospitals, and housing estates—often showing temperature reductions on roof membranes, improved thermal comfort, and increased community use of rooftop spaces. The program links with broader city goals on climate resilience and liveability, and it nudges the market by normalising maintenance practices and supplier capability. In short, SGIS makes skyrise greening a mainstream, financeable part of building design rather than a nice-to-have.`
  },
  {
    id: 2,
    title: "TORONTO – Green Roof Bylaw",
    intro: "Toronto's Green Roof Bylaw requires green roofs on many new developments and sets technical standards that have shaped a citywide green roof market.",
    image: "/images/gi2.jpg",
    fullContent: `Enacted in 2009, Toronto's bylaw is one of the first comprehensive, mandatory green-roof policies in North America. It embeds green roofs into the development approval process: certain new buildings must include vegetated roof areas that meet minimum coverage percentages, while others may follow tailored compliance routes through city review. A companion set of guidelines covers waterproofing, root barriers, drainage, growing media, plant selection, access, safety, and maintenance.

The city's intent is practical and measurable—manage stormwater at source, mitigate urban heat islands, enhance air quality, extend roof lifespan, and add accessible amenity where appropriate. Over time, the policy has built local capacity among architects, contractors, and suppliers, reducing costs and uncertainties. Monitoring and post-occupancy evaluations provide feedback to refine requirements, while exemptions and alternative compliance paths handle special conditions (e.g., heritage, structural limits). The result is a predictable framework that gives developers clarity, protects building performance, and delivers public benefits at scale.`
  },
  {
    id: 3,
    title: "BERLIN — Biotope Area Factor",
    intro: "Berlin's Biotope Area Factor (BAF) sets a required share of 'ecologically effective surface' on plots, ensuring dense districts still make room for nature and water.",
    image: "/images/gi3.jpg",
    fullContent: `BAF is a planning tool that assigns each parcel a target coefficient. To reach the target, designers combine measures—green roofs, rain gardens, permeable paving, planted courtyards, street trees, façade greening, and habitat structures. Each measure carries a weight that reflects ecological effectiveness (e.g., infiltration, shading, habitat value), and projects submit a simple calculation sheet during permitting.

This approach balances flexibility and certainty: it does not prescribe a single solution, but it guarantees outcomes. Developers can tailor mixes to site constraints while the city secures cooler microclimates, reduced runoff, and richer urban biodiversity. Over years of use, BAF has proven compatible with high-density redevelopment and infill, encouraging soil–plant systems that store water, temper heat, and create stepping-stone habitats. Because it is metric-based, BAF translates sustainability goals into a clear number that can be checked, enforced, and improved in future revisions.`
  },
  {
    id: 4,
    title: "COPENHAGEN — Green Roof Policy",
    intro: "Copenhagen mainstreams green roofs within its climate-adaptation agenda, prioritising them on new and major renovations to manage cloudbursts and heat.",
    image: "/images/gi4.jpg",
    fullContent: `Copenhagen's policy frames green roofs as part of a broader blue-green infrastructure: buildings retain and delay rainwater, reduce heat stress, and add accessible terraces that support urban life. The city encourages or requires green roofs where structurally feasible—particularly on low-slope roofs—and provides design guidance on layers, loading, drainage, vegetation, and maintenance responsibilities. Projects are reviewed alongside local plans and stormwater strategies so that rooftop retention complements district-scale pipes, basins, and nature-based solutions.

The policy has multiple co-benefits: longer roof membrane life, improved insulation performance, and new habitats for pollinators. Demonstration projects and public buildings act as reference sites, while monitoring data feeds back into standards on substrate depth, species mixes, and irrigation during establishment periods. Together, these measures help Copenhagen move from pilot projects to a citywide norm—treating roofs as active climate infrastructure rather than leftover space.`
  }
])

// 当前显示的文章详情
const selectedArticle = ref<number | null>(null)

// 显示文章详情
const showArticle = (articleId: number) => {
  selectedArticle.value = articleId
}

// 关闭文章详情
const closeArticle = () => {
  selectedArticle.value = null
}
</script>

<template>
  <div class="global-inspirations">
    <!-- Hero Section -->
    <section class="hero">
      <div class="hero-background">
        <div class="hero-pattern"></div>
        <div class="hero-overlay"></div>
      </div>
      
      <div class="hero-content">
        <h1 class="hero-title">
          Global <span class="highlight">Inspirations</span>
        </h1>
        <p class="hero-description">
          Discover inspiring green building projects and sustainable urban development from around the world.
        </p>
      </div>
    </section>

    <!-- Articles Section -->
    <section class="articles-section">
      <div class="container">
        <div class="articles-grid">
          <div 
            v-for="article in articles" 
            :key="article.id"
            class="article-card"
          >
            <div class="article-image">
              <img :src="article.image" :alt="article.title">
            </div>
            <div class="article-content">
              
              <h3 class="article-title">{{ article.title }}</h3>
              <p class="article-intro">{{ article.intro }}</p>
              <button class="read-more-btn" @click="showArticle(article.id)">
                READ MORE
              </button>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Article Detail Modal -->
    <div v-if="selectedArticle" class="modal-overlay" @click="closeArticle">
      <div class="modal-content" @click.stop>
        <button class="modal-close" @click="closeArticle">×</button>
        <div class="modal-body">
          <div class="modal-image">
            <img :src="articles.find(a => a.id === selectedArticle)?.image" :alt="articles.find(a => a.id === selectedArticle)?.title">
          </div>
          <div class="modal-text">
            <h2 class="modal-title">{{ articles.find(a => a.id === selectedArticle)?.title }}</h2>
            
            <div class="modal-full-content">
              <p v-for="(paragraph, index) in articles.find(a => a.id === selectedArticle)?.fullContent?.split('\n\n')" :key="index">
                {{ paragraph }}
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.global-inspirations {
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
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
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
  background: linear-gradient(45deg, #FF6B6B, #FFE66D);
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

/* Articles Section */
.articles-section {
  padding: 3rem 0;
  background: #f8f9fa;
}

.container {
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 2rem;
}

.articles-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 1.5rem;
  margin-top: 2rem;
}

.article-card {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  cursor: pointer;
  border: 2px solid transparent;
  transition: background-color 0.3s ease, box-shadow 0.3s ease, border-color 0.3s ease;
}

.article-card:hover {
  background: #d4edda;
  box-shadow: 0 10px 35px rgba(44, 85, 48, 0.35);
  border: 2px solid #4CAF50;
}

.article-image {
  width: 100%;
  height: 240px;
  overflow: hidden;
}

.article-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.article-card:hover .article-image img {
  /* 移除图片缩放效果 */
}

.article-content {
  padding: 2rem;
}



.article-title {
  font-size: 1.4rem;
  font-weight: 700;
  color: #2c5530;
  margin-bottom: 1.2rem;
  line-height: 1.3;
}

.article-intro {
  color: #6c757d;
  line-height: 1.6;
  margin-bottom: 1.8rem;
  font-size: 1rem;
}

.read-more-btn {
  background: transparent;
  border: 2px solid #2c5530;
  color: #2c5530;
  padding: 0.9rem 1.8rem;
  border-radius: 6px;
  font-weight: 600;
  font-size: 0.95rem;
  cursor: pointer;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.read-more-btn:hover {
  background: #2c5530;
  color: white;
}

/* Modal Styles */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.8);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 2rem;
}

.modal-content {
  background: white;
  border-radius: 12px;
  max-width: 900px;
  max-height: 90vh;
  overflow-y: auto;
  position: relative;
  width: 100%;
}

.modal-close {
  position: absolute;
  top: 1rem;
  right: 1rem;
  background: rgba(0, 0, 0, 0.5);
  color: white;
  border: none;
  border-radius: 50%;
  width: 40px;
  height: 40px;
  font-size: 1.5rem;
  cursor: pointer;
  z-index: 10;
  transition: background 0.3s ease;
}

.modal-close:hover {
  background: rgba(0, 0, 0, 0.7);
}

.modal-body {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0;
}

.modal-image {
  height: 400px;
  overflow: hidden;
}

.modal-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.modal-text {
  padding: 2rem;
}

.modal-title {
  font-size: 1.8rem;
  font-weight: 700;
  color: #2c5530;
  margin-bottom: 1rem;
  line-height: 1.3;
}





.modal-full-content {
  color: #333;
  line-height: 1.7;
  font-size: 0.95rem;
}

.modal-full-content p {
  margin-bottom: 1rem;
}

/* Responsive Design */
@media (max-width: 768px) {
  .hero-title {
    font-size: 2.5rem;
  }
  
  .hero-description {
    font-size: 1.1rem;
  }

  .articles-grid {
    grid-template-columns: repeat(2, 1fr);
    gap: 1.2rem;
  }

  .modal-body {
    grid-template-columns: 1fr;
  }

  .modal-image {
    height: 250px;
  }

  .modal-text {
    padding: 1.5rem;
  }

  .modal-title {
    font-size: 1.5rem;
  }
}

@media (max-width: 480px) {
  .container {
    padding: 0 1rem;
  }

  .articles-grid {
    grid-template-columns: 1fr;
    gap: 1.5rem;
  }

  .article-content {
    padding: 1rem;
  }

  .modal-content {
    margin: 1rem;
    max-height: 95vh;
  }

  .modal-text {
    padding: 1rem;
  }
}
</style> 