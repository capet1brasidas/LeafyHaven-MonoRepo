<template>
  <div class="explore-map heatmap-view">

    <section class="hero">
      <div class="hero-background">
        <div class="hero-pattern"></div>
        <div class="hero-overlay"></div>
      </div>

      <div class="hero-content">
        <h2 class="hero-title">Urban Heat Island Heatmap</h2>
        <p class="hero-description">
          Visualize the urban heat island effect across Melbourne CBD. Red areas indicate higher surface temperatures, while green areas are cooler.
        </p>
      </div>
    </section>

    <div class="filter-section">
      <div class="filter-container">
        <div class="filter-buttons">
          <button
            :class="['filter-btn', { active: mapMode === 'Heatmap' }]"
            @click="setMapMode('Heatmap')"
          >
            Urban Heat Island
          </button>
          <button
            :class="['filter-btn', { active: mapMode === 'Greenery' }]"
            @click="setMapMode('Greenery')"
          >
            Greenery Coverage
          </button>
        </div>

        <div class="search-location-controls">
          <div class="search-box">
            <div class="search-input-container">
              <input
                type="text"
                placeholder="Search location..."
                class="search-input"
                v-model="searchQuery"
                @keyup.enter="handleSearch"
              />
            </div>
            <button class="search-btn" @click="handleSearch">Search</button>
          </div>
          <button class="location-btn" @click="handleGetLocation" title="Get My Location">
            🎯
          </button>
        </div>
      </div>
    </div>


    <div class="main-content">

      <div class="left-panel">
        <div v-if="!selectedFeature" class="description">
          <div class="image-container">
            <div 
              class="feature-image" 
              :style="{ background: mapMode === 'Heatmap' ? 'linear-gradient(135deg, #FF6B6B, #EE5A52)' : 'linear-gradient(135deg, #4CAF50, #8BC34A)' }"
            >
              <div class="image-placeholder">
                <div class="image-icon">{{ mapMode === 'Heatmap' ? '🥵' : '🍃' }}</div>
                <div class="image-text">
                  {{ mapMode === 'Heatmap' ? 'Heat Island Index' : 'Greenery Coverage' }}
                </div>
              </div>
            </div>
          </div>
          <h3 style="margin-top:0">Urban Heat Island</h3>
          <p>
            Urban heat island (UHI) is a phenomenon where urban areas are warmer than surrounding rural areas due to human activities and heat-absorbing materials.
          </p>
          <div class="stats" style="margin-top: 1rem;">
            <div class="stat-item toggle-row">
              <div class="stat-label" style="font-weight: 600;">Total regions:</div>
              <div class="stat-value">{{ totalAreas }}</div>

            </div>
            <div class="stat-item toggle-row">
              <div class="stat-label" style="font-weight: 600;">Average UHI index:</div>
              <div class="stat-value">{{ averageUHI.toFixed(2) }}</div>

            </div>
          </div>

          <div class="learn-more-section">
            <button class="learn-more-btn" @click="navigateToGreenSolutions">
                <div class="btn-icon">💡</div>
                <div class="btn-text">Explore Cooling Strategies</div>
            </button>
          </div>
        </div>

        <div v-else class="details-card description">
          <h3 class="details-card-title">{{ selectedFeature.name }}</h3>
          <p class="details-sub"><b>Region Type:</b> SA2/SA3</p>

          <div class="stat-item toggle-row">
            <div class="stat-label">UHI Index:</div>
            <div class="stat-value" :style="{ color: getColorByValue(selectedFeature.uhiIndex) }">{{ selectedFeature.uhiIndex.toFixed(2) }}</div>
          </div>

          <div class="stat-item toggle-row">
            <div class="stat-label">Vegetation Coverage:</div>
            <div class="stat-value" :style="{ color: getGreeneryColor(selectedFeature.percentAnyVeg) }">{{ selectedFeature.percentAnyVeg.toFixed(2) }}%</div>
          </div>
          
          <button class="clear-btn" @click="selectedFeature=null">Clear selection</button>
        </div>
      </div>

      <div class="map-panel">
        <div class="map-container">
          <div ref="mapContainer" class="map-placeholder">
            <div v-if="isLoading" class="loading-overlay">
              <div class="loading-spinner"></div>
              <p>Loading UHI data...</p>
              <div class="progress-bar">
                <div class="progress-fill" :style="{ width: loadingProgress + '%' }"></div>
              </div>
              <p class="progress-text">{{ loadingProgress }}%</p>
            </div>
            <div v-if="error" class="error-overlay">
              <p>{{ error }}</p>
              <button @click="retryLoad" class="retry-button">Try again</button>
            </div>
          </div>

          <div class="custom-zoom-controls">
            <button class="zoom-btn zoom-in" @click="zoomIn" title="Zoom In">+</button>
            <button class="zoom-btn zoom-out" @click="zoomOut" title="Zoom Out">−</button>
          </div>


          <div class="legend">

            <div class="legend-group uhi-legen" v-if="mapMode === 'Heatmap'">
              <div class="legend-group-title">Urban Heat Island Index</div>
              <div class="legend-items">
                <label v-for="item in heatmapLegendItems" :key="item.label" class="toggle-row rating-label">
                  <input type="checkbox" :value="item.label.split(' ')[0]" v-model="selectedLevels" @change="renderHeatmapLayer" class="rating-checkbox"/>
                  <span class="rating-text" data-theme="uhi" :data-rating="getRatingLabelForUHI(item.label)">
                    {{ item.label.split(' ')[0].replace('Very-high', 'Very High').replace('Very-low', 'Very Low') }}
                  </span>
                </label>
              </div>
            </div>

            <div class="legend-group" v-if="mapMode === 'Greenery'">
              <div class="legend-group-title">Greenery Coverage Levels</div>
              <div class="legend-items">
                 <label v-for="item in greeneryLegendItems" :key="item.label" class="toggle-row rating-label">
                  <input type="checkbox" :value="getGreeneryLevelFromLabel(item.label)" v-model="selectedGreeneryLevels" @change="renderGreeneryLayer" class="rating-checkbox"/>
                  <span class="rating-text" data-theme="greenery" :data-rating="getRatingLabelForGreenery(item.label)">
                    {{ item.label.split(' ')[0] }}
                  </span>
                </label>
              </div>
            </div>

            <div class="legend-divider"></div>
            
            <div class="toggle-row" style="font-weight: 600;">
                <span style="color: #6c757d;">Current Map Mode:</span>
                <span style="color: #007bff;">{{ mapMode }}</span>
            </div>
          </div>

          <div class="map-attribution">
            <span>Leaflet | © OpenStreetMap contributors</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue';
import * as L from 'leaflet';
// ⭐ 1. 引入 useRouter 
import { useRouter } from 'vue-router'; 


interface UHIdata {
  sa2_name16?: string;
  sa3_name16?: string;
  unhi_index: number;
  percent_any_veg: number;
  geometry: any; 
  uhi_id?: string; 
}

const mapContainer = ref<HTMLElement | null>(null);
// ⭐ 2. 初始化 router 实例
const router = useRouter(); 


const mapMode = ref<'Heatmap' | 'Greenery'>('Heatmap'); 

const isLoading = ref(false);
const loadingProgress = ref(0);
const error = ref('');
const heatmapData = ref<UHIdata[]>([]);
const searchQuery = ref('');
const selectedFeature = ref<any>(null);

let map: L.Map | null = null;
let heatmapLayer: L.GeoJSON | null = null;
let greeneryLayer: L.GeoJSON | null = null;
let searchMarker: L.Marker | null = null;


const NOMINATIM_BASE = 'https://nominatim.openstreetmap.org';
const ENDPOINTS = {
  nominatimSearch: (q: string, limit = 1) =>
    `${NOMINATIM_BASE}/search?format=json&q=${q}&limit=${limit}&addressdetails=1&accept-language=en`,
};

const API_URL = 'https://api.toughtomatoproj.org/api/uhi';

const debounce = (func: Function, wait: number) => {
  let timeout: number; 
  return (...args: any[]) => {
    clearTimeout(timeout);
    timeout = setTimeout(() => func(...args), wait) as unknown as number; 
  };
};

const heatmapColors = {
  'very-high': '#d7191c',    // Red
  'high': '#fdae61',         // Orange
  'moderate': '#fee08b',      // Yellow
  'low': '#a6d96a',          // Light green
  'very-low': '#1a9850',      // Dark green
};

const greeneryColors = {
  'high': '#089d53',
  'moderate': '#66bd63',
  'low': '#c9e7c9',
};

const uhiLevels = ['Very-high', 'High', 'Moderate', 'Low', 'Very-low'];
const selectedLevels = ref<string[]>(['Very-high', 'High', 'Moderate', 'Low', 'Very-low']);

const greeneryLevels = ['High', 'Moderate', 'Low'];
const selectedGreeneryLevels = ref<string[]>(['High', 'Moderate', 'Low']);


const totalAreas = computed(() => heatmapData.value.length);
const averageUHI = computed(() => {
  if (!heatmapData.value.length) return 0;
  return heatmapData.value.reduce((acc, item) => acc + (item.unhi_index || 0), 0) / heatmapData.value.length;
});

const heatmapLegendItems = [
  { label: 'Very-high (>8)', color: heatmapColors['very-high'] },
  { label: 'High (5-8)', color: heatmapColors['high'] },
  { label: 'Moderate (2-5)', color: heatmapColors['moderate'] },
  { label: 'Low (0-2)', color: heatmapColors['low'] },
  { label: 'Very-low (<0)', color: heatmapColors['very-low'] },
];

const greeneryLegendItems = [
  { label: 'High (>60%)', color: greeneryColors.high },
  { label: 'Moderate (30%-60%)', color: greeneryColors.moderate },
  { label: 'Low (<30%)', color: greeneryColors.low },
];

const getLevelFromLabel = (label: string) => label.split(' ')[0].replace(/Very-(high|low)/, (match) => match.toLowerCase());

const getRatingLabelForUHI = (label: string) => { 
  return getLevelFromLabel(label).toLowerCase(); 
};

const getGreeneryLevelFromLabel = (label: string) => label.split(' ')[0];

const getRatingLabelForGreenery = (label: string) => { 
  return getGreeneryLevelFromLabel(label).toLowerCase(); 
};

const getColorByValue = (v: number) => {
  if (v >= 8) return heatmapColors['very-high'];
  if (v >= 5) return heatmapColors['high'];
  if (v >= 2) return heatmapColors['moderate'];
  if (v >= 0) return heatmapColors['low'];
  return heatmapColors['very-low'];
};

const getLevelByValue = (v: number) => {
  if (v >= 8) return 'Very-high';
  if (v >= 5) return 'High';
  if (v >= 2) return 'Moderate';
  if (v >= 0) return 'Low';
  return 'Very-low';
};

const getGreeneryColor = (v: number) => {
  if (v >= 60) return greeneryColors.high;
  if (v >= 30) return greeneryColors.moderate;
  return greeneryColors.low;
};

const getGreeneryLevelByValue = (v: number) => {
  if (v >= 60) return 'High';
  if (v >= 30) return 'Moderate';
  return 'Low';
};

const initializeMap = async () => {
  if (!mapContainer.value) return;

  delete (L.Icon.Default.prototype as any)._getIconUrl;
  L.Icon.Default.mergeOptions({
    iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
    iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
    shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
  });

  map = L.map(mapContainer.value, {
    center: [-37.8136, 144.9631],
    zoom: 14,
    zoomControl: false, 
  });

  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '© OpenStreetMap contributors',
    maxZoom: 19,
  }).addTo(map);

  // 监听地图移动和缩放
  map.on('moveend', debouncedFetch);
  map.on('zoomend', debouncedFetch);

  return map;
};

const renderHeatmapLayer = () => {
  if (!map) return;
  if (heatmapLayer) map.removeLayer(heatmapLayer);

  const currentZoom = map.getZoom();
  if (currentZoom < 13) {
    return;
  }

  const filteredData = heatmapData.value.filter(item => 
    selectedLevels.value.includes(getLevelByValue(item.unhi_index))
  );

  const geojsonData = {
    type: 'FeatureCollection' as const,
    features: filteredData.map(item => ({
      type: 'Feature' as const,
      properties: {
        sa2_name16: item.sa2_name16,
        sa3_name16: item.sa3_name16,
        unhi_index: item.unhi_index,
        percent_any_veg: item.percent_any_veg,
        uhi_id: item.uhi_id 
      },
      geometry: item.geometry  
    })),
  };

  heatmapLayer = L.geoJSON(geojsonData, {
    style: feature => ({
      color: '#555',
      weight: 0.4,
      fillOpacity: 0.7,
      fillColor: getColorByValue(feature!.properties.unhi_index),
    }),
    onEachFeature: (feature, layer) => {
      layer.on('click', () => {
        selectedFeature.value = {
          name: feature.properties.sa2_name16 || feature.properties.sa3_name16 || 'Region',
          uhiIndex: feature.properties.unhi_index,
          percentAnyVeg: feature.properties.percent_any_veg || 0,
        };
      });
      layer.bindPopup(`
        <b>${feature.properties.sa2_name16 || feature.properties.sa3_name16 || 'Region'}</b><br>
        UHI index: <span style="color:${getColorByValue(feature.properties.unhi_index)}">${feature.properties.unhi_index.toFixed(2)}</span>
      `);
    },
  });

  if (mapMode.value === 'Heatmap') heatmapLayer.addTo(map);
};

const renderGreeneryLayer = () => {
  if (!map) return;
  if (greeneryLayer) map.removeLayer(greeneryLayer);

  const currentZoom = map.getZoom();
  if (currentZoom < 13) {
    return;
  }
  
  const filteredData = heatmapData.value.filter(item => 
    selectedGreeneryLevels.value.includes(getGreeneryLevelByValue(item.percent_any_veg))
  );

  const geojsonData = {
    type: 'FeatureCollection' as const,
    features: filteredData.map(item => ({
      type: 'Feature' as const,
      properties: {
        sa2_name16: item.sa2_name16,
        sa3_name16: item.sa3_name16,
        unhi_index: item.unhi_index,
        percent_any_veg: item.percent_any_veg,
        uhi_id: item.uhi_id
      },
      geometry: item.geometry  
    })),
  };

  greeneryLayer = L.geoJSON(geojsonData, {
    style: feature => ({
      color: '#555',
      weight: 0.4,
      fillOpacity: 0.7,
      fillColor: getGreeneryColor(feature?.properties?.percent_any_veg || 0),
    }),
    onEachFeature: (feature, layer) => {
      layer.on('click', () => {
        selectedFeature.value = {
          name: feature.properties.sa2_name16 || feature.properties.sa3_name16 || 'Region',
          uhiIndex: feature.properties.unhi_index,
          percentAnyVeg: feature.properties.percent_any_veg || 0,
        };
      });
      layer.bindPopup(`
        <b>${feature.properties.sa2_name16 || feature.properties.sa3_name16 || 'Region'}</b><br>
        Vegetation coverage: ${feature.properties.percent_any_veg?.toFixed(2)}%
      `);
    },
  });

  if (mapMode.value === 'Greenery') greeneryLayer.addTo(map);
};


const setMapMode = (mode: 'Heatmap' | 'Greenery') => {
  if (mapMode.value === mode) return; 
  
  mapMode.value = mode;
  selectedFeature.value = null; 

  if (map) {
    if (mode === 'Heatmap') {
      if (greeneryLayer) map.removeLayer(greeneryLayer); 
      renderHeatmapLayer(); 
    } else { 
      if (heatmapLayer) map.removeLayer(heatmapLayer); 
      renderGreeneryLayer(); 
    }
  }
};


const fetchHeatmapData = async () => {
  if (!map) return;

  try {
    isLoading.value = true;
    loadingProgress.value = 0;
    error.value = '';

    const bounds = map.getBounds();
    const zoom = map.getZoom();

    // 只在缩放级别 >= 11 时加载数据
    if (zoom < 11) {
      heatmapData.value = [];
      if (heatmapLayer) map.removeLayer(heatmapLayer);
      if (greeneryLayer) map.removeLayer(greeneryLayer);
      isLoading.value = false;
      return;
    }

    const params = new URLSearchParams({
      minLat: bounds.getSouth().toString(),
      maxLat: bounds.getNorth().toString(),
      minLng: bounds.getWest().toString(),
      maxLng: bounds.getEast().toString(),
      zoom: zoom.toString(),
    });

    loadingProgress.value = 30;

    // 使用边界查询 API
    const res = await fetch(`${API_URL}/by-bounds?${params}`);
    if (!res.ok) throw new Error('API is not usable');
    
    loadingProgress.value = 60;
    
    const data = await res.json();
    
    loadingProgress.value = 80;
    
    heatmapData.value = data.map((item: any) => ({
      // GeoJSON 解析
      geometry: item.geometry ? JSON.parse(item.geometry) : null,
      // 显式解析为数字，以匹配 UHIdata 接口
      unhi_index: parseFloat(item.unhi_index), 
      percent_any_veg: parseFloat(item.percent_any_veg),
      // 传递其他属性
      sa2_name16: item.sa2_name16,
      sa3_name16: item.sa3_name16,
      uhi_id: item.uhi_id,
    })) as UHIdata[]; 
    // ⭐

    loadingProgress.value = 90;
    
    // 延迟渲染，避免阻塞 UI
    await nextTick();
    
    if (mapMode.value === 'Heatmap') {
      renderHeatmapLayer();
    } else {
      renderGreeneryLayer();
    }
    
    loadingProgress.value = 100;

  } catch (err: any) {
    console.error(err);
    error.value = 'Failed to load the heat island data';
  } finally {
    setTimeout(() => {
      isLoading.value = false;
      loadingProgress.value = 0;
    }, 300);
  }
};

// 创建防抖版本
const debouncedFetch = debounce(fetchHeatmapData, 500);

const zoomIn = () => {
  if (map) map.zoomIn();
};

const zoomOut = () => {
  if (map) map.zoomOut();
};

const handleSearch = async () => { /* ... implementation ... */ };
const retryLoad = () => fetchHeatmapData();
const handleResize = () => {
  if (map) {
    map.invalidateSize();
  }
};
const handleGetLocation = () => { console.log('Get Location clicked'); }; 
const navigateToGreenSolutions = () => { console.log('Navigate to Green Solutions');
  router.push({ name: 'resources' }); 
 }; 



onMounted(async () => {
  const link = document.createElement('link');
  link.rel = 'stylesheet';
  link.href = 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/leaflet.css';
  document.head.appendChild(link);

  await nextTick();
  await initializeMap();

  fetchHeatmapData();

  window.addEventListener('resize', handleResize);
});

onUnmounted(() => {
  if (map) {
    map.off('moveend', debouncedFetch);
    map.off('zoomend', debouncedFetch);
    map.remove();
  }
  window.removeEventListener('resize', handleResize);
  map = null;
  heatmapLayer = null;
  greeneryLayer = null;
  searchMarker = null;
});
</script>

<style scoped>
/* (所有 <style> 标签中的内容保持不变) */

.explore-map {
  min-height: 100vh;
  background: white;
}

/* Hero Section */
.hero {
  position: relative;
  height: 250px;
  overflow: hidden;
  margin-bottom: 1rem;
  background: #8E44AD;
  display: flex;
  align-items: flex-end;
  justify-content: center;
  padding-bottom: 2rem;
}

.hero-background {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: #8E44AD;
  z-index: -1;
}

.hero-pattern {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-image: 
    radial-gradient(circle at 20% 80%, rgba(255, 255, 255, 0.1) 0%, transparent 50%),
    radial-gradient(circle at 80% 20%, rgba(255, 255, 255, 0.1) 0%, transparent 50%);
  animation: float 20s ease-in-out infinite;
  z-index: 0;
}

@keyframes float {
  0%, 100% { transform: translateY(0px) rotate(0deg); }
  50% { transform: translateY(-20px) rotate(1deg); }
}

.hero-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.2);
  z-index: 1;
}

.hero-content {
  position: relative;
  z-index: 2;
  text-align: center;
  color: white;
  padding: 2rem;
  max-width: 800px;
  width: 90%;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.hero-title {
  font-size: 2.5rem;
  font-weight: 800;
  margin-bottom: 1rem;
  line-height: 1.1;
  text-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
  margin-top: 0;
}

.highlight {
  background: linear-gradient(45deg, #FF6B6B, #FFE66D);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.hero-description {
  font-size: 1rem;
  line-height: 1.5;
  margin-bottom: 0;
  text-shadow: 1px 1px 2px rgba(0, 0, 0, 0.5);
  margin-top: 0;
}


/* Filter Section */
.filter-section {
  background: white;
  padding: 0.75rem 2rem;
  border-bottom: 1px solid #e9ecef;
}

.filter-container {
  max-width: 1400px;
  margin: 0 auto;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 2rem;
}

.filter-buttons {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
}

.search-location-controls {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.search-box {
  display: flex;
  background: white;
  border: 2px solid #4CAF50;
  border-radius: 50px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(76, 175, 80, 0.2);
  position: relative;
}

.search-input-container {
  position: relative;
  flex: 1;
}

.search-input {
  padding: 0.75rem 1rem;
  border: none;
  outline: none;
  font-size: 0.9rem;
  min-width: 250px;
  background: white;
}

.search-input::placeholder {
  color: #6c757d;
}

.search-btn {
  padding: 0.75rem 1.5rem;
  background: #4CAF50;
  color: white;
  border: none;
  border-radius: 50px !important;
  cursor: pointer;
  font-size: 0.9rem;
  font-weight: 600;
  transition: background 0.3s ease;
  appearance: none;
  outline: none;
}

.search-btn:hover {
  background: #45a049;
}

.location-btn {
  width: 44px;
  height: 44px;
  background: #4CAF50;
  color: white;
  border: none;
  border-radius: 50% !important;
  cursor: pointer;
  font-size: 1.2rem;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(76, 175, 80, 0.3);
  appearance: none;
  outline: none;
}

.location-btn:hover {
  background: #45a049;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(76, 175, 80, 0.4);
}

/* 自动补全建议列表样式 */
.suggestions-dropdown {
  position: absolute;
  top: 100%;
  left: 0;
  right: 0;
  background: white;
  border: 2px solid #4CAF50;
  border-top: none;
  border-radius: 0 0 50px 50px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  z-index: 9999;
  max-height: 400px;
  overflow-y: auto;
  min-height: 50px;
}

.suggestion-item {
  padding: 0.5rem 1rem;
  cursor: pointer;
  border-bottom: 1px solid #f8f9fa;
  transition: background-color 0.2s ease;
  display: flex;
  align-items: center;
  gap: 0.75rem;
  min-height: 40px;
}

.suggestion-item:last-child {
  border-bottom: none;
}

.suggestion-item:hover,
.suggestion-item.selected {
  background-color: #f8f9fa;
}

.suggestion-item.selected {
  background-color: #e3f2fd;
}

.suggestion-icon {
  font-size: 1rem;
  color: #6c757d;
  flex-shrink: 0;
}

.suggestion-content {
  flex: 1;
  min-width: 0;
}

.suggestion-main {
  font-weight: 500;
  color: #2c3e50;
  font-size: 0.9rem;
  margin-bottom: 0.2rem;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.suggestion-detail {
  color: #6c757d;
  font-size: 0.8rem;
  line-height: 1.3;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* 加载状态样式 */
.suggestions-loading {
  position: absolute;
  top: 100%;
  left: 0;
  right: 0;
  background: white;
  border: 1px solid #e9ecef;
  border-top: none;
  border-radius: 0 0 8px 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  z-index: 1000;
  padding: 1rem;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  color: #6c757d;
  font-size: 0.9rem;
}

.loading-spinner {
  width: 16px;
  height: 16px;
  border: 2px solid #e9ecef;
  border-top: 2px solid #4CAF50;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.filter-btn {
  background: white;
  border: 2px solid #4CAF50;
  padding: 0.75rem 1.5rem;
  border-radius: 50px !important;
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  color: #4CAF50;
  box-shadow: 0 2px 8px rgba(76, 175, 80, 0.2);
  appearance: none;
  outline: none;
}

.filter-btn:hover {
  background: #4CAF50;
  color: white;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(76, 175, 80, 0.3);
}

.filter-btn.active {
  background: #4CAF50;
  color: white;
  border-color: #4CAF50;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(76, 175, 80, 0.3);
}

/* Main Content */
.main-content {
  max-width: 1400px;
  margin: 0 auto;
  padding: 1rem 2rem;
  display: grid;
  grid-template-columns: 300px 1fr;
  gap: 1.5rem;
  min-height: calc(100vh - 400px);
}

/* Left Panel */
.left-panel {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.image-container {
  background: white;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
}

.feature-image {
  width: 100%;
  height: 200px;
  background: linear-gradient(135deg, #4CAF50, #8BC34A);
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
}

.image-placeholder {
  text-align: center;
  color: white;
}

.image-icon {
  font-size: 3rem;
  margin-bottom: 0.5rem;
}

.image-text {
  font-size: 1.1rem;
  font-weight: 600;
}

.description {
  background: white;
  padding: 1.5rem;
  border-radius: 8px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
}

.description p {
  color: #495057;
  line-height: 1.6;
  margin: 0;
}

/* Learn More Section */
.learn-more-section {
  margin-top: 1.5rem;
}

.learn-more-btn {
  background: white;
  border: none;
  padding: 1.5rem;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.75rem;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  position: relative;
  overflow: hidden;
}

.learn-more-btn::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 3px;
  background: linear-gradient(90deg, #007bff 0%, #ffc107 100%);
}

.learn-more-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.15);
}

.learn-more-btn:active {
  transform: translateY(0);
}

.btn-icon {
  font-size: 2.5rem;
  color: #4CAF50;
  font-weight: bold;
  line-height: 1;
}

.btn-text {
  color: #1a365d;
  font-size: 0.85rem;
  font-weight: 600;
  text-align: center;
  line-height: 1.2;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* Map Panel */
.map-panel {
  background: white;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  position: relative;
}

.map-container {
  position: relative;
  height: 100%;
  min-height: 500px;
}

/* Map Area */
.map-area {
  height: 100%;
  position: relative;
}

.map-placeholder {
  height: 100%;
  width: 100%;
  min-height: 500px;
}

/* Custom Zoom Controls */
.custom-zoom-controls {
  position: absolute;
  top: 1rem;
  left: 1rem;
  z-index: 1000;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.zoom-btn {
  width: 40px;
  height: 40px;
  background: white;
  border: 2px solid #4CAF50;
  border-radius: 6px;
  cursor: pointer;
  font-size: 1.2rem;
  font-weight: bold;
  color: #4CAF50;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(76, 175, 80, 0.2);
  user-select: none;
}

.zoom-btn:hover {
  background: #4CAF50;
  color: white;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(76, 175, 80, 0.3);
}

.zoom-btn:active {
  transform: translateY(0);
  box-shadow: 0 2px 6px rgba(76, 175, 80, 0.2);
}

.zoom-in {
  border-bottom: 1px solid #e9ecef;
}

.zoom-out {
  font-size: 1.4rem;
  line-height: 1;
}

/* Legend */
.legend {
  position: absolute;
  top: 0.5rem;
  right: 1rem;
  background: rgba(255,255,255,0.95);
  padding: 0.75rem;
  border-radius: 8px;
  box-shadow: 0 2px 6px rgba(0,0,0,0.2);
  max-width: 200px;
  font-size: 14px;
  z-index: 1000;
  max-height: 280px;
  overflow-y: auto;
}
.legend-group { 
  margin-top: 0.2rem; 
}

.legend-group + .legend-group { 
  margin-top: 0.5rem; 
  border-top: 1px solid #eef1f3; 
  padding-top: 0.5rem; 
}
.legend-group-title {
  font-size: 0.85rem;
  font-weight: 600;
  color: #2c3e50;
  margin-bottom: 0.3rem;
}

.legend-group-title span { 
  margin-left: 4px; 
  color: #6c757d; 
  font-weight: 500; 
}

.legend-items {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}
.toggle-row { 
  display: flex; 
  align-items: center; 
  gap: 0.5rem; 
  font-size: 0.85rem; 
  color: #495057;
  margin-bottom: 4px;
}

.toggle-row input { 
  width: 16px; 
  height: 16px;
  cursor: pointer;
}

.legend-divider { 
  border-top: 1px solid #ccc;
  margin: 8px 0;
}

/* Custom Map Controls */
.custom-zoom-control {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.custom-search-control {
  margin-bottom: 1rem;
  margin-top: 1rem;
}

.custom-zoom-control .control-btn,
.custom-search-control .control-btn {
  width: 40px;
  height: 40px;
  background: white;
  border: 1px solid #dee2e6;
  border-radius: 4px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.2rem;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.custom-zoom-control .control-btn:hover,
.custom-search-control .control-btn:hover {
  background: #f8f9fa;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.custom-search-control .search-box {
  display: flex;
  background: white;
  border-radius: 6px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  margin-bottom: 0.5rem;
}

.custom-search-control .search-input {
  padding: 0.75rem 1rem;
  border: none;
  outline: none;
  font-size: 0.9rem;
  min-width: 200px;
}

.custom-search-control .search-btn {
  padding: 0.75rem 1rem;
  background: #4CAF50;
  color: white;
  border: none;
  border-radius: 50px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: background 0.3s ease;
}

.custom-search-control .search-btn:hover {
  background: #45a049;
}

/* Search Marker Styles */
.search-marker {
  background: none !important;
  border: none !important;
}

.search-marker::before {
  content: '📍';
  font-size: 40px;
  color: #007bff;
  filter: drop-shadow(3px 3px 6px rgba(0, 123, 255, 0.6));
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0% { transform: scale(1); }
  50% { transform: scale(1.1); }
  100% { transform: scale(1); }
}

.location-marker {
  background: none !important;
  border: none !important;
}

.location-marker::before {
  content: '📍';
  font-size: 40px;
  filter: drop-shadow(3px 3px 6px rgba(0, 0, 0, 0.6));
  animation: pulse 2s infinite;
}

/* Map Attribution */
.map-attribution {
  position: absolute;
  bottom: 1rem;
  right: 1rem;
  background: rgba(255, 255, 255, 0.9);
  padding: 0.5rem 1rem;
  border-radius: 4px;
  font-size: 0.8rem;
  color: #6c757d;
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  z-index: 5;
}

/* Overview Map Button */
.overview-btn {
  position: absolute;
  bottom: 1rem;
  left: 1rem;
  background: white;
  border: 1px solid #dee2e6;
  padding: 0.5rem 1rem;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.9rem;
  color: #495057;
  transition: all 0.3s ease;
  z-index: 5;
}

.overview-btn:hover {
  background: #f8f9fa;
}

/* Responsive Design */
@media (max-width: 1200px) {
  .main-content {
    grid-template-columns: 250px 1fr;
    gap: 1.5rem;
  }
}

@media (max-width: 768px) {
  .header-content {
    flex-direction: column;
    gap: 1rem;
  }
  
  .main-title {
    font-size: 1.5rem;
  }
  
  .filter-container {
    flex-direction: column;
    gap: 1rem;
    align-items: stretch;
  }
  
  .filter-buttons {
    gap: 0.25rem;
    justify-content: center;
  }
  
  .filter-btn {
    font-size: 0.8rem;
    padding: 0.4rem 0.8rem;
  }
  
  .search-location-controls {
    flex-direction: column;
    gap: 0.5rem;
  }
  
  .search-box {
    width: 100%;
  }
  
  .search-input {
    min-width: auto;
    flex: 1;
  }
  
  .location-btn {
    width: 100%;
    height: 44px;
  }
  
  .main-content {
    grid-template-columns: 1fr;
    padding: 1rem;
  }
  
  .left-panel {
    order: 2;
  }
  
  .map-panel {
    order: 1;
  }
  
  .search-input {
    min-width: 150px;
  }
  
  .legend {
    position: relative;
    top: auto;
    right: auto;
    margin: 1rem;
  }
}
/* Rooftop info toggle styles */
.legend-divider { height: 1px; background: #eef1f3; margin: 0.5rem 0; }

.toggle-row { 
  display: flex; 
  align-items: center; 
  gap: 0.5rem; 
  font-size: 0.8rem; 
  color: #495057; 
  margin-bottom: 4px;
}

.toggle-row input { 
  width: 16px; 
  height: 16px; 
}

/* Rating label styles */
.rating-label {
  display: flex;
  align-items: center;
  margin-bottom: 6px;
  cursor: pointer;
}

.rating-checkbox {
  margin-right: 8px;
  cursor: pointer;
  accent-color: #007bff;
}

.rating-text {
  font-weight: 500;
  font-size: 0.7rem;
  color: #ffffff;
  padding: 3px 8px;
  border-radius: 14px;
  text-align: center;
  min-width: 70px;
  display: inline-block;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
}

.rating-text:hover {
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
}

.rating-text[data-theme="uhi"][data-rating="very-high"] {
  background: linear-gradient(135deg, #cc0000, #990000);
}

.rating-text[data-theme="uhi"][data-rating="high"] {
  background: linear-gradient(135deg, #fdae61, #f6a43a);
}

.rating-text[data-theme="uhi"][data-rating="moderate"] {
  background: linear-gradient(135deg, #fee08b, #f7d36a);
  color: #333333;
}

.rating-text[data-theme="uhi"][data-rating="low"] {
  background: linear-gradient(135deg, #a6d96a, #8bc963);
}

.rating-text[data-theme="uhi"][data-rating="very-low"] {
  background: linear-gradient(135deg, #1a9850, #147c3f);
}

/* Greenery Levels */
.rating-text[data-theme="greenery"][data-rating="high"] {
  background: linear-gradient(135deg, #4caf50, #388e3c);
}

.rating-text[data-theme="greenery"][data-rating="moderate"] {
  background: linear-gradient(135deg, #66bd63, #509e4d);
}

.rating-text[data-theme="greenery"][data-rating="low"] {
  background: linear-gradient(135deg, #c9e7c9, #b8d6b8);
  color: #333333;
}

/* "Green solutions" button style */
.green-btn {
  align-self: start;
  background: #28a745;
  border: 1px solid #28a745;
  border-radius: 6px;
  padding: 0.4rem 0.8rem;
  cursor: pointer;
  color: white;
  font-weight: 600;
  transition: background 0.3s ease;
}
.green-btn:hover {
  background: #218838;
  border-color: #1e7e34;
}

/* Feature Details Card & Badges for Constraint Polygons */
.details-card {
  background: white;
  border-radius: 8px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.1);
  padding: 1rem;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}
.details-title {
  margin: 0;
  font-size: 1.25rem;
  font-weight: 700;
}
.details-sub {
  margin: 0;
  color: #6c757d;
}
.details-meter .bar {
  height: 10px;
  background: #f1f3f5;
  border-radius: 999px;
  overflow: hidden;
}
.details-meter .bar {
  height: 100%;
  background: linear-gradient(90deg, #66bd63, #fdae61, #d7191c);
}
.badge.level {
  display: inline-block;
  padding: 0.15rem 0.5rem;
  border-radius: 999px;
  font-size: 0.8rem;
  color: #fff;
  margin-left: 0.25rem;
  text-transform: capitalize;
}
.badge.level.high { background: #d7191c; }
.badge.level.constrained { background: #fdae61; }
.badge.level.moderate { background: #fee08b; color: #333; }
.badge.level.low { background: #d9ef8b; color: #333; }
.badge.level.none { background: #66bd63; }
.badge.level.too-constrained { background: #999; }
.clear-btn {
  align-self: start;
  background: #f8f9fa;
  border: 1px solid #dee2e6;
  border-radius: 6px;
  padding: 0.4rem 0.8rem;
  cursor: pointer;
}
.muted { color: #6c757d; font-size: 0.9rem; }

:deep(.leaflet-pane.leaflet-overlay-pane svg path) {
  vector-effect: non-scaling-stroke;
}

/* Loading overlay styles */
.loading-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(255, 255, 255, 0.95);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  z-index: 2000;
  gap: 1rem;
}

.loading-spinner {
  width: 50px;
  height: 50px;
  border: 4px solid #e9ecef;
  border-top: 4px solid #4CAF50;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

.progress-bar {
  width: 200px;
  height: 8px;
  background: #e9ecef;
  border-radius: 4px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #007bff, #0056b3);
  transition: width 0.3s ease;
  border-radius: 4px;
}

.progress-text {
  font-size: 0.9rem;
  color: #6c757d;
  font-weight: 600;
  margin: 0;
}

.error-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(255, 255, 255, 0.95);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  z-index: 2000;
  gap: 1rem;
}

.retry-button {
  background: #007bff;
  color: white;
  border: none;
  padding: 0.75rem 1.5rem;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.9rem;
  font-weight: 600;
  transition: background 0.3s ease;
}

.retry-button:hover {
  background: #0056b3;
}
</style>