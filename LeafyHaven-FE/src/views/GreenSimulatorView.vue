<template>
  <div class="green-simulator">
    <!-- Hero Section -->
    <section class="hero">
      <div class="hero-background">
        <div class="hero-pattern"></div>
        <div class="hero-overlay"></div>
      </div>
      
      <div class="hero-content">
        <h1 class="hero-title">
          Green Roof <span class="highlight">Simulator</span>
        </h1>
        <p class="hero-description">
          Interactive visualization tool to see before and after effects of green roof implementations on your building.
        </p>
      </div>
    </section>

    <!-- Simulator Layout Section -->
    <section class="simulator-layout">
    <div class="canvas-container">
            <!-- View Controls -->
            <div class="controls">
        <h3>View Controls</h3>
        <div class="btn-row">
          <button class="btn" @click="moveCamera(0, 0, 0.5)">◀ Left</button>
          <button class="btn" @click="moveCamera(0, 0, -0.5)">Right ▶</button>
          <button class="btn" @click="moveCamera(0, -0.5, 0)">▲ Up</button>
          <button class="btn" @click="moveCamera(0, 0.5, 0)">Down ▼</button>
          <button class="btn" @click="moveCamera(0.5, 0, 0)">Forward ⊕</button>
          <button class="btn" @click="moveCamera(-0.5, 0, 0)">Back ⊖</button>
        </div>
        <div class="btn-row">
          <button class="btn" @click="zoomCamera(0.2)">Zoom +</button>
          <button class="btn" @click="zoomCamera(-0.2)">Zoom −</button>
          <button class="btn" @click="rotateObjects('y', 10)">Rotate Objects ◮</button>
          <button class="btn" @click="rotateObjects('y', -10)">Rotate Objects ◭</button>
        </div>
      </div>
      <div class="canvas-placeholder">
        <TresCanvas clear-color="#82DBC5">
        <TresPerspectiveCamera ref="cameraRef" :position="[5.2,5.2,-0.3]" :look-at="[0,0,0]" />

        <Suspense>
          <primitive  v-if="buildingScene" :object="buildingScene"/>
        </Suspense>
        

        <Suspense>
          <primitive   v-if="extensiveGroup &&activePanel==='roof' " :object="extensiveGroup" />
        </Suspense>

        <Suspense>
          <primitive v-if="intensiveGroup &&activePanel==='facade' " :object="intensiveGroup" />
        </Suspense>
        
        <TresAmbientLight :intensity="1" />
        <TresHemisphereLight :intensity="0.9" :position="[0, 1, 0]" />
        <OrbitControls />
      </TresCanvas>
      </div>
    </div>

    <div class="options-container">
      <h2>Select Greening Scheme</h2>
      


      <!-- Accordion / Collapsible Panels -->
      <div class="accordion" role="tablist" aria-label="Greening options">
        <!-- Roof Garden -->
        <div class='panel' :class="{ active: activePanel === 'roof' }">
          <button
            class="panel-header"
            :aria-expanded="activePanel === 'roof'"
            aria-controls="panel-roof"
            id="tab-roof"
            @click="togglePanel('roof')"
          >
            <span class="panel-title" >Extensive roof garden</span>
            <span class="panel-icon" aria-hidden="true">{{ activePanel === 'roof' ? '−' : '+' }}</span>
          </button>
          <div
            id="panel-roof"
            class="panel-content"
            role="region"
            :aria-labelledby="'tab-roof'"
            v-show="activePanel === 'roof'"
          >
            <p>
              A low-maintenance, shallow-substrate green roof using grass cover and celandine together with other drought-tolerant species (e.g., sedum and small herbs). Lighter weight and cost-effective, designed primarily for ecological and thermal benefits with limited access and maintenance.
            </p>
          </div>
        </div>

        <!-- Green Facade -->
        <div class='panel' :class="{ active: activePanel === 'facade' }">
          <button
            class="panel-header"
            :aria-expanded="activePanel === 'facade'"
            aria-controls="panel-facade"
            id="tab-facade"
            @click="togglePanel('facade')"
          >
            <span class="panel-title">Intensive roof garden</span>
            <span class="panel-icon" aria-hidden="true">{{ activePanel === 'facade' ? '−' : '+' }}</span>
          </button>
          <div
            id="panel-facade"
            class="panel-content"
            role="region"
            :aria-labelledby="'tab-facade'"
            v-show="activePanel === 'facade'"
          >
            <p>
              A heavier, deeper-substrate green roof planted with grass turf and fir sapling. It supports richer biodiversity and amenity use, improves storm‑water retention and cooling, but requires irrigation and regular maintenance.
            </p>
          </div>
        </div>

      
      </div>
      
      <!-- Tips Section -->
      <div class="tips-section">
        <div class="tips-content">
          <div class="tips-icon">👆</div>
          <div class="tips-text">
            <span class="tips-title">Tip</span>
            <span class="tips-message">Click above to add roof greening solutions</span>
          </div>
        </div>
      </div>
    </div>
  </section>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { TresCanvas } from '@tresjs/core'
import { OrbitControls, useGLTF  } from '@tresjs/cientos'
import * as THREE from 'three'
import { MathUtils } from 'three'

const cameraRef = ref<THREE.PerspectiveCamera | null>(null)

// Move camera in world space
const moveCamera = (dx: number, dy: number, dz: number) => {
  const cam = cameraRef.value
  if (!cam) return
  cam.position.x += dx
  cam.position.y += dy
  cam.position.z += dz
}

// Zoom camera by adjusting PerspectiveCamera.zoom and updating the projection
const zoomCamera = (delta: number) => {
  const cam = cameraRef.value
  if (!cam) return
  cam.zoom = MathUtils.clamp(cam.zoom + delta, 0.5, 3)
  cam.updateProjectionMatrix()
}

// Rotate all primary objects (building + planting groups)
const rotateObjects = (axis: 'x' | 'y' | 'z', degrees: number) => {
  const rad = MathUtils.degToRad(degrees)
  const targets: THREE.Object3D[] = [buildingScene, extensiveGroup,intensiveGroup]
  targets.forEach((obj) => {
    if (axis === 'x') obj.rotateX(rad)
    if (axis === 'y') obj.rotateY(rad)
    if (axis === 'z') obj.rotateZ(rad)
  })
}

type PanelId = 'roof' | 'facade' | 'forest' | null
const activePanel = ref<PanelId>(null)
const togglePanel = (id: Exclude<PanelId, null>) => {
  activePanel.value = activePanel.value === id ? null : id
}
console.log('start loading')

// Keep Three objects in refs so setup is NOT async
const buildingScene = new THREE.Group()
const extensiveGroup = new THREE.Group()
const intensiveGroup = new THREE.Group()

// load apartment
useGLTF('/model/apartament.glb', { draco: true }).then(({ scene }) => {
  scene.position.set(0, 0, 2)
  scene.scale.set(0.2, 0.2, 0.2)
  buildingScene.add(scene)
})

// load grass and add to intensive group
useGLTF('/model/patch_of_grass/scene.gltf', { draco: true }).then(({ scene }) => {
  scene.position.set(-1.4, 1.54, -0.4)
  scene.scale.set(0.015, 0.01, 0.023)
  console.log('[extract] grassScene =', scene)
  extensiveGroup.add(scene.clone(true))
  intensiveGroup.add(scene.clone(true))
})

// load celandine and plant clones after it is ready
useGLTF('/model/celandine/celandine_01_1k.gltf', { draco: true }).then(({ scene }) => {
  scene.position.set(2, 0, 0)
  scene.scale.set(5, 5, 5)

  // —— 提取单个 Mesh：celandine_01_a_LOD0 ——
  let _celandineA: THREE.Mesh | null = scene.getObjectByName('celandine_01_a_LOD0') as THREE.Mesh | null
  if (!_celandineA) {
    scene.traverse((o: any) => {
      if (_celandineA) return
      if (o.isMesh && typeof o.name === 'string' && o.name.toLowerCase() === 'celandine_01_a_lod0') {
        _celandineA = o as THREE.Mesh
      }
    })
  }
  const celandineAMesh: THREE.Mesh | null = _celandineA ? _celandineA.clone(true) : null
  if (celandineAMesh) {
    celandineAMesh.position.set(0, 1.54, 0)
    celandineAMesh.scale.set(2, 2, 2)
    console.log('[extract] celandineAMesh =', celandineAMesh)

    // Plant 100 clones on intensiveGroup
    for (let i = 0; i < 100; i++) {
      const newMesh = celandineAMesh.clone(true)
      const x = MathUtils.randFloat(0, 2.7)
      const z = MathUtils.randFloat(-2.2, 1.5)
      newMesh.position.set(-x, 1.54, z)
      extensiveGroup.add(newMesh)
    }
  }
})


useGLTF('/model/fir_sapling/fir_sapling_1k.gltf', { draco: true }).then(({ scene }) => {
  const saplings=scene.children


    // Plant 100 clones on intensiveGroup
    for (let i = 0; i < 100; i++) {
      const i = MathUtils.randInt(0,2)
      const sapling = saplings[i].clone(true)
      const x = MathUtils.randFloat(0, 2.7)
      const z = MathUtils.randFloat(-2.2, 1.5)
      sapling.position.set(-x, 1.54, z)
      intensiveGroup.add(sapling)
    }
})

</script>

<style scoped>
.green-simulator {
  min-height: 30vh;
}

/* Hero Section */
.hero {
  position: relative;
  height: 30vh;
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
    radial-gradient(circle at 20% 80%, rgba(79, 172, 254, 0.3) 0%, transparent 50%),
    radial-gradient(circle at 80% 20%, rgba(0, 242, 254, 0.3) 0%, transparent 50%);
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

/* Responsive Design */
@media (max-width: 768px) {
  .hero-title {
    font-size: 2.5rem;
  }
  
  .hero-description {
    font-size: 1.1rem;
  }
}
/* Simulator Layout */
.simulator-layout {
  display: flex;
  flex-direction: row;
  justify-content: space-between;
  align-items: stretch;
  padding: 2rem;
  gap: 2rem;
}

.canvas-container {
  /* Fix the canvas size to avoid infinite growth in flex layout */
  flex: 0 0 auto;
  width: 100%;
  max-width: 800px;
  height: 480px;
  background: #f0f0f0;
  position: relative;
}

.canvas-container canvas {
  width: 100% !important;
  height: 100% !important;
  display: block;
}

#three-canvas {
  width: 100%;
  height: 100%;
  display: block;
}

.options-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
  gap: 1.5rem;
}

.options-container h2 {
  color: #2c3e50;
  font-weight: 600;
  margin-bottom: 0.5rem;
  font-size: 1.3rem;
}

.dropdown-group label {
  font-weight: bold;
  display: block;
  margin-bottom: 0.5rem;
}

.dropdown-group select {
  width: 100%;
  padding: 0.5rem;
  border: 1px solid #ccc;
  border-radius: 6px;
}

/* Accordion styles */
.accordion {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}
.panel {
  border: 1px solid #007bff;
  border-radius: 12px;
  background: #007bff;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 123, 255, 0.2);
  transition: all 0.3s ease;
}
.panel.active {
  background: #ffffff;
  border: 1px solid #e9ecef;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}
.panel-header {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: 1.2rem 1.4rem;
  background: #007bff;
  border: 0;
  cursor: pointer;
  font-weight: 700;
  text-align: left;
  color: #ffffff;
  transition: all 0.3s ease;
}
.panel-header:hover {
  background: #0056b3;
}
.panel.active .panel-header {
  background: #ffffff;
  color: #2c3e50;
}
.panel.active .panel-header:hover {
  background: #f8f9fa;
}
.panel-header:focus-visible {
  outline: 3px solid #ffffff;
  outline-offset: 2px;
}
.panel-title {
  font-size: 1rem;
  font-weight: 700;
}
.panel-icon {
  font-size: 1.25rem;
  line-height: 1;
}
.panel-content {
  padding: 1.2rem 1.4rem 1.4rem;
  color: #2c3e50;
  line-height: 1.6;
  background: #ffffff;
  border-top: 1px solid #e9ecef;
}

/* Responsive tweaks so the two columns stack nicely on mobile */
@media (max-width: 1024px) {
  .simulator-layout {
    flex-direction: column;
  }
  .canvas-container { height: 360px; max-width: 100%; }
}

.canvas-placeholder {
  width: 100%;
  height: 100%;
  display: grid;
  place-items: center;
  background: #f3f4f6;
  border: 1px dashed #cbd5e1;
  border-radius: 8px;
}

.controls { 
  border: 1px solid #e9ecef; 
  border-radius: 12px; 
  padding: 1.2rem; 
  background: #ffffff; 
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08); 
}
.controls h3 { 
  margin: 0 0 1rem; 
  font-size: 1.1rem; 
  color: #2c3e50;
  font-weight: 600;
  border-bottom: 2px solid #007bff;
  padding-bottom: 0.5rem;
}
.btn-row { 
  display: flex; 
  flex-wrap: wrap; 
  gap: 0.6rem; 
  margin-bottom: 0.8rem; 
}
.btn { 
  padding: 0.6rem 1rem; 
  border: 1px solid #dee2e6; 
  border-radius: 8px; 
  background: #f8f9fa; 
  color: #495057;
  cursor: pointer; 
  font-size: 0.9rem; 
  font-weight: 500;
  transition: all 0.3s ease;
}
.btn:hover { 
  background: #007bff; 
  color: #ffffff;
  border-color: #007bff;
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0, 123, 255, 0.25);
}

/* Tips Section Styles */
.tips-section {
  margin-top: 1.5rem;
  padding: 1rem;
  background: #f8f9fa;
  border-radius: 8px;
  border-left: 4px solid #007bff;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.tips-content {
  display: flex;
  align-items: center;
  gap: 0.8rem;
}

.tips-icon {
  font-size: 1.5rem;
  flex-shrink: 0;
  filter: drop-shadow(0 1px 2px rgba(0, 0, 0, 0.1));
  animation: bounce 2s ease-in-out infinite;
}

@keyframes bounce {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-8px);
  }
}

.tips-text {
  display: flex;
  flex-direction: column;
  gap: 0.2rem;
}

.tips-title {
  font-size: 0.9rem;
  font-weight: 600;
  color: #1976d2;
  line-height: 1.2;
}

.tips-message {
  font-size: 0.85rem;
  color: #424242;
  line-height: 1.3;
}
</style>