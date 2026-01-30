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
            Interactive visualization tool to see before and after effects of green roof implementations.
          </p>
        </div>
      </section>
      
      <!-- Main Content Section -->
      <section v-if="exRoofId" class="simulator-layout">
    <div class="canvas-container">
            <!-- View Controls -->
            <div class="controls">
        <h3>View Controls</h3>
        <div class="btn-row">
          <button class="btn" @click="moveCamera(-2, 0, 0)">◀ Left</button>
          <button class="btn" @click="moveCamera(2, 0, 0)">Right ▶</button>
          <button class="btn" @click="moveCamera(0, 0, -2)">▲ Up</button>
          <button class="btn" @click="moveCamera(0, 0, 2)">Down ▼</button>
          <button class="btn" @click="moveCamera(0, -2, 0)">Forward ⊕</button>
          <button class="btn" @click="moveCamera(0, 2, 0)">Back ⊖</button>
        </div>
        <div class="btn-row">
          <button class="btn" @click="zoomCamera(0.2)">Zoom +</button>
          <button class="btn" @click="zoomCamera(-0.2)">Zoom −</button>
          <button class="btn" @click="rotateObjects('y', 10)">Rotate Objects ◮</button>
          <button class="btn" @click="rotateObjects('y', -10)">Rotate Objects ◭</button>
        </div>
      </div>
      <div class="canvas-placeholder">
        <TresCanvas clear-color="#82DBC5" shadows>
        <TresPerspectiveCamera
          ref="cameraRef"
          :position="[cameraPos.x, cameraPos.y, cameraPos.z]"
          :look-at="[cameraTarget.x, cameraTarget.y, cameraTarget.z]"
        />
        <Environment
          files="pretoria_gardens_2k.hdr"
          path="/model/"
          :background="true"
        />
        <primitive v-if="roofMesh" :object="roofMesh" />
        <primitive v-if="extensiveRoofGroup &&activePanel==='roof'" :object="extensiveRoofGroup" />
        <primitive v-if="intensiveRoofGroup &&activePanel==='facade'" :object="intensiveRoofGroup" />
        <Html v-if="labelVisible && !showPlantModal" :position="[labelPos.x, labelPos.y, labelPos.z]">
          <div class="roof-label">
            <div><strong>Height:</strong> {{ formatNumber(heightM) }} m</div>
            <div><strong>Rooftop area:</strong> {{ formatNumber(areaM2) }} m²</div>
          </div>
        </Html>
        
        <TresAmbientLight :intensity="0.6" />
        <TresHemisphereLight :intensity="0.8" :position="[0, 1, 0]" />
        <TresDirectionalLight :position="[80, 80, 120]" :intensity="1.35" cast-shadow />
        <TresAxesHelper />
        <OrbitControls :target="[cameraTarget.x, cameraTarget.y, cameraTarget.z]" />
      </TresCanvas>
      </div>
    </div>

    <div class="options-container">
      <h2>Select Greening Scheme</h2>
      


      <!-- Accordion / Collapsible Panels -->
      <div class="accordion" role="tablist" aria-label="Greening options">
        <!-- Roof Garden -->
        <div class="panel" :class="{ active: activePanel === 'roof' }">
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
            <div class="gf-action">
              <div class="plant-selection-area">
                <div v-if="!selectedPlantExt" class="plant-placeholder">
                  <button class="select-plant-btn" @click="showPlantModal = true">
                    <span class="btn-icon">🌱</span>
                    Select Your Plant
                  </button>
                </div>
                <div v-else class="selected-plant-display">
                  <div class="selected-plant-card">
                    <img :src="getPlantImage(selectedPlantExt)" :alt="selectedPlantExt" class="plant-image" />
                    <div class="plant-info">
                      <h3>{{ selectedPlantExt }}</h3>
                      <button class="change-plant-btn" @click="showPlantModal = true">Change Plant</button>
                    </div>
                  </div>
                </div>
              </div>
              <button class="btn-primary" :disabled="!selectedPlantExt" @click="getGreenFactor(selectedPlantExt,'extensive')">Get your Green Factor Score</button>
              <div class="gf-status" v-if="gfLoading">Calculating…</div>
              <div class="gf-status error" v-else-if="gfError">{{ gfError }}</div>
              <div class="gf-result" v-else-if="exGfData">
                <div class="gf-row"><span>Building ID:</span><strong>{{ exGfData.building_id }}</strong></div>
                <div class="gf-row"><span>Scheme:</span><strong>{{ exGfData.scheme_used }}</strong></div>
                <div class="gf-row"><span>Greening area (m²):</span><strong>{{ nf2(exGfData.greening_area_m2) }}</strong></div>
                <div class="gf-row"><span>Green Factor score:</span><strong>{{ nf2(exGfData.green_factor_score) }}</strong></div>
                <div class="gf-row"><span>Meets target (0.55):</span>
                  <strong :class="{ pass: exGfData.meets_target, fail: !exGfData.meets_target }">
                    {{ exGfData.meets_target ? 'Yes' : 'No' }}
                  </strong>
                </div>
                <div class="gf-row"><span>Estimated cost (AUD):</span><strong>{{ nf2(exGfData.estimated_cost_aud) }}</strong></div>
                <div
                  class="gf-steps-collapsible"
                  v-if="Array.isArray(exGfData.next_steps) && exGfData.next_steps.length"
                >
                  <button class="steps-toggle" @click="exStepsOpen = !exStepsOpen" type="button">
                    <span>Next steps</span>
                    <span class="chevron" :class="{ open: exStepsOpen }">▾</span>
                  </button>
                  <transition name="fade">
                    <ul v-show="exStepsOpen" class="steps-list">
                      <li v-for="(s, i) in exGfData.next_steps" :key="i">{{ s }}</li>
                    </ul>
                  </transition>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Green Facade -->
        <div class="panel" :class="{ active: activePanel === 'facade' }">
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
            <div class="gf-action">
              <div class="plant-selection-area">
                <div v-if="!selectedPlantInt" class="plant-placeholder">
                  <button class="select-plant-btn" @click="showPlantModal = true">
                    <span class="btn-icon">🌱</span>
                    Select Your Plant
                  </button>
                </div>
                <div v-else class="selected-plant-display">
                  <div class="selected-plant-card">
                    <img :src="getPlantImage(selectedPlantInt)" :alt="selectedPlantInt" class="plant-image" />
                    <div class="plant-info">
                      <h3>{{ selectedPlantInt }}</h3>
                      <button class="change-plant-btn" @click="showPlantModal = true">Change Plant</button>
                    </div>
                  </div>
                </div>
              </div>
              <button class="btn-primary" @click="getGreenFactor(selectedPlantInt,'intensive')">Get your Green Factor Score</button>
              <div class="gf-status" v-if="gfLoading">Calculating…</div>
              <div class="gf-status error" v-else-if="gfError">{{ gfError }}</div>
              <div class="gf-result" v-else-if="inGfData">
                <div class="gf-row"><span>Building ID:</span><strong>{{ inGfData.building_id }}</strong></div>
                <div class="gf-row"><span>Scheme:</span><strong>{{ inGfData.scheme_used }}</strong></div>
                <div class="gf-row"><span>Greening area (m²):</span><strong>{{ nf2(inGfData.greening_area_m2) }}</strong></div>
                <div class="gf-row"><span>Green Factor score:</span><strong>{{ nf2(inGfData.green_factor_score) }}</strong></div>
                <div class="gf-row"><span>Meets target (0.55):</span>
                  <strong :class="{ pass: inGfData.meets_target, fail: !inGfData.meets_target }">
                    {{ inGfData.meets_target ? 'Yes' : 'No' }}
                  </strong>
                </div>
                <div class="gf-row"><span>Estimated cost (AUD):</span><strong>{{ nf2(inGfData.estimated_cost_aud) }}</strong></div>
                <div
                  class="gf-steps-collapsible"
                  v-if="Array.isArray(inGfData.next_steps) && inGfData.next_steps.length"
                >
                  <button class="steps-toggle" @click="intStepsOpen = !intStepsOpen" type="button">
                    <span>Next steps</span>
                    <span class="chevron" :class="{ open: intStepsOpen }">▾</span>
                  </button>
                  <transition name="fade">
                    <ul v-show="intStepsOpen" class="steps-list">
                      <li v-for="(s, i) in inGfData.next_steps" :key="i">{{ s }}</li>
                    </ul>
                  </transition>
                </div>
              </div>
            </div>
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
      
      <!-- No Building Selected Section -->
      <div v-else class="no-building-selected">
    <div class="no-building-content">
      <div class="content-grid">
        <div class="text-content">
          <h1 class="typewriter-text">Now, explore your building...</h1>
          <p class="description">
            The Green Roof Simulator allows you to visualize how green roof designs can transform urban buildings. 
            Explore before-and-after effects, understand environmental benefits, and customize roof solutions 
            based on different sustainability goals.
          </p>
          <p class="instruction">
            Click on a building in the Green Rooftop Suitability map to view and customize your green roof options.
          </p>
          <button class="btn-primary" @click="navigateToSuitability">
            <span class="btn-icon">🏠</span>
            Explore Your Own Solution
          </button>
        </div>
        <div class="image-content">
          <img src="/images/cbd-3dwebp.webp" alt="3D Building Visualization" class="building-image">
        </div>
      </div>
    </div>
  </div>
    </div>

    <!-- Plant Selection Modal -->
    <div v-if="showPlantModal" class="modal-overlay" @click="showPlantModal = false">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h2>Select Your Plant</h2>
          <button class="modal-close" @click="showPlantModal = false">×</button>
        </div>
        <div class="modal-body">
          <div class="plant-grid">
            <div 
              v-for="plant in plantsForModal" 
              :key="plant.id || plant.commonName || plant.scientificName || JSON.stringify(plant)"
              class="plant-option"
              @click="selectPlant(plant.commonName || plant)"
            >
              <div class="plant-image-container">
                <img :src="getPlantImage(plant)" :alt="plant.commonName || plant" class="plant-modal-image" />
              </div>
              <h3 class="plant-name">{{ plant.commonName || plant }}</h3>
            </div>
          </div>
        </div>
      </div>
    </div>
</template>

<script setup lang="ts">
import { TresCanvas, useRenderLoop } from "@tresjs/core";
import { OrbitControls, Html, useGLTF,Environment } from "@tresjs/cientos";
import { shallowRef, onMounted, ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  Mesh,
  MeshStandardMaterial,
  Shape,
  ExtrudeGeometry,
  Vector2,
  DoubleSide,
  Vector3,
  MathUtils,
  Group,
  TextureLoader,
  RepeatWrapping,
  SRGBColorSpace,
  type Material,
  type Object3DEventMap,
} from 'three'
import * as THREE from 'three'
import { ro } from "element-plus/es/locales.mjs";
import { babelParse } from "vue/compiler-sfc";


const API_BASE = "https://api.toughtomatoproj.org/api"
const SCORE_API = "https://vf83x3kpw8.execute-api.ap-southeast-2.amazonaws.com/greenfactor"

// Plant options (shared by both schemes for now)
const EXT_PLANT_CHOICES = [
  "Coast Fanflower",
  "Running Postman",
  "Creeping Boobialla",
  "Climbing Saltbush",
]

const INT_PLANT_CHOICES = [
  "Coast Fanflower",
  "Lilly Pilly",
  "Burgan",
  "Silky Oak",
]

// Default plant names for each scheme (initial selections)
const DEFAULT_PLANT_EXT = EXT_PLANT_CHOICES[0]
const DEFAULT_PLANT_INT = INT_PLANT_CHOICES[0]

// Per‑panel selected plant - start with no selection to force user choice
const selectedPlantExt = ref<string>("")
const selectedPlantInt = ref<string>("")

// Plant selection modal state
const showPlantModal = ref(false)
const plantsForModal = computed(() =>
  activePanel.value === 'facade' ? intPlants.value : extPlants.value
)

// Plant image mapping
const plantImages = {
  "Coast Fanflower": "/images/Coast Sunflower.jpg",
  "Running Postman": "/images/Running Postman.jpg", 
  "Creeping Boobialla": "/images/Creeping Boobialla.jpeg",
  "Climbing Saltbush": "/images/Climbing Saltbush.jpg"
}

const PLANTS_API = `${API_BASE}/plants`
const extPlants = ref<any[]>([])
const intPlants = ref<any[]>([])
const plantsLoading = ref(false)
const plantsError = ref<string | null>(null)

// display numeric with 2 decimals, no percent
const nf2 = (n: number | string) => {
  const x = Number(n);
  return Number.isFinite(x) ? x.toFixed(2) : String(n);
};

async function apiGet(url: string) {
  const res = await fetch(url)
  if (!res.ok) throw new Error(`HTTP ${res.status}`)
  return res.json()
}

async function loadExtPlants() {
  const data = await apiGet(`${PLANTS_API}/extensive`)
  extPlants.value = Array.isArray(data) ? data : []
}

async function loadIntPlants() {
  const data = await apiGet(`${PLANTS_API}/intensive`)
  intPlants.value = Array.isArray(data) ? data : []
}

// Plant selection methods
const selectPlant = (plantName: string) => {
  if (activePanel.value === 'roof') {
    selectedPlantExt.value = plantName
  } else if (activePanel.value === 'facade') {
     selectedPlantInt.value = plantName
  }
  showPlantModal.value = false
}

function normalizeName(s?: string) {
  return (s || '').trim().toLowerCase();
}

function firstImageFromField(f: unknown): string | null {
  // Accept: string | string[] | {url:string}[] | {src:string}[]
  if (!f) return null;
  if (Array.isArray(f)) {
    if (!f.length) return null;
    const first = f[0] as any;
    if (typeof first === 'string') return first.trim() || null;
    if (first && typeof first === 'object') {
      return (first.url || first.src || '').trim() || null;
    }
    return null;
  }
  if (typeof f === 'string') return f.trim() || null;
  if (typeof f === 'object') {
    const o: any = f;
    const s = (o.url || o.src || '').trim();
    return s || null;
  }
  return null;
}

function findPlantByName(name: string): any | null {
  const key = normalizeName(name);
  // Try exact commonName first
  const inExt = extPlants.value.find(p => normalizeName(p.commonName) === key);
  if (inExt) return inExt;
  const inInt = intPlants.value.find(p => normalizeName(p.commonName) === key);
  if (inInt) return inInt;
  // Try scientificName
  const sExt = extPlants.value.find(p => normalizeName(p.scientificName) === key);
  if (sExt) return sExt;
  const sInt = intPlants.value.find(p => normalizeName(p.scientificName) === key);
  if (sInt) return sInt;
  return null;
}

const getPlantImage = (plant: any) => {
  // 1) If an object was passed (from API list), prefer its image fields
  const tryFromObject = (obj: any): string | null => {
    if (!obj || typeof obj !== 'object') return null;
    const url =
      firstImageFromField(obj.image) ||
      firstImageFromField(obj.images) ||
      firstImageFromField(obj.img) ||
      firstImageFromField(obj.imageUrl) ||
      firstImageFromField(obj.image_url);
    if (url) {
      // Normalize protocol-less urls (e.g. images.ala.org.au/..)
      return /^(https?:)?\/\//i.test(url) ? (url.startsWith('http') ? url : `https:${url}`) : `https://${url}`;
    }
    return null;
  };

  // If we received the full object
  const direct = tryFromObject(plant);
  if (direct) return direct;

  // 2) If we only have the name (string), look it up across BOTH datasets
  const name = typeof plant === 'string' ? plant : (plant?.commonName || plant?.name || '');
  if (name) {
    const found = findPlantByName(name);
    const fromFound = tryFromObject(found);
    if (fromFound) return fromFound;
    // fallback to shipped demo images mapping
    if ((plantImages as any)[name]) return (plantImages as any)[name];
  }

  // 3) Last resort placeholder
  return '/images/default-plant.jpg';
};

const buildingId = ref<number | null>(null)

// State for Green Factor API
const gfLoading = ref(false)
const gfError = ref("")
const exGfData = ref<any | null>(null)
const inGfData = ref<any | null>(null)
const exStepsOpen = ref(false)
const intStepsOpen = ref(false)

async function getGreenFactor(plantName: string, scheme: 'extensive' | 'intensive') {
  console.log('building', buildingId.value);
  if (!buildingId.value) return;
  gfLoading.value = true;
  gfError.value = "";
  exGfData.value = null;
  inGfData.value = null;

  try {
    // 直接按 API Gateway 的 GET 路由拼参数
    const url =
      `${SCORE_API}?building_id=${buildingId.value}` +
      `&plant_name=${encodeURIComponent(plantName)}` +
      `&preferred_scheme=${scheme}`;

    const res = await fetch(url, { method: 'GET' });

    // 非 2xx 直接抛错，便于定位
    if (!res.ok) {
      const text = await res.text().catch(() => '');
      throw new Error(`Request failed ${res.status}: ${text || res.statusText}`);
    }

    // 兼容两种形态：直接 JSON；或 { body: "…" }（Lambda proxy）
    const raw = await res.json();
    const payload = typeof raw?.body === 'string' ? JSON.parse(raw.body) : raw;

    console.log('active scheme', scheme);
    console.log('GF payload', payload);

    if (payload?.status === 'ok') {
      if (scheme === 'extensive') exGfData.value = payload;
      else inGfData.value = payload;
    } else if (payload?.compatible === false) {
      // 你的 Lambda 有时会返回 { compatible:false, message:… }
      gfError.value = payload?.message || 'Not suitable';
    } else if (payload?.error) {
      gfError.value = payload.error;
    } else {
      gfError.value = 'Unexpected response from server';
    }
  } catch (err: any) {
    console.error(err);
    gfError.value = String(err?.message || err || 'Network error');
  } finally {
    gfLoading.value = false;
  }
}

// read query params from router
const route = useRoute()
const router = useRouter()
const exRoofId = ref<number | null>(null)
const isExt = ref(false)

// 导航到Green Rooftop Suitability页面
const navigateToSuitability = () => {
  router.push('/explore/green-rooftop')
}

// 顶面多边形们 & 顶面高度（z）
const footprintShapes = ref<THREE.Shape[]>([])
const roofTopZ = ref(0)
const roofbox = ref<THREE.Box3 | null>(null)

// parse query params once component is mounted
onMounted(() => {
  loadExtPlants()
  loadIntPlants()
  const q = route.query
  // exRoofId comes as string in query, convert safely
  if (typeof q.exRoofId === 'string' && q.exRoofId.trim() !== '') {
    const n = Number(q.exRoofId)
    exRoofId.value = Number.isFinite(n) ? n : null
  }
  // isExt may be 'true'/'false' or '1'/'0'
  const raw = q.isExt
  const rawStr = Array.isArray(raw) ? raw[0] : String(raw ?? '')
  isExt.value = rawStr === 'true' || rawStr === '1'
  console.log("start loading building")
  // auto load once we have a valid id
  if (exRoofId.value != null) {
    loadBuildingDetail()
  }
})


const cameraRef = ref<THREE.PerspectiveCamera | null>(null)
// Reactive camera target & position so the view always frames the building
const cameraTarget = ref(new THREE.Vector3(0, 0, 0))
const cameraPos = ref(new THREE.Vector3(0, 60, 120))

// Correctly type the shallowRef to accept a Mesh or null
const roofMesh = shallowRef<Mesh<ExtrudeGeometry, Material | Material[], Object3DEventMap> | null>(null)
const extensiveRoofGroup = new Group();
const intensiveRoofGroup = new Group();

const labelPos = ref(new Vector3(0, 0, 0))
const heightM = ref<number | null>(null)
const areaM2 = ref<number | null>(null)
const labelVisible = ref(false)

function formatNumber(v?: number | null, unit?: string) {
  if (v == null || Number.isNaN(Number(v))) return "-"
  return new Intl.NumberFormat("en-AU", { maximumFractionDigits: 1 }).format(Number(v))
}

function formatPercent(v?: number | null) {
  if (v == null || Number.isNaN(Number(v))) return "-";
  const num = Number(v);
  return new Intl.NumberFormat("en-AU", { maximumFractionDigits: 0 }).format(num * 100) + "%";
}

// --- texture assets ---
const GRASS_TEX_URL = '/model/patch_of_grass/textures/grass_baseColor.png'
const textureLoader = new TextureLoader()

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

// Added the missing rotateObjects function
const rotateObjects = (axis: string, angle: number) => {
  const rad = (angle * Math.PI) / 180;
  const axisVec =
    axis === 'x' ? new THREE.Vector3(1, 0, 0) :
    axis === 'y' ? new THREE.Vector3(0, 1, 0) :
                   new THREE.Vector3(0, 0, 1);

  // 旋转屋顶几何
  if (roofMesh.value) {
    roofMesh.value.rotateOnAxis(axisVec, rad);
    roofMesh.value.updateMatrixWorld();
  }

  // 旋转两类屋顶绿化组，让它们和屋顶一起转
  [extensiveRoofGroup, intensiveRoofGroup].forEach((g) => {
    g.rotateOnAxis(axisVec, rad);
    g.updateMatrixWorld();
  });

  // 同步旋转标签锚点（避免标签留在原位）
  labelPos.value = labelPos.value.clone().applyAxisAngle(axisVec, rad);
};

type PanelId = 'roof' | 'facade' | 'forest' | null
const activePanel = ref<PanelId>(null)

let capMatGreen: MeshStandardMaterial | null = null;
let capMatBlack: MeshStandardMaterial | null = null;

function updateRoofCapMaterial() {
  if (!roofMesh.value) return;
  // Ensure we are working with an array material [cap, side]
  const mats = Array.isArray(roofMesh.value.material)
    ? (roofMesh.value.material as Material[])
    : [roofMesh.value.material as Material];
  // Choose green when a panel is opened, black when all are collapsed
  const useGreen = activePanel.value !== null;
  const capMat = useGreen ? capMatGreen : capMatBlack;
  if (capMat) {
    mats[0] = capMat;
    // Re-assign to trigger update
    (roofMesh.value as Mesh).material = mats as unknown as Material | Material[];
    // After swapping the cap material, mark materials as needing update
    const arr = Array.isArray(roofMesh.value.material)
      ? (roofMesh.value.material as Material[])
      : [roofMesh.value.material as Material];
    arr.forEach((m) => {
      // Some material unions don't expose needsUpdate in TS, so cast to any
      (m as any).needsUpdate = true;
    });
  }
}

const togglePanel = (id: Exclude<PanelId, null>) => {
  activePanel.value = activePanel.value === id ? null : id;
  updateRoofCapMaterial();
}
console.log('start loading')

async function loadBuildingDetail () {
  if (exRoofId.value == null) {
    console.warn('No exRoofId – skip load')
    return
  }
  try {
    const type = isExt.value ? '' : 'int/'
    console.log('loading building', exRoofId.value, 'type:', type)

    const res = await fetch(`${API_BASE}/rooftop/geom/${type}${exRoofId.value}`)
    const detail = await fetch(`${API_BASE}/rooftop/detail/${type}${exRoofId.value}`)

    const detailJson = await detail.json()
    console.log('Fetched building detail JSON:', detailJson)
    buildingId.value = (Array.isArray(detailJson) ? detailJson[0]?.building_id : detailJson?.building_id) ?? null
    console.log("detailJson",detailJson)
    // Compute targetHeightM prioritizing structure_max_elevation - structure_min_elevation
    const targetHeightM = (() => {
      const smax = detailJson?.[0]?.structure_max_elevation
      const smin = detailJson?.[0]?.structure_min_elevation
      if (Number.isFinite(smax) && Number.isFinite(smin)) {
        return smax - smin
      }
      return detailJson?.roof_height_m ?? detailJson?.building_height_m ?? detailJson?.height_m
    })()

    if (!res.ok) throw new Error(String(res.status))
    const rows = await res.json()
    const row = Array.isArray(rows) ? rows[0] : rows
    const gj = typeof row.geom === 'string' ? JSON.parse(row.geom) : row.geom
    console.log('Fetched building geometry GeoJSON:', gj)

    // --- real-world targets from API (fallbacks included) ---
    const targetAreaM2 = detailJson[0]?.shape_area ?? detailJson?.footprint_area ?? detailJson?.area_m2
    buildRoofFromGeoJSON(gj, { area_m2: targetAreaM2, height_m: targetHeightM })
    heightM.value = targetHeightM ?? null
    areaM2.value = targetAreaM2 ?? null
    console.log("areaM2:", areaM2.value);
    labelVisible.value = true
  } catch (e) {
    console.error('detail fetch error', e)
  }

  roofbox.value = new THREE.Box3().setFromObject(roofMesh.value!)
  console.log('roofbox', roofbox.value.min, roofbox.value.max)

  console.log("footprintShapes", footprintShapes.value)
  // Extract XY footprint from the original Shape, then convert to XZ
  // because the roof was rotated -90° around X (Y-up). Under this rotation:
  // (x, y, z) -> (x, z, -y). The top cap lies on constant Y, so polygon tests
  // should run in XZ. Hence we map (x, y) -> (x, -y) for footprint rings.
  const extracted = footprintShapes.value[0].extractPoints(1);
  const rawOuter = extracted.shape as THREE.Vector2[];
  const rawHoles = (extracted.holes ?? []) as THREE.Vector2[][];
  const outerPts = rawOuter.map(p => new THREE.Vector2(p.x, -p.y));
  const holes = rawHoles.map(ring => ring.map(p => new THREE.Vector2(p.x, -p.y)));
  console.log("outerPts (XZ)", outerPts)
  console.log("holes (XZ)", holes)

  useGLTF('/model/celandine/celandine_01_1k.gltf', { draco: true }).then(({ scene }) => {
    let mesh = scene.getObjectByName('celandine_01_a_LOD0') as THREE.Mesh
    preparePlantZUp(mesh)
    mesh.castShadow = true
    if (mesh) {
      generateGarden(
        mesh,
        areaM2.value ?? 1000,
        roofbox.value,
        roofMesh.value,
        outerPts,
        holes,
        roofTopZ.value,
        extensiveRoofGroup
      )
    }
  })

  useGLTF('/model/fir_sapling/fir_sapling_1k.gltf', { draco: true }).then(({ scene }) => {
    let mesh = scene.children[0] as THREE.Mesh
    preparePlantZUp(mesh)
    mesh.castShadow = true
    const basicScale = 5
    const baseCount = 500
    if (mesh) {
      generateGarden(
        mesh,
        areaM2.value ?? 1000,
        roofbox.value,
        roofMesh.value,
        outerPts,
        holes,
        roofTopZ.value,
        intensiveRoofGroup,
        basicScale,
        baseCount
      )
    }
  })


/**
 * Generate and scatter garden plant meshes on the rooftop.
 * @param mesh The base mesh to clone and scatter.
 * @param area The rooftop area (m^2).
 * @param roofbox The bounding box of the roof.
 * @param roofMesh The roof mesh (for coordinate conversion).
 * @param outerPts The outer polygon points (Vector2[]).
 * @param holes Array of hole polygons (Vector2[][]).
 * @param roofTopZ The Z value of the rooftop plane.
 * @param group The THREE.Group to add the scattered meshes to.
 */
function generateGarden(
  mesh: THREE.Mesh,
  area: number,
  roofbox: THREE.Box3 | null,
  roofMesh: THREE.Mesh | null,
  outerPts: THREE.Vector2[],
  holes: THREE.Vector2[][],
  roofTopZ: number,
  group: THREE.Group,
  basicScale: number = 10,
  baseCount: number = 2000
) {
  const baseScale = basicScale
  const meshScale = baseScale * Math.sqrt(area / 1000)
  const pointsToGenerate = Math.floor(baseCount * (area / 1000))
  console.log("area",area)
  for (let i = 0; i < pointsToGenerate; i++) {
    mesh.scale.set(meshScale, meshScale, meshScale)
    const c1 = mesh.clone()
    c1.castShadow = true
    if (!roofbox) return
    // In Y-up, scatter in XZ plane, Y is height (roofTopZ)
    const x1 = MathUtils.randFloat(roofbox.min.x, roofbox.max.x)
    const z1 = MathUtils.randFloat(roofbox.min.z, roofbox.max.z)
    const testPoint1 = new THREE.Vector2(x1, z1) // use XZ for polygon test in Y-up
    const inShape1 = pointInPolygonWithHoles(outerPts, holes, testPoint1)
    if (inShape1) {
      c1.position.set(testPoint1.x, roofTopZ, testPoint1.y); // (x, Yfixed, z)
      group.add(c1);
    } else {
      // Optionally log: console.log("testPoint1 is outside the roof shape");
    }
  }
}

}



function lngLatToLocal ([lng, lat]: [number, number], origin: { lng: number, lat: number }) {
  // local tangent plane in meters, sufficient for a single building
  const toRad = Math.PI / 180
  const R = 6378137
  const x = (lng - origin.lng) * toRad * R * Math.cos(origin.lat * toRad)
  const y = (lat - origin.lat) * toRad * R
  return new Vector2(x, y)
}

// 射线法：判断二维点是否在单个环（不含洞）
function pointInRing(p: THREE.Vector2, ring: THREE.Vector2[]) {
  let inside = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const xi = ring[i].x, yi = ring[i].y;
    const xj = ring[j].x, yj = ring[j].y;
    const intersect = ((yi > p.y) !== (yj > p.y)) &&
                      (p.x < ((xj - xi) * (p.y - yi)) / (yj - yi + 1e-12) + xi);
    if (intersect) inside = !inside;
  }
  return inside;
}

// 含洞的多边形判断
function pointInPolygonWithHoles(
  outer: THREE.Vector2[],
  holes: THREE.Vector2[][],
  p: THREE.Vector2
) {
  if (!pointInRing(p, outer)) return false;
  for (const h of holes) {
    if (h.length && pointInRing(p, h)) return false; // 落在洞里则排除
  }
  return true;
}

function preparePlantZUp(obj: THREE.Object3D) {
  // 1) 如果模型是 Y 轴最高（Y-up），转到 Z-up
  const size = new THREE.Box3().setFromObject(obj).getSize(new THREE.Vector3())
  // if (size.y > size.z && size.y > size.x) {
    obj.rotation.x = Math.PI / 2   // Y-up -> Z-up
  // }

  // 2) 把“脚底”抬到本地 z = 0（方便贴屋顶）
  const b = new THREE.Box3().setFromObject(obj)
  obj.position.z -= b.min.z
}

/** 把模型放在屋顶的“本地坐标系”里（推荐做法） */
function placePlantAtRoofLocal(obj: THREE.Object3D, x: number, y: number) {
  if (!roofMesh.value) return
  // 作为 roofMesh 的子节点，这样 (x,y,z) 就是屋顶的本地坐标
  roofMesh.value.add(obj)
  obj.position.set(x, y, roofTopZ.value)
}

function buildRoofFromGeoJSON(gj: any, target = { area_m2: undefined, height_m: undefined }) {
  if (!gj || !gj.type) return

  // helper: convert ring to local meters and return both points and planar area (m^2)
  const ringArea = (pts: Vector2[]) => {
    // Shoelace on Vector2[]
    let area = 0
    for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
      area += (pts[j].x + pts[i].x) * (pts[j].y - pts[i].y)
    }
    return Math.abs(area) * 0.5
  }

  const makeShapeFromPoly = (polyCoords: number[][][], origin: { lng: number, lat: number }) => {
    const outer = polyCoords[0].map(pt => lngLatToLocal(pt as [number, number], origin))
    const shape = new Shape().setFromPoints(outer)
    let area = ringArea(outer)
    for (let i = 1; i < polyCoords.length; i++) {
      const hole = polyCoords[i].map(pt => lngLatToLocal(pt as [number, number], origin))
      shape.holes.push(new Shape().setFromPoints(hole))
      area -= ringArea(hole)
    }
    return { shape, area } // area in m^2
  }

  let shapeInfos: any[] = []
  let origin: { lng: number, lat: number } | null = null;
  
  if (gj.type === 'Polygon') {
    const firstPoint = gj.coordinates[0][0];
    origin = { lng: firstPoint[0], lat: firstPoint[1] };
    shapeInfos.push(makeShapeFromPoly(gj.coordinates, origin));
  } else if (gj.type === 'MultiPolygon') {
    const firstPoint = gj.coordinates[0][0][0];
    origin = { lng: firstPoint[0], lat: firstPoint[1] };
    shapeInfos = gj.coordinates.map((poly: any) => makeShapeFromPoly(poly, origin!));
  } else {
    console.warn('Unsupported GeoJSON type:', gj.type);
    return;
  }
  
  const shapes = shapeInfos.map(si => si.shape)
  const planarAreaM2 = shapeInfos.reduce((s, si) => s + (si.area || 0), 0)

  // Build with unit depth first, then scale to real height
  const geom = new ExtrudeGeometry(shapes, { depth: 1, bevelEnabled: false })
  // geom.center()

  // Compute scale factors
  const bbox = new THREE.Box3().setFromObject(new Mesh(geom))
  const currentHeight = bbox.max.z - bbox.min.z || 1
  const scaleXY = (target.area_m2 && planarAreaM2 > 0)
    ? Math.sqrt(target.area_m2 / planarAreaM2)
    : 1
  const scaleZ = (target.height_m && currentHeight > 0)
    ? (target.height_m / currentHeight)
    : 1

  geom.scale(scaleXY, scaleXY, scaleZ)

  {
    const tempMesh = new Mesh(geom)
    const box = new THREE.Box3().setFromObject(tempMesh)
    const minZ = box.min.z || 0
    if (minZ !== 0) {
      geom.translate(0, 0, -minZ)
    }
    // compute a side position for the label (to the +X side, mid-height)
    const b = new THREE.Box3().setFromObject(new Mesh(geom))
    const c = new THREE.Vector3()
    b.getCenter(c)
    labelPos.value.set(b.max.x + 2, c.y, (b.max.z + b.min.z) / 2)
  }

  // --- materials: grass on caps, grey on sides ---
  // Load and configure grass texture
  const grassTex = textureLoader.load(GRASS_TEX_URL)
  grassTex.wrapS = grassTex.wrapT = RepeatWrapping
  grassTex.colorSpace = SRGBColorSpace
  // Scale the UV repeat roughly to building size so the texel density looks reasonable
  const gBox = new THREE.Box3().setFromObject(new Mesh(geom))
  const size = new THREE.Vector3()
  gBox.getSize(size)
  // tweak divisor to control tile size (bigger divisor -> bigger tiles)
  const tileDivisor = 8
  grassTex.repeat.set(Math.max(1, Math.round(size.x / tileDivisor)), Math.max(1, Math.round(size.y / tileDivisor)))
  
  // Cap material (roof top): green texture for "opened panel" state
  capMatGreen = new MeshStandardMaterial({
    map: grassTex,
    color: 0x7bb661,
    roughness: 0.9,
    metalness: 0,
    side: DoubleSide
  });
  // Cap material for "idle" state (collapsed) — dark/neutral
  capMatBlack = new MeshStandardMaterial({
    color: 0x1a1a1a,
    roughness: 1,
    metalness: 0,
    side: DoubleSide
  });
  // Side walls: darken slightly for stronger separation from the cap
  const sideMat = new MeshStandardMaterial({
    color: 0x4a4a4a,
    roughness: 1,
    metalness: 0,
    side: DoubleSide
  });

  // Decide initial state (default collapsed -> black)
  const initialCap = (activePanel.value !== null ? capMatGreen : capMatBlack)!;
  roofMesh.value = new Mesh(geom, [initialCap, sideMat] as Material[]);
  roofMesh.value.receiveShadow = true
  // Align roof to Y-up (match HDRI) by rotating from Z-up
  roofMesh.value.rotation.x = -Math.PI / 2;
  roofMesh.value.updateMatrixWorld();

  // Since labelPos is computed in roof local before rotation,
  // rotate the anchor in world space accordingly (around X axis)
  labelPos.value = labelPos.value.clone().applyAxisAngle(new THREE.Vector3(1, 0, 0), -Math.PI / 2);

  // crisp white outlines
  const edgeGeom = new THREE.EdgesGeometry(geom, 1)
  const edgeMat = new THREE.LineBasicMaterial({ color: 0xffffff, depthTest: false })
  const edgeLines = new THREE.LineSegments(edgeGeom, edgeMat)
  edgeLines.renderOrder = 2
  if (roofMesh.value) {
    roofMesh.value.add(edgeLines)
    console.log('roofmesh ',roofMesh)
  }

  // --- Recenter camera & controls to the building ---
  try {
    const bboxForCam = new THREE.Box3().setFromObject(roofMesh.value!)
    const centerForCam = new THREE.Vector3()
    bboxForCam.getCenter(centerForCam)

    // Update reactive target used by camera and OrbitControls
    cameraTarget.value.copy(centerForCam)

    // Choose a distance based on the model size so framing feels natural
    const sizeForCam = bboxForCam.getSize(new THREE.Vector3())
    const radius = Math.max(sizeForCam.x, sizeForCam.y, sizeForCam.z) || 50

    // Place camera a bit above and away from center
    cameraPos.value.set(
      centerForCam.x,
      centerForCam.y + radius * 0.8,
      centerForCam.z + radius * 1.6
    )

    if (cameraRef.value) {
      cameraRef.value.position.copy(cameraPos.value)
      cameraRef.value.lookAt(cameraTarget.value)
      cameraRef.value.updateProjectionMatrix()
    }
  } catch (e) {
    console.warn('Failed to recenter camera:', e)
  }

  // expose footprint shapes and top Z for use outside
  footprintShapes.value = shapes
  console.log("shapes",shapes)
  const _box = new THREE.Box3().setFromObject(new THREE.Mesh(geom))
  console.log("_box",_box)
  roofTopZ.value = _box.max.z+0.8
  console.log("roofTopZ",roofTopZ.value)

  /** ===========================
   *  Point-in-roof utilities
   *  - Works with the footprint `Shape[]` (in local XY of roofMesh)
   *  - You can use either local coords (x,y,zLocal) or world coords (Vector3)
   * ============================*/
  
  // Small tolerance for Z plane check (meters)
  const ROOF_EPS_Z = 0.05;
  
  /** Ray-casting test if a 2D point is inside a polygon ring (no holes). */
  function pointInRing(p: THREE.Vector2, ring: THREE.Vector2[]): boolean {
    let inside = false;
    for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
      const xi = ring[i].x, yi = ring[i].y;
      const xj = ring[j].x, yj = ring[j].y;
      // Test ray to +X
      const intersect = ((yi > p.y) !== (yj > p.y)) &&
        (p.x < ((xj - xi) * (p.y - yi)) / (yj - yi + 1e-12) + xi);
      if (intersect) inside = !inside;
    }
    return inside;
  }
  
  /** Check if a 2D point is inside a THREE.Shape (respects holes). */
  function shapeContains2D(shape: THREE.Shape, p: THREE.Vector2): boolean {
    // Use extractPoints(1) to get raw polygon vertices (no smoothing)
    const extracted = shape.extractPoints(1);
    const outer = extracted.shape;
    const holes = extracted.holes ?? [];
  
    if (!outer?.length) return false;
    if (!pointInRing(p, outer)) return false;
    // Exclude if in any hole
    for (const h of holes) {
      if (h.length && pointInRing(p, h)) return false;
    }
    return true;
  }
  
  /**
   * Check a local-space point against the roof face.
   * @param x Local X in roofMesh space
   * @param y Local Y in roofMesh space
   * @param zLocal Local Z in roofMesh space
   */
  function isPointInsideRoofLocal(x: number, y: number, zLocal: number, epsZ = ROOF_EPS_Z): boolean {
    // Must lie on the top cap plane
    if (Math.abs(zLocal - roofTopZ.value) > epsZ) return false;
    const p2 = new THREE.Vector2(x, y);
    return footprintShapes.value.some(sh => shapeContains2D(sh, p2));
  }
  
  /**
   * World-space convenience wrapper.
   * @param pWorld world-space position
   */
  function isPointInsideRoofWorld(pWorld: THREE.Vector3, epsZ = ROOF_EPS_Z): boolean {
    if (!roofMesh.value) return false;
    // Convert to roof local space
    const pLocal = roofMesh.value.worldToLocal(pWorld.clone());
    return isPointInsideRoofLocal(pLocal.x, pLocal.y, pLocal.z, epsZ);
  }
}


function startSweep() {
  // Optionally, you could reload the mesh or trigger an animation
  loadBuildingDetail()

}
</script>

<style scoped>
.green-simulator {
  min-height: 100vh;
  padding-bottom: 0;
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
  font-size: 1.1rem;
  color: rgba(255, 255, 255, 0.95);
  line-height: 1.5;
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
  margin-top: 2rem;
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
  font-size: 1rem;
  font-weight: 700;
  color: #2c3e50;
  border-bottom: 2px solid #007bff;
  padding-bottom: 0.5rem;
  margin: 0 0 1rem 0;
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
  
  /* Responsive layout for no-building-selected */
  .content-grid {
    grid-template-columns: 1fr;
    gap: 2rem;
    text-align: center;
  }
  
  .text-content {
    text-align: center;
  }
  
  .text-content h1 {
    font-size: 1.8rem;
  }
  
  .description {
    font-size: 1rem;
  }
  
  .building-image {
    max-width: 100%;
    width: 100%;
  }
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
  border: 1px solid #e3e3e3; 
  border-radius: 10px; 
  padding: 0.75rem; 
  background: #ffffff; 
  box-shadow: 0 2px 6px rgba(0,0,0,0.05); 
}
.controls h3 { 
  margin: 0 0 0.5rem; 
  font-size: 1rem; 
  font-weight: 700;
  color: #2c3e50;
  border-bottom: 2px solid #007bff;
  padding-bottom: 0.5rem;
}
.btn-row { 
  display: flex; 
  flex-wrap: wrap; 
  gap: 0.5rem; 
  margin-bottom: 0.5rem; 
}
.btn { 
  padding: 0.45rem 0.8rem; 
  border: 1px solid #dee2e6; 
  border-radius: 8px; 
  background: #f8f9fa; 
  cursor: pointer; 
  font-size: 0.9rem; 
  color: #495057;
  transition: all 0.3s ease;
}
.btn:hover { 
  background: #007bff; 
  color: #ffffff; 
  border-color: #007bff;
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(0, 123, 255, 0.2);
}

/* No Building Selected Styles */
.no-building-selected {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: calc(70vh - 30vh);
  padding: 2rem 1rem 4rem 1rem;
  margin-top: 3rem;
}

.no-building-content {
  max-width: 1200px;
  width: 100%;
  padding: 1.5rem 1rem;
  background: transparent;
}

/* Content Grid Layout */
.content-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 6rem;
  align-items: center;
}

.text-content {
  text-align: left;
}

.text-content h1 {
  font-size: 2.2rem;
  font-weight: 700;
  color: #2c3e50;
  margin-bottom: 1.5rem;
  line-height: 1.2;
  background: linear-gradient(135deg, #2c3e50, #4a6741);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

/* Typewriter Effect */
.typewriter-text {
  overflow: hidden;
  border-right: 2px solid #4CAF50;
  white-space: nowrap;
  animation: typewriter 3s steps(30, end), blink-caret 0.75s step-end infinite;
  animation-delay: 0.5s;
  animation-fill-mode: both;
}

@keyframes typewriter {
  from {
    width: 0;
  }
  to {
    width: 100%;
  }
}

@keyframes blink-caret {
  from, to {
    border-color: transparent;
  }
  50% {
    border-color: #4CAF50;
  }
}

.description {
  font-size: 1.1rem;
  color: #495057;
  line-height: 1.7;
  margin-bottom: 2rem;
}

.instruction {
  font-size: 0.95rem;
  color: #6c757d;
  line-height: 1.5;
  margin-bottom: 2.5rem;
  font-style: italic;
}

.image-content {
  display: flex;
  justify-content: center;
  align-items: center;
}

.building-image {
  max-width: 120%;
  width: 120%;
  height: auto;
  border-radius: 16px;
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
  transition: transform 0.3s ease;
}

.building-image:hover {
  transform: scale(1.02);
}

.btn-primary {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  padding: 1rem 2rem;
  background: linear-gradient(135deg, #4CAF50 0%, #45a049 100%);
  border: none;
  border-radius: 12px;
  color: white;
  font-size: 1.1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  text-decoration: none;
  box-shadow: 0 4px 15px rgba(76, 175, 80, 0.3);
}

.btn-primary:hover {
  background: linear-gradient(135deg, #45a049 0%, #3d8b40 100%);
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(76, 175, 80, 0.4);
}

.btn-icon {
  font-size: 1rem;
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


.roof-label {
  padding: 8px 10px;
  background: rgba(255, 255, 255, 0.95);
  border: 1px solid #e5e7eb;
  border: 1px solid rgba(0,0,0,0.12);
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.08);
  color: #111827;
  font-size: 12px;
  line-height: 1.3;
  pointer-events: none;
  white-space: nowrap;
}
.gf-action { margin-top: 0.75rem; display: grid; gap: 0.5rem; }
.gf-status { font-size: 0.9rem; color: #555; }
.gf-status.error { color: #c62828; }
.gf-result { display: grid; gap: 0.2rem; padding: 0.75rem; border: 1px solid #e9ecef; border-radius: 8px; background: #fafafa; }

.plant-choices {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.8rem;              /* more space between chips */
  margin: 0.5rem 0 0.9rem;
  padding: 0.75rem 1rem;    /* roomier padding */
  background: #f3faf4;      /* very light green tint */
  border: 1px solid #cde9ce;
  border-radius: 14px;
}

.plant-choices__label {
  font-size: 0.9rem;
  font-weight: 700;
  color: #0f172a;
  margin-right: 0.35rem;
}

/* Pretty segmented chips */
.chip {
  appearance: none;
  padding: 0.6rem 1.1rem;
  border: 1px solid #a5d6a7;    /* soft green border */
  border-radius: 999px;
  background: linear-gradient(180deg, #e8f5e9 0%, #c8e6c9 100%); /* green pastel */
  color: #1b5e20;               /* deep green text */
  font-weight: 700;
  font-size: 0.95rem;
  letter-spacing: .1px;
  cursor: pointer;
  transition: transform .12s ease, box-shadow .12s ease, background .12s ease, border-color .12s ease;
  box-shadow: 0 1px 0 rgba(27, 94, 32, .06);
}

.chip:hover {
  transform: translateY(-1px);
  border-color: #7cc68c;
  box-shadow: 0 6px 14px rgba(16, 185, 129, .18);
}

.chip:focus-visible {
  outline: 3px solid rgba(16, 185, 129, .35); /* emerald focus ring */
  outline-offset: 2px;
}

.chip.active {
  background: linear-gradient(180deg, #34d399 0%, #059669 100%); /* vibrant green */
  color: #fff;
  border-color: #047857;
  box-shadow: 0 8px 18px rgba(5, 150, 105, .35), inset 0 -2px 0 rgba(255,255,255,.15);
}

/* compact on very small screens */
@media (max-width: 420px) {
  .chip { padding: 0.5rem 0.85rem; font-size: .9rem; }
}

/* Plant Selection Styles */
.plant-selection-area {
  margin: 1rem 0;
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

.select-plant-btn {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 1rem 2rem;
  background: linear-gradient(135deg, #4CAF50 0%, #45a049 100%);
  color: white;
  border: none;
  border-radius: 12px;
  font-size: 1.1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(76, 175, 80, 0.3);
}

.select-plant-btn:hover {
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
  background: white;
  border: 2px solid #4CAF50;
  border-radius: 12px;
  box-shadow: 0 4px 15px rgba(76, 175, 80, 0.2);
}

.plant-image {
  width: 80px;
  height: 80px;
  object-fit: cover;
  border-radius: 8px;
}

.plant-info h3 {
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
  z-index: 99999;
  backdrop-filter: blur(4px);
}

.modal-content {
  background: white;
  border-radius: 20px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  max-width: 900px;   /* wider */
  width: 95%;
  max-height: 85vh;   /* taller */
  overflow: hidden;   /* contain header/footer */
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
  max-height: calc(85vh - 86px); /* keep space for header */
  overflow-y: auto;              /* scrollable body */
}

.plant-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 1.25rem;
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
  .plant-grid { grid-template-columns: repeat(2, 1fr); gap: 1rem; }
  
  .modal-content {
    width: 95%;
    margin: 1rem;
  }
  
  .modal-header {
    padding: 1rem 1.5rem;
  }
  
  .modal-body {
    padding: 1.5rem;
  }
  
  .selected-plant-card {
    flex-direction: column;
    text-align: center;
  }
}

@media (max-width: 460px) {
  .plant-grid { grid-template-columns: 1fr; }
}
</style>

/* Collapsible next steps */
.gf-steps-collapsible {
  margin-top: 10px;
  border-top: 1px dashed #e5e7eb;
  padding-top: 10px;
}
.steps-toggle {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: .5rem;
  padding: .6rem .75rem;
  background: #f3f4f6;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
  color: #374151;
}
.steps-toggle:hover {
  background: #eef2ff;
  border-color: #c7d2fe;
}
.chevron {
  transition: transform .18s ease;
}
.chevron.open {
  transform: rotate(180deg);
}
.steps-list {
  margin: .6rem 0 0 0;
  padding-left: 1.1rem;
  display: grid;
  gap: .35rem;
}
.fade-enter-active, .fade-leave-active {
  transition: opacity .15s ease;
}
.fade-enter-from, .fade-leave-to {
  opacity: 0;
}