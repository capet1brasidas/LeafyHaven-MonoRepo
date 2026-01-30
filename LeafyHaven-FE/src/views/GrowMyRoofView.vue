<script setup lang="ts">
import { ref, computed } from 'vue'
import axios from "axios";

// 后端基础 URL，"可以在 .env 文件里改成实际部署地址
const BASE_URL = "https://2dgreening.toughtomatoproj.org";

export type InferPayload = {
  image_b64: string;
  plant_name: string;
  mask_b64?: string | null;
  scheme?: "extensive" | "intensive";
  return_overlay?: boolean;
};

export type InferResponse = {
  image_b64: string;
  meta: Record<string, any>;
};

// 列出可选植物
async function listPlants(): Promise<{ name: string; in: string[] }[]> {
  const { data } = await axios.get(`${BASE_URL}/plants`, { timeout: 60000 });
  return data;
}

// 🔥 调用你的后端 /infer 接口
 async function inferGreening(payload: InferPayload): Promise<InferResponse> {
  const { data } = await axios.post(`${BASE_URL}/infer`, payload, {
    headers: { "Content-Type": "application/json" },
    timeout: 10 * 60 * 1000, // 超时时间10分钟
  });
  return data;
}



// 响应式数据
const uploadedImage = ref<string | null>(null)
const selectedPlant = ref<string | null>(null)
const generatedImage = ref<string | null>(null)
const showPlantModal = ref(false)
const isGenerating = ref(false)
const errorMsg = ref<string | null>(null)
const selectedScheme = ref<'extensive' | 'intensive'>('intensive')

// Refs for DOM elements
const resultSection = ref<HTMLElement | null>(null)

// 植物选项
const plantOptions = [
  {
    name: 'Kurrajong',
    image: '/images/Creeping Boobialla.jpeg'
  },
  {
    name: 'Silky Oak',
    image: '/images/Climbing Saltbush.jpg'
  },
  {
    name: 'Lilly Pilly',
    image: '/images/Running Postman.jpg'
  },
  {
    name: 'Silver Banksia',
    image: '/images/Coast Sunflower.jpg'
  }
]

// 计算属性
const canGenerate = computed(() => uploadedImage.value && selectedPlant.value)
const canDownload = computed(() => generatedImage.value !== null)

// 文件上传处理
const handleFileUpload = (event: Event) => {
  const target = event.target as HTMLInputElement
  const file = target.files?.[0]
  
  if (file) {
    const reader = new FileReader()
    reader.onload = (e) => {
      uploadedImage.value = e.target?.result as string
    }
    reader.readAsDataURL(file)
  }
}

// 选择植物
const selectPlant = (plant: { name: string; image: string }) => {
  selectedPlant.value = plant.name
  showPlantModal.value = false
}

// 生成绿化效果
const generateGreenRoof = async () => {
  if (!canGenerate.value) return
  isGenerating.value = true
  errorMsg.value = null
  try {
    if (!uploadedImage.value) throw new Error('No image uploaded')
    // Convert to base64 if not already (but our uploader uses DataURL)
    const base64Img = readAsBase64(uploadedImage.value)
    const payload = {
      image_b64: base64Img.replace(/^data:.+;base64,/, ''),
      plant_name: selectedPlant.value || '',
      scheme: selectedScheme.value
    }
    const res = await inferGreening(payload)
    generatedImage.value = `data:image/png;base64,${res.image_b64}`
    // 自动滚动到结果部分
    setTimeout(() => {
      if (resultSection.value) {
        resultSection.value.scrollIntoView({
          behavior: 'smooth',
          block: 'start'
        })
      }
    }, 100)
  } catch (e: any) {
    errorMsg.value = e?.response?.data?.detail || e.message
  } finally {
    isGenerating.value = false
  }
}

function readAsBase64(urlOrDataUrl: string): string {
  if (urlOrDataUrl.startsWith('data:')) return urlOrDataUrl;
  throw new Error('Invalid image data');
}

// 下载生成的图片
const downloadImage = () => {
  if (!generatedImage.value) return
  
  const link = document.createElement('a')
  link.href = generatedImage.value
  link.download = 'green-roof-result.jpg'
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
}
</script>

<template>
  <div class="grow-my-roof">
    <!-- Hero Section -->
    <section class="hero">
      <div class="hero-background">
        <div class="hero-overlay"></div>
      </div>
      <div class="hero-content">
        <h1 class="hero-title">Grow MyRoof</h1>
        <p class="hero-description">
          Transform your roof with AI-powered green roof visualization. Upload your roof photo and see the potential!
        </p>
      </div>
    </section>

    <!-- Main Content -->
    <div class="main-content">
      <div class="container">
        <!-- Steps Indicator -->
        <div class="steps-indicator">
          <div class="step" :class="{ active: uploadedImage, completed: uploadedImage }">
            <div class="step-number">1</div>
            <div class="step-label">Upload Photo</div>
          </div>
          <div class="step-line"></div>
          <div class="step" :class="{ active: selectedPlant, completed: selectedPlant }">
            <div class="step-number">2</div>
            <div class="step-label">Choose Plant</div>
          </div>
          <div class="step-line"></div>
          <div class="step" :class="{ active: canGenerate || generatedImage, completed: generatedImage }">
            <div class="step-number">3</div>
            <div class="step-label">Generate</div>
          </div>
          <div class="step-line"></div>
          <div class="step" :class="{ active: generatedImage, completed: generatedImage }">
            <div class="step-number">4</div>
            <div class="step-label">Download</div>
          </div>
        </div>

        <div class="content-layout">
          <!-- Left Side - Upload Section -->
          <div class="left-panel">
            <div class="upload-section">
              <h3>Upload Your Roof Photo</h3>
              <div class="upload-area" :class="{ 'has-image': uploadedImage }">
                <div v-if="!uploadedImage" class="upload-placeholder">
                  <div class="upload-icon">📸</div>
                  <p>Click to select a 2D photo of your roof</p>
                  <input 
                    type="file" 
                    accept="image/*" 
                    @change="handleFileUpload"
                    class="file-input"
                    id="roof-upload"
                  />
                  <label for="roof-upload" class="upload-button">Choose File</label>
                </div>
                <div v-else class="uploaded-image">
                  <img :src="uploadedImage" alt="Uploaded roof" class="roof-image" />
                  <button @click="uploadedImage = null" class="remove-image">✕</button>
                </div>
              </div>
            </div>
          </div>

          <!-- Right Side - Plant Selection and Generate -->
          <div class="right-panel">
            <!-- Plant Selection Section -->
            <div class="plant-selection-section">
              <h3>Choose Your Plant</h3>
              <div v-if="!selectedPlant" class="plant-placeholder">
                <button @click="showPlantModal = true" class="choose-plant-btn">
                  <span class="btn-icon">🌱</span>
                  Choose a Plant
                </button>
              </div>
              <div v-else class="selected-plant-display">
                <div class="selected-plant-card">
                  <img 
                    :src="plantOptions.find(p => p.name === selectedPlant)?.image" 
                    :alt="selectedPlant"
                    class="plant-preview-image"
                  />
                  <div class="plant-info">
                    <h4>{{ selectedPlant }}</h4>
                    <button @click="showPlantModal = true" class="change-plant-btn">Change Plant</button>
                  </div>
                </div>
              </div>
            </div>

            <!-- Generate Section -->
            <div class="generate-section">
              <div class="scheme-toggle">
                <h4>Greening Scheme</h4>
                <div class="scheme-options">
                  <label class="scheme-option" :class="{ active: selectedScheme === 'extensive' }">
                    <input
                      type="radio"
                      name="scheme"
                      value="extensive"
                      v-model="selectedScheme"
                    />
                    <span class="title">Extensive</span>
                    <span class="desc">Low, lightweight groundcovers</span>
                  </label>
                  <label class="scheme-option" :class="{ active: selectedScheme === 'intensive' }">
                    <input
                      type="radio"
                      name="scheme"
                      value="intensive"
                      v-model="selectedScheme"
                    />
                    <span class="title">Intensive</span>
                    <span class="desc">Dense shrubs &amp; small trees</span>
                  </label>
                </div>
              </div>
              <h3>Generate Your Green Roof</h3>
              <button 
                @click="generateGreenRoof" 
                :disabled="isGenerating || !canGenerate"
                class="generate-btn"
              >
                <span v-if="isGenerating" class="loading-spinner"></span>
                {{ isGenerating ? 'Generating...' : 'Generate Green Roof' }}
              </button>
              <p v-if="errorMsg" class="error">⚠️ {{ errorMsg }}</p>
            </div>
          </div>
        </div>

        <!-- Result Section (Full Width) -->
        <div v-if="generatedImage" class="result-section" ref="resultSection">
          <h3>Your Green Roof Result</h3>
          <div class="result-image-container">
            <img :src="generatedImage" alt="Generated green roof" class="result-image" />
          </div>
          <button @click="downloadImage" class="download-btn">
            <span class="btn-icon">⬇️</span>
            Download
          </button>
        </div>
      </div>
    </div>

    <!-- Plant Selection Modal -->
    <div v-if="showPlantModal" class="modal-overlay" @click="showPlantModal = false">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h2>Choose Your Plant</h2>
          <button @click="showPlantModal = false" class="modal-close">×</button>
        </div>
        <div class="modal-body">
          <div class="plant-grid">
            <div 
              v-for="plant in plantOptions" 
              :key="plant.name"
              class="plant-option"
              @click="selectPlant(plant)"
            >
              <div class="plant-image-container">
                <img :src="plant.image" :alt="plant.name" class="plant-modal-image" />
              </div>
              <h3 class="plant-name">{{ plant.name }}</h3>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.grow-my-roof {
  min-height: 100vh;
  background: linear-gradient(135deg, #f8fffe 0%, #f0f9ff 100%);
}

/* Hero Section */
.hero {
  position: relative;
  height: 30vh;
  min-height: 250px;
  display: flex;
  align-items: flex-end;
  justify-content: center;
  padding-bottom: 0;
  overflow: hidden;
}

.hero-background {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, #4CAF50 0%, #8BC34A 100%);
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
  color: white;
  max-width: 800px;
  padding: 2rem;
}

.hero-title {
  font-size: 3.5rem;
  font-weight: 700;
  margin-bottom: 1rem;
  text-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
}

.hero-description {
  font-size: 1.2rem;
  opacity: 0.95;
  line-height: 1.6;
}

/* Main Content */
.main-content {
  padding: 2rem 2rem 4rem 2rem;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
}

/* Steps Indicator */
.steps-indicator {
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 1rem;
  padding: 2rem;
  background: white;
  border-radius: 20px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
}

.step {
  display: flex;
  flex-direction: column;
  align-items: center;
  position: relative;
}

.step-number {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: #e9ecef;
  color: #6c757d;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  font-size: 1.1rem;
  transition: all 0.3s ease;
  margin-bottom: 0.5rem;
}

.step-label {
  font-size: 0.9rem;
  color: #6c757d;
  font-weight: 500;
  text-align: center;
  transition: all 0.3s ease;
}

.step.active .step-number {
  background: #4CAF50;
  color: white;
  transform: scale(1.1);
}

.step.active .step-label {
  color: #4CAF50;
  font-weight: 600;
}

.step.completed .step-number {
  background: #4CAF50;
  color: white;
}

.step.completed .step-label {
  color: #4CAF50;
  font-weight: 600;
}

.step-line {
  width: 60px;
  height: 2px;
  background: #e9ecef;
  margin: 0 1rem;
  transition: all 0.3s ease;
}

.step.completed + .step-line {
  background: #4CAF50;
}

/* Content Layout */
.content-layout {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 3rem;
  margin-bottom: 3rem;
}

.left-panel,
.right-panel {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

/* Upload Section */
.upload-section {
  background: white;
  border-radius: 20px;
  padding: 2rem;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
}

.upload-section h3 {
  color: #2c3e50;
  margin-bottom: 1.5rem;
  text-align: center;
}

.upload-area {
  border: 2px dashed #e0e0e0;
  border-radius: 12px;
  padding: 2rem;
  transition: all 0.3s ease;
  min-height: 300px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f8fffe;
}

.upload-area.has-image {
  border-style: solid;
  border-color: #4CAF50;
  padding: 1rem;
}

.upload-placeholder {
  text-align: center;
}

.upload-icon {
  font-size: 4rem;
  margin-bottom: 1rem;
}

.upload-placeholder h3 {
  color: #2c3e50;
  margin-bottom: 0.5rem;
}

.upload-placeholder p {
  color: #7f8c8d;
  margin-bottom: 2rem;
}

.file-input {
  display: none;
}

.upload-button {
  display: inline-block;
  padding: 1rem 2rem;
  background: linear-gradient(135deg, #4CAF50 0%, #45a049 100%);
  color: white;
  border-radius: 50px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(76, 175, 80, 0.3);
}

.upload-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(76, 175, 80, 0.4);
}

.uploaded-image {
  position: relative;
  width: 100%;
  max-width: 500px;
}

.roof-image {
  width: 100%;
  height: auto;
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
}

.remove-image {
  position: absolute;
  top: 10px;
  right: 10px;
  background: rgba(255, 255, 255, 0.9);
  border: none;
  border-radius: 50%;
  width: 30px;
  height: 30px;
  cursor: pointer;
  font-size: 1.2rem;
  color: #e74c3c;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.remove-image:hover {
  background: #e74c3c;
  color: white;
}

/* Plant Selection Section */
.plant-selection-section {
  background: white;
  border-radius: 20px;
  padding: 2rem;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
}

.plant-selection-section h3 {
  color: #2c3e50;
  margin-bottom: 1.5rem;
  text-align: center;
}

.plant-placeholder {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 120px;
  border: 2px dashed #cde9ce;
  border-radius: 12px;
  background: #f8fffe;
}

.choose-plant-btn {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 1rem 2rem;
  background: linear-gradient(135deg, #4CAF50 0%, #45a049 100%);
  color: white;
  border: none;
  border-radius: 50px;
  font-size: 1.1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(76, 175, 80, 0.3);
}

.choose-plant-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(76, 175, 80, 0.4);
}

.btn-icon {
  font-size: 1.2rem;
}

.selected-plant-display {
  display: flex;
  justify-content: center;
}

.selected-plant-card {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  background: #f8fffe;
  border: 2px solid #4CAF50;
  border-radius: 12px;
  box-shadow: 0 4px 15px rgba(76, 175, 80, 0.2);
}

.plant-preview-image {
  width: 80px;
  height: 80px;
  object-fit: cover;
  border-radius: 8px;
}

.plant-info h4 {
  margin: 0 0 0.5rem 0;
  color: #2c3e50;
  font-size: 1.1rem;
}

.change-plant-btn {
  padding: 0.5rem 1rem;
  background: transparent;
  color: #4CAF50;
  border: 1px solid #4CAF50;
  border-radius: 6px;
  font-size: 0.9rem;
  cursor: pointer;
  transition: all 0.3s ease;
}

.change-plant-btn:hover {
  background: #4CAF50;
  color: white;
}

/* Generate Section */
.generate-section {
  background: white;
  border-radius: 20px;
  padding: 2rem;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  text-align: center;
}

.generate-section h3 {
  color: #2c3e50;
  margin-bottom: 1.5rem;
}

.generate-btn {
  padding: 1.2rem 3rem;
  background: linear-gradient(135deg, #4CAF50 0%, #45a049 100%);
  color: white;
  border: none;
  border-radius: 50px;
  font-size: 1.2rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 6px 20px rgba(76, 175, 80, 0.3);
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin: 0 auto;
}

.generate-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(76, 175, 80, 0.4);
}

.generate-btn:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.loading-spinner {
  width: 20px;
  height: 20px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top: 2px solid white;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

/* Result Section */
.result-section {
  background: white;
  border-radius: 20px;
  padding: 2rem;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  text-align: center;
}

.result-section h3 {
  color: #2c3e50;
  margin-bottom: 1.5rem;
}

.result-image-container {
  margin-bottom: 2rem;
}

.result-image {
  max-width: 100%;
  height: auto;
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
}

.download-btn {
  padding: 1rem 2rem;
  background: linear-gradient(135deg, #3498db 0%, #2980b9 100%);
  color: white;
  border: none;
  border-radius: 50px;
  font-size: 1.1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(52, 152, 219, 0.3);
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin: 0 auto;
}

.download-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(52, 152, 219, 0.4);
}

/* Modal Styles */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 10000;
  backdrop-filter: blur(4px);
}

.modal-content {
  background: white;
  border-radius: 20px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  max-width: 600px;
  width: 90%;
  max-height: 80vh;
  overflow: hidden;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1.5rem 2rem;
  border-bottom: 1px solid #e5e7eb;
  background: linear-gradient(135deg, #f8fffe 0%, #f0f9ff 100%);
}

.modal-header h2 {
  margin: 0;
  color: #2c3e50;
  font-size: 1.5rem;
}

.modal-close {
  background: none;
  border: none;
  font-size: 2rem;
  color: #6b7280;
  cursor: pointer;
  padding: 0;
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  transition: all 0.3s ease;
}

.modal-close:hover {
  background: #f3f4f6;
  color: #374151;
}

.modal-body {
  padding: 2rem;
}

.plant-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 1.5rem;
}

.plant-option {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 1.5rem;
  border: 2px solid #e5e7eb;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  background: white;
}

.plant-option:hover {
  border-color: #4CAF50;
  transform: translateY(-4px);
  box-shadow: 0 8px 25px rgba(76, 175, 80, 0.2);
}

.plant-image-container {
  width: 120px;
  height: 120px;
  border-radius: 12px;
  overflow: hidden;
  margin-bottom: 1rem;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.plant-modal-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.plant-name {
  margin: 0;
  color: #2c3e50;
  font-size: 1rem;
  font-weight: 600;
  text-align: center;
}

/* Responsive Design */
@media (max-width: 768px) {
  .hero-title {
    font-size: 2.5rem;
  }
  
  .hero-description {
    font-size: 1rem;
  }
  
  .main-content {
    padding: 2rem 1rem;
  }
  
  .content-layout {
    grid-template-columns: 1fr;
    gap: 2rem;
  }
  
  .steps-indicator {
    padding: 1rem;
    margin-bottom: 2rem;
  }
  
  .step-number {
    width: 35px;
    height: 35px;
    font-size: 1rem;
  }
  
  .step-label {
    font-size: 0.8rem;
  }
  
  .step-line {
    width: 40px;
    margin: 0 0.5rem;
  }
  
  .upload-area {
    padding: 2rem;
    min-height: 250px;
  }
  
  .plant-grid {
    grid-template-columns: 1fr;
    gap: 1rem;
  }
  
  .modal-content {
    width: 95%;
    margin: 1rem;
  }
  
  .selected-plant-card {
    flex-direction: column;
    text-align: center;
  }
  
  .plant-preview-image {
    width: 100px;
    height: 100px;
  }
}
.error {
  color: #b00020;
  font-weight: 600;
  margin-top: 8px;
}

.scheme-toggle {
  margin-bottom: 1.25rem;
  text-align: left;
}
.scheme-toggle h4 {
  margin: 0 0 0.75rem 0;
  color: #2c3e50;
  font-size: 1rem;
}
.scheme-options {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.75rem;
}
.scheme-option {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  border: 2px solid #e5e7eb;
  border-radius: 10px;
  padding: 0.75rem 1rem;
  cursor: pointer;
  transition: all 0.2s ease;
  background: #ffffff;
}
.scheme-option input {
  display: none;
}
.scheme-option .title {
  font-weight: 700;
  color: #2c3e50;
}
.scheme-option .desc {
  font-size: 0.85rem;
  color: #6c757d;
}
.scheme-option:hover {
  border-color: #4CAF50;
  box-shadow: 0 6px 16px rgba(76, 175, 80, 0.15);
}
.scheme-option.active {
  border-color: #4CAF50;
  background: #f6fffa;
}
@media (max-width: 768px) {
  .scheme-options {
    grid-template-columns: 1fr;
  }
}
</style>




