<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, nextTick, watch } from 'vue'
import { useRouter } from 'vue-router'
import * as L from 'leaflet'
import 'leaflet/dist/leaflet.css'

// ---------- Centralized API & URL constants ----------
const API_BASE = import.meta.env.VITE_API_BASE ?? 'https://api.toughtomatoproj.org/api'
const NOMINATIM_BASE = 'https://nominatim.openstreetmap.org'
const TILE_URL = 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png'

const ENDPOINTS = {
  // backend
  rooftopDetailExt: (id: number | string) => `${API_BASE}/rooftop/detail/${id}`,
  rooftopDetailInt: (id: number | string) => `${API_BASE}/rooftop/detail/int/${id}`,
  extArea: `${API_BASE}/rooftop/ext/area`,
  intArea: `${API_BASE}/rooftop/int/area`,
  extLarge: `${API_BASE}/rooftop/ext/large`,
  intLarge: `${API_BASE}/rooftop/int/large`,

  // openstreetmap nominatim
  nominatimSearch: (q: string, limit = 1) =>
    `${NOMINATIM_BASE}/search?format=json&q=${q}&limit=${limit}&addressdetails=1&accept-language=en`,
  nominatimReverse: (lat: number, lon: number) =>
    `${NOMINATIM_BASE}/reverse?format=json&lat=${lat}&lon=${lon}&accept-language=en`
}
// -----------------------------------------------------

// Types
type ConstraintLevel = 'high' | 'constrained' | 'moderate' | 'low' | 'none' | 'too-constrained'

// Router
const router = useRouter()

// 响应式数据
const searchQuery = ref('')
const selectedFilter = ref('Green rooftop intensive')
const mapContainer = ref<HTMLElement>()
let map: L.Map | null = null
let searchControl: L.Control | null = null

// 自动补全相关数据
const suggestions = ref<any[]>([])
const selectedSuggestionIndex = ref(-1)
const showSuggestions = ref(false)
const isSearching = ref(false)

const selectedFeature = ref<any | null>(null)

// --- Left detail state for building-footprint API ---
const leftLoading = ref(false)
const leftError = ref<string | null>(null)
const leftDetail = ref<any | null>(null)

// format helpers
const formatNumber = (v?: number, unit = 'm') => {
  if (v == null || isNaN(v)) return '—'
  return `${new Intl.NumberFormat('en-AU', { maximumFractionDigits: 2 }).format(Number(v))} ${unit}`
}

// map API payload to a friendly view model (handles nulls)
const detailView = computed(() => {
  const d = leftDetail.value
  if (!d) return null
  const n = (x: any) => (x == null || x === '' ? null : Number(x))
  const t = (x: any) => (x == null || x === '' ? null : String(x))

  return {
    exRoofId: t(d.ex_roof_id),
    roofType: t(d.roof_type),
    footprintType: t(d.footprint_type),
    structureId: t(d.structure_id),
    shapeArea: n(d.shape_area),
    shapeLength: n(d.shape_leng),
    fpMinElev: n(d.footprint_min_elevation),
    fpMaxElev: n(d.footprint_max_elevation),
    stMinElev: n(d.structure_min_elevation),
    stMaxElev: n(d.structure_max_elevation),
    rating: t(d.rating)
  }
})

// fetch detail from backend by ex_roof_id
async function loadBuildingDetail(exRoofId: number | string) {
  leftLoading.value = true
  leftError.value = null
  leftDetail.value = null
  try {
    // NOTE: adjust base URL if needed
    const isExt = selectedFilter.value === 'Green rooftop extensive'
    const url = isExt ? ENDPOINTS.rooftopDetailExt(exRoofId) : ENDPOINTS.rooftopDetailInt(exRoofId)
    const res = await fetch(url)
    if (!res.ok) throw new Error(String(res.status))
    const data = await res.json()
    console.log('Fetched building detail:', data)
    leftDetail.value = Array.isArray(data) ? (data[0] ?? null) : data
  } catch (e) {
    console.error('detail fetch error', e)
    leftError.value = 'Failed to load building details.'
  } finally {
    leftLoading.value = false
  }
}
// Sidebar details for a clicked rooftop
interface RooftopDetails {
  kind: 'rooftop'
  title: string
  type: string
  rating: string
  areaText: string
  area?: number
  roofType?: string
  height?: number
}
function setRooftopSidebar(d: RooftopDetails) {
  selectedFeature.value = d
}
let constraintsLayer: L.GeoJSON | null = null
const selectedRatings = ref<string[]>(['Very Poor', 'Poor', 'Moderate', 'Good', 'Excellent'])


// api for get rooftop data
let rooftopsLayer: L.GeoJSON | null = null
const ZOOM_THRESHOLD = 15
// 控制是否显示屋顶图层
const showRooftops = ref(true)

const ratingColors: Record<string, string> = {
  'Very Poor': '#d7191c',
  'Poor': '#fdae61',
  'Moderate': '#fee08b',
  'Good': '#d9ef8b',
  'Excellent': '#66bd63',
}

const ratingOptions = Object.keys(ratingColors)

// -------- helpers: reverse geocode & area format --------
async function reverseGeocode(lat: number, lng: number): Promise<string | null> {
  try {
    const url = `${ENDPOINTS.nominatimReverse(lat, lng)}&zoom=18`;
    const res = await fetch(url, { headers: { 'Accept': 'application/json' } });
    if (!res.ok) return null;
    const data = await res.json();
    if (!data || !data.display_name) return null;
    // keep it short: first 2-3 parts
    const parts = String(data.display_name).split(',').map((s: string) => s.trim());
    return parts.slice(0, 3).join(', ');
  } catch {
    return null;
  }
}

function formatArea(v?: number): string {
  if (v == null || isNaN(v)) return '—';
  return `${new Intl.NumberFormat('en-AU', { maximumFractionDigits: 2 }).format(v)} m²`;
}

// Legend suffix shown as intensive/extensive based on current filter
const legendSuffix = computed(() => {
  if (selectedFilter.value.toLowerCase().includes('intensive')) return 'intensive'
  if (selectedFilter.value.toLowerCase().includes('extensive')) return 'extensive'
  return null
})

// 清除屋顶图层
const clearRooftopsLayer = () => {
  if (rooftopsLayer && map) {
    map.removeLayer(rooftopsLayer)
    rooftopsLayer = null
  }
  console.log("hello")
}

// 高频交互防抖
let fetchTimer: number | null = null

// --- Pause map re-fetch while a popup is open (Solution A) ---
let fetchPaused = false;
const guardedFetch = async () => {
  if (fetchPaused) return;     // 弹窗打开时，不触发取数与重绘
  await fetchRooftopsIfNeeded();
};

const fetchRooftopsIfNeeded = async () => {
  if (!map) return;
  // Switch off: clear and return
  if (!showRooftops.value) {
    clearRooftopsLayer();
    return;
  }

  // Only work for the green rooftop filters
  const filter = selectedFilter.value;
  const isExt = filter === 'Green rooftop extensive';
  const isInt = filter === 'Green rooftop intensive';
  if (!isExt && !isInt) {
    clearRooftopsLayer();
    return;
  }

  // debounce
  if (fetchTimer) window.clearTimeout(fetchTimer as any);
  fetchTimer = window.setTimeout(async () => {
    try {
      if (!map) return;

      const zoom = map.getZoom();
      const b = map.getBounds();
      const miny = b.getSouth();
      const minx = b.getWest();
      const maxy = b.getNorth();
      const maxx = b.getEast();

      // Decide endpoint by zoom + filter
      let url = '';
      if (zoom >= ZOOM_THRESHOLD) {
        if (isExt) url = `${ENDPOINTS.extArea}?minx=${minx}&miny=${miny}&maxx=${maxx}&maxy=${maxy}`;
        if (isInt) url = `${ENDPOINTS.intArea}?minx=${minx}&miny=${miny}&maxx=${maxx}&maxy=${maxy}`;
      } else {
        if (isExt) url = `${ENDPOINTS.extLarge}?minx=${minx}&miny=${miny}&maxx=${maxx}&maxy=${maxy}`;
        if (isInt) url = `${ENDPOINTS.intLarge}?minx=${minx}&miny=${miny}&maxx=${maxx}&maxy=${maxy}`;
      }

      // console.log('Fetching rooftops from:', url, ' zoom:', zoom);
      if (!url) {
        // If we have no suitable endpoint (e.g., intensive at low zoom), clear any layer and bail.
        clearRooftopsLayer();
        return;
      }

      const res = await fetch(url);
      if (!res.ok) return
      const rows: any[] = await res.json();
      // console.log(`Fetched ${rows.length} rooftops from API`);
      // console.log('Sample row:', rows[0]);

      // Convert rows to GeoJSON FeatureCollection
      const fc: GeoJSON.FeatureCollection = {
        type: 'FeatureCollection',
        features: rows
          .filter(r => selectedRatings.value.includes(r.rating))
          .map(r => {
            const exId = (
              r.ex_roof_id ?? r.in_roof_id
            );
            const geomAny = r.geom ?? r.geometry;
            const parsedGeom = typeof geomAny === 'string' ? JSON.parse(geomAny) : geomAny;
            return {
            type: 'Feature',
            properties: {
                ex_roof_id: exId,
              rating: r.rating,
              roof_type: r.roofType ?? r.roof_type,
                shape_area: (r.shape_area ?? r.shapeArea ?? r.shapearea)
            },
              geometry: parsedGeom,
            } as GeoJSON.Feature;
          }),
      };

      console.log('Converted FeatureCollection:', fc);

      clearRooftopsLayer();

      rooftopsLayer = L.geoJSON(fc, {
        style: (feature) => {
          const rating = (feature?.properties as any)?.rating || '';
          const fill = ratingColors[rating] || '#20c997';
          return { color: '#ffffff', weight: 1, fillOpacity: 0.7, fillColor: fill };
        },
        onEachFeature: (feature, layer) => {
          const p: any = feature.properties || {};
          // console.log('Processing feature with properties:', p);
          const id = (p.ex_roof_id ?? p.roofId ?? p.roof_id ?? (feature as any).id ?? p.gid ?? p.id ?? null);
          // console.log('Determined rooftop ID as:', id);
          console.debug('feature props for id check:', p, 'resolved id:', id);
          const rating = p.rating ?? 'Unknown';
          const roofType = p.roof_type ?? (isExt ? 'extensive' : 'intensive');
          const areaText = formatArea(p.shape_area);

          // Prefill sidebar on feature click (before address is resolved)
          layer.on('click', () => {
            const clickedID = p.ex_roof_id;;
            console.log('layer clicked, id is ', id)
            setRooftopSidebar({
              kind: 'rooftop',
              title: 'Loading address…',
              type: roofType,
              rating,
              areaText,
              area: p.shape_area
            })
            // Load backend detail for this rooftop
            if (clickedID != null) {
              console.log('Loading detail for rooftop ID:', clickedID)
              loadBuildingDetail(clickedID)
            } else {
              console.warn('No rooftop ID found on feature, cannot load detail')
            }
          })

          // compute a center for the feature (works for polygons/lines/points)
          let center: L.LatLng | null = null;
          try {
            if ((layer as any).getBounds) {
              center = (layer as any).getBounds().getCenter();
            }
          } catch {}
          if (!center && feature.geometry?.type === 'Point') {
            const [lng, lat] = (feature.geometry as GeoJSON.Point).coordinates;
            center = L.latLng(lat, lng);
          }

          // initial popup with loading title
          const initial = `
            <div style="min-width:220px">
              <div style="font-weight:700;margin-bottom:6px">Loading address…</div>
              <div><b>Green rooftop Type:</b> ${roofType}</div>
              <div><b>Rating:</b> ${rating}</div>
              <div><b>Area:</b> ${areaText}</div>
            </div>
          `;
          layer.bindPopup(initial);
          // Pause auto-refresh while popup is visible to avoid layer being cleared by autoPan-triggered moveend
          layer.on('popupopen', () => {
            fetchPaused = true;
          });
          layer.on('popupclose', () => {
            // 小延迟，等 autoPan/关闭动画结束再恢复
            setTimeout(() => { fetchPaused = false; }, 500);
          });

          // on open, reverse-geocode and update title
          layer.on('popupopen', async () => {
            if (!center) return; // nothing to update
            const addr = await reverseGeocode(center!.lat, center!.lng);
            const title = addr ? addr : `Rooftop #${id}`;
            // Update the sidebar title if showing a rooftop entry
            if ((selectedFeature.value as any)?.kind === 'rooftop') {
              selectedFeature.value = { ...(selectedFeature.value as any), title }
            }
            const html = `
              <div style="min-width:220px">
                <div style="font-weight:700;margin-bottom:6px">${title}</div>
                <div><b>Green rooftop Type:</b> ${roofType}</div>
                <div><b>Rating:</b> ${rating}</div>
                <div><b>Area:</b> ${areaText}</div>
              </div>
            `;
            (layer as any).setPopupContent(html);
          });
        },
      });
      rooftopsLayer.addTo(map!);
    } catch (e) {
      console.error('Error fetching/painting rooftops:', e);
    }
  }, 200);
};


// 过滤器选项
const filterOptions = [
  'Green rooftop intensive',
  'Green rooftop extensive'
]

const constraintColors: Record<ConstraintLevel, string> = {
  'high': '#d7191c',
  'constrained': '#fdae61',
  'moderate': '#fee08b',
  'low': '#d9ef8b',
  'none': '#66bd63',
  'too-constrained': '#999999'
}

function polygonStyle(feature?: GeoJSON.Feature): L.PathOptions {
  const level = (feature?.properties as any)?.level as ConstraintLevel
  return {
    color: '#ffffff',
    weight: 1,
    fillOpacity: 0.65,
    fillColor: constraintColors[level || 'moderate']
  }
}

// --- Datasets loaded from backend (GeoJSON FeatureCollection<Point>) ---
const intensiveFC = ref<GeoJSON.FeatureCollection | null>(null)
const extensiveFC = ref<GeoJSON.FeatureCollection | null>(null)

// Marker color for types
const greenTypeColor: Record<'intensive' | 'extensive', string> = {
  intensive: '#28a745',
  extensive: '#20c997'
}

// 初始化地图
const initMap = async () => {
  if (!mapContainer.value) return

  // 创建地图实例
  map = L.map(mapContainer.value, {
    center: [-37.8136, 144.9631], // 墨尔本市中心
    zoom: 17,
    zoomControl: false // 禁用默认缩放控件
  })

  // 绑定一次事件：缩放或拖动后拉取面数据（若达到阈值）
  map.on('zoomend moveend', guardedFetch)

  // 添加OpenStreetMap图层
  L.tileLayer(TILE_URL, {
    attribution: '© OpenStreetMap contributors'
  }).addTo(map)

  // 移除自定义缩放控件调用，使用HTML模板中的控件
}


// 根据 FeatureCollection 添加点标记
const addGreenMarkers = (fc: GeoJSON.FeatureCollection, type: 'intensive' | 'extensive') => {

  if (!map) return
  clearRooftopsLayer()

  // 清除现有圆点标记
  map.eachLayer((layer) => {
    if (layer instanceof L.CircleMarker) {
      map?.removeLayer(layer)
    }
  })

  fc.features.forEach((f) => {
    if (f.geometry?.type !== 'Point') return
    const [lng, lat] = (f.geometry as GeoJSON.Point).coordinates
    const name = (f.properties as any)?.name || 'Green roof'

    const marker = L.circleMarker([lat, lng], {
      radius: 7,
      fillColor: greenTypeColor[type],
      color: '#fff',
      weight: 2,
      opacity: 1,
      fillOpacity: 0.85
    })

    marker.bindPopup(`
      <div style="text-align:center">
        <h4 style="margin:0 0 6px 0">${name}</h4>
        <p style="margin:0;color:#6c757d">Type: ${type}</p>
      </div>
    `)

    marker.addTo(map!)
  })
}

// Legend 点击控制
const toggleShowRooftops = () => {
  fetchRooftopsIfNeeded()
}

// 添加自定义控件
const addCustomControls = () => {
  if (!map) return

  // 缩放控件
  const zoomControl = L.Control.extend({
    onAdd: function() {
      const div = L.DomUtil.create('div', 'custom-zoom-control')
      div.innerHTML = `
        <button class="control-btn zoom-in" onclick="window.zoomIn()">+</button>
        <button class="control-btn zoom-out" onclick="window.zoomOut()">-</button>
        <button class="control-btn home" onclick="window.goHome()">🏠</button>
        <button class="control-btn locate" onclick="window.locateMe()">📍</button>
      `
      return div
    }
  })
  new zoomControl({ position: 'topright' }).addTo(map)

  // 移除地图上的搜索控件，因为已经移到顶部了

  // 将函数绑定到window对象
  ;(window as any).zoomIn = () => map?.zoomIn()
  ;(window as any).zoomOut = () => map?.zoomOut()
  ;(window as any).goHome = () => {
    map?.setView([-37.8136, 144.9631], 15)
  }
  ;(window as any).locateMe = () => {
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition((position) => {
        const { latitude, longitude } = position.coords
        
        // 清除之前的搜索标记
        if (map) {
          map.eachLayer((layer) => {
            if (layer instanceof L.Marker && (layer as any).isSearchMarker) {
              map?.removeLayer(layer)
            }
          })
        }
        
        // 移动到用户位置
        map?.setView([latitude, longitude], 16)
        
        // 添加位置标记
        if (map) {
          const locationMarker = L.marker([latitude, longitude], {
            icon: L.divIcon({
              className: 'location-marker',
              html: '📍',
              iconSize: [30, 30],
              iconAnchor: [15, 30]
            })
          })
          
          // 标记为搜索标记
          ;(locationMarker as any).isSearchMarker = true
          
          // 添加弹出信息
          locationMarker.bindPopup(`
            <div style="text-align: center;">
              <h4 style="margin: 0 0 8px 0; color: #2c3e50;">📍 Your Location</h4>
              <p style="margin: 0; color: #6c757d;">Lat: ${latitude.toFixed(6)}</p>
              <p style="margin: 0; color: #6c757d;">Lng: ${longitude.toFixed(6)}</p>
            </div>
          `)
          
          locationMarker.addTo(map)
          
          // 自动打开弹出信息
          setTimeout(() => {
            locationMarker.openPopup()
          }, 500)
        }
      }, (error) => {
        console.error('Geolocation error:', error)
        // 如果定位失败，移动到墨尔本市中心
        map?.setView([-37.8136, 144.9631], 15)
      })
    } else {
      console.log('Geolocation not supported')
      // 如果不支持定位，移动到墨尔本市中心
      map?.setView([-37.8136, 144.9631], 15)
    }
  }
  ;(window as any).searchLocation = async () => {
    const input = document.getElementById('map-search-input') as HTMLInputElement
    if (input && input.value.trim()) {
      // 如果输入框有内容，执行真实的地理编码搜索
      const searchTerm = input.value.trim()
      console.log('Searching for:', searchTerm)
      
      // 清除之前的搜索标记
      if (map) {
        map.eachLayer((layer) => {
          if (layer instanceof L.Marker && (layer as any).isSearchMarker) {
            map?.removeLayer(layer)
          }
        })
      }
      
      try {
                 // 使用OpenStreetMap Nominatim API进行地理编码，强制使用英文
         const encodedQuery = encodeURIComponent(searchTerm + ', Melbourne, Australia')
         const response = await fetch(ENDPOINTS.nominatimSearch(encodedQuery, 1))
        
        if (!response.ok) {
          throw new Error('Geocoding API request failed')
        }
        
        const data = await response.json()
        
        if (data && data.length > 0) {
                     const result = data[0]
           const targetLat = parseFloat(result.lat)
           const targetLng = parseFloat(result.lon)
           // 获取英文地址名称，优先使用英文显示名称
           const locationName = result.name || result.display_name.split(',')[0] // 获取主要地址名称
          
          // 根据结果类型确定缩放级别
          let zoomLevel = 15
          if (result.type === 'city' || result.type === 'administrative') {
            zoomLevel = 12
          } else if (result.type === 'suburb' || result.type === 'neighbourhood') {
            zoomLevel = 14
          } else if (result.type === 'house' || result.type === 'building') {
            zoomLevel = 18
      }
      
      // 移动到目标位置
      map?.setView([targetLat, targetLng], zoomLevel)
      
      // 添加搜索标记
      if (map) {
        const searchMarker = L.marker([targetLat, targetLng], {
          icon: L.divIcon({
            className: 'search-marker',
            html: '🔍',
            iconSize: [30, 30],
            iconAnchor: [15, 30]
          })
        })
        
        // 标记为搜索标记
        ;(searchMarker as any).isSearchMarker = true
        
        // 添加弹出信息
        searchMarker.bindPopup(`
          <div style="text-align: center;">
            <h4 style="margin: 0 0 8px 0; color: #2c3e50;">📍 ${locationName}</h4>
            <p style="margin: 0; color: #6c757d;">Searched for: "${searchTerm}"</p>
                 <p style="margin: 4px 0 0 0; color: #6c757d; font-size: 0.8rem;">${result.display_name.replace(/[^\x00-\x7F]/g, '')}</p>
          </div>
        `)
        
        searchMarker.addTo(map)
        
        // 自动打开弹出信息
        setTimeout(() => {
          searchMarker.openPopup()
        }, 500)
      }
        } else {
          // 如果找不到位置，显示错误信息
          if (map) {
            const errorMarker = L.marker([-37.8136, 144.9631], {
              icon: L.divIcon({
                className: 'search-marker',
                html: '❌',
                iconSize: [30, 30],
                iconAnchor: [15, 30]
              })
            })
            
            ;(errorMarker as any).isSearchMarker = true
            
            errorMarker.bindPopup(`
              <div style="text-align: center;">
                <h4 style="margin: 0 0 8px 0; color: #dc3545;">❌ Location Not Found</h4>
                <p style="margin: 0; color: #6c757d;">Searched for: "${searchTerm}"</p>
                <p style="margin: 8px 0 0 0; color: #dc3545; font-size: 0.9rem;">Location not found. Showing Melbourne City Center.</p>
              </div>
            `)
            
            errorMarker.addTo(map)
            map.setView([-37.8136, 144.9631], 15)
            
            setTimeout(() => {
              errorMarker.openPopup()
            }, 500)
          }
        }
      } catch (error) {
        console.error('Geocoding error:', error)
        // 如果API调用失败，显示错误信息
        if (map) {
          const errorMarker = L.marker([-37.8136, 144.9631], {
            icon: L.divIcon({
              className: 'search-marker',
              html: '⚠️',
              iconSize: [30, 30],
              iconAnchor: [15, 30]
            })
          })
          
          ;(errorMarker as any).isSearchMarker = true
          
          errorMarker.bindPopup(`
            <div style="text-align: center;">
              <h4 style="margin: 0 0 8px 0; color: #ffc107;">⚠️ Search Error</h4>
              <p style="margin: 0; color: #6c757d;">Searched for: "${searchTerm}"</p>
              <p style="margin: 8px 0 0 0; color: #ffc107; font-size: 0.9rem;">Unable to search. Showing Melbourne City Center.</p>
            </div>
          `)
          
          errorMarker.addTo(map)
          map.setView([-37.8136, 144.9631], 15)
          
          setTimeout(() => {
            errorMarker.openPopup()
          }, 500)
        }
      }
    } else {
      // 如果输入框为空，获取当前位置
      if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition((position) => {
          const { latitude, longitude } = position.coords
          
          // 清除之前的搜索标记
          if (map) {
            map.eachLayer((layer) => {
              if (layer instanceof L.Marker && (layer as any).isSearchMarker) {
                map?.removeLayer(layer)
              }
            })
          }
          
          // 移动到用户位置 - 进一步增加缩放级别以显示更大视图
          map?.setView([latitude, longitude], 20)
          
          // 添加位置标记
          if (map) {
            const locationMarker = L.marker([latitude, longitude], {
              icon: L.divIcon({
                className: 'location-marker',
                html: '📍',
                iconSize: [40, 40],
                iconAnchor: [20, 40]
              })
            })
            
            // 标记为搜索标记
            ;(locationMarker as any).isSearchMarker = true
            
            // 添加弹出信息
            locationMarker.bindPopup(`
              <div style="text-align: center;">
                <h4 style="margin: 0 0 8px 0; color: #2c3e50;">📍 Your Current Location</h4>
                <p style="margin: 0; color: #6c757d;">Current Address</p>
                <p style="margin: 4px 0 0 0; color: #6c757d; font-size: 0.8rem;">${latitude.toFixed(6)}, ${longitude.toFixed(6)}</p>
              </div>
            `)
            
            locationMarker.addTo(map)
            
            // 自动打开弹出信息
            setTimeout(() => {
              locationMarker.openPopup()
            }, 500)
          }
        }, (error) => {
          console.error('Geolocation error:', error)
          // 如果定位失败，显示错误信息
          alert('Unable to get your current location. Please check your browser permissions.')
        })
      } else {
        console.log('Geolocation not supported')
        alert('Geolocation is not supported by your browser.')
      }
    }
  }
}

// 自动补全搜索建议 - 地点联想
const fetchSuggestions = async (query: string) => {
  if (!query.trim() || query.length < 1) {
    suggestions.value = []
    showSuggestions.value = false
    return
  }

  isSearching.value = true
  
  try {
    const searchQuery = query.trim().toLowerCase()
    
    // 构建搜索查询 - 使用通配符搜索所有以该字母开头的地点
    const searchQueries = [
      `${query}*, Melbourne, Victoria, Australia`,
      `${query}*, Victoria, Australia`,
      `${query}*, Australia`
    ]
    
    let allResults: any[] = []
    
    // 尝试多个搜索查询
    for (const queryStr of searchQueries) {
      const encodedQuery = encodeURIComponent(queryStr)
      const url = `${ENDPOINTS.nominatimSearch(encodedQuery, 100)}&countrycodes=au`
      
      try {
        const response = await fetch(url, {
          headers: {
            'User-Agent': 'GreenHaven-MapApp/1.0'
          }
        })
        
        if (response.ok) {
          const data = await response.json()
          allResults = allResults.concat(data)
        }
      } catch (err) {
        // 忽略错误，继续尝试其他查询
      }
    }
    
    if (allResults && allResults.length > 0) {
      // 去重处理
      const uniqueResults = allResults.filter((item, index, self) => 
        index === self.findIndex(t => t.place_id === item.place_id)
      )
      
      // 处理API返回的完整地理位置数据
      const processedSuggestions = uniqueResults.map((item: any) => ({
        display_name: item.display_name,
        lat: parseFloat(item.lat),
        lon: parseFloat(item.lon),
        type: item.type,
        importance: item.importance,
        place_id: item.place_id,
        osm_type: item.osm_type,
        osm_id: item.osm_id,
        address: item.address || {}
      }))
      
      // 按首字母匹配过滤 - 只显示以输入字母开头的地址
      const filteredSuggestions = processedSuggestions.filter((item: any) => {
        const displayName = item.display_name.toLowerCase()
        const addressParts = displayName.split(',')
        const firstPart = addressParts[0].trim()
        return firstPart.startsWith(searchQuery)
      })
      
      // 按重要性排序并限制结果数量
      const sortedSuggestions = filteredSuggestions
        .sort((a: any, b: any) => (b.importance || 0) - (a.importance || 0))
        .slice(0, 15)
      
      suggestions.value = sortedSuggestions
      showSuggestions.value = true
      selectedSuggestionIndex.value = -1
    } else {
      suggestions.value = []
      showSuggestions.value = false
    }
  } catch (error) {
    console.error('Error fetching suggestions:', error)
    suggestions.value = []
    showSuggestions.value = false
  } finally {
    isSearching.value = false
  }
}

// 使用 watch 监听搜索查询变化
let searchTimeout: number | null = null
watch(searchQuery, (newValue) => {
  if (searchTimeout) {
    clearTimeout(searchTimeout)
  }
  
  // 减少防抖延迟，使搜索更快速响应
  searchTimeout = window.setTimeout(() => {
    fetchSuggestions(newValue)
  }, 100) // 100ms 防抖延迟
})

// 防抖搜索建议
const handleSearchInput = () => {
  if (searchTimeout) {
    clearTimeout(searchTimeout)
  }
  
  searchTimeout = window.setTimeout(() => {
    fetchSuggestions(searchQuery.value)
  }, 100) // 100ms 防抖延迟
}

// 键盘导航处理
const handleKeyDown = (event: KeyboardEvent) => {
  if (!showSuggestions.value || suggestions.value.length === 0) {
    if (event.key === 'Enter') {
      handleMainSearch()
    }
    return
  }

  switch (event.key) {
    case 'ArrowDown':
      event.preventDefault()
      selectedSuggestionIndex.value = Math.min(
        selectedSuggestionIndex.value + 1,
        suggestions.value.length - 1
      )
      break
    case 'ArrowUp':
      event.preventDefault()
      selectedSuggestionIndex.value = Math.max(selectedSuggestionIndex.value - 1, -1)
      break
    case 'Enter':
      event.preventDefault()
      if (selectedSuggestionIndex.value >= 0) {
        selectSuggestion(suggestions.value[selectedSuggestionIndex.value])
      } else {
        handleMainSearch()
      }
      break
    case 'Escape':
      event.preventDefault()
      hideSuggestions()
      break
  }
}

// 选择建议
const selectSuggestion = (suggestion: any) => {
  // 使用完整的地理位置数据进行搜索
  searchQuery.value = suggestion.display_name.split(',')[0] // 使用主要地址名称
  hideSuggestions()
  
  // 直接使用建议中的坐标进行地图定位
  if (suggestion.lat && suggestion.lon) {
    const lat = suggestion.lat
    const lon = suggestion.lon
    
    // 清除之前的搜索标记
    if (map) {
      map.eachLayer((layer) => {
        if (layer instanceof L.Marker && (layer as any).isSearchMarker) {
          map?.removeLayer(layer)
        }
      })
    }
    
    // 移动到目标位置
    map?.setView([lat, lon], 18)
    
    // 添加搜索标记
    if (map) {
      const searchMarker = L.marker([lat, lon], {
        icon: L.divIcon({
          className: 'search-marker',
          html: '📍',
          iconSize: [40, 40],
          iconAnchor: [20, 40]
        })
      })
      
      // 标记为搜索标记
      ;(searchMarker as any).isSearchMarker = true
      
      // 添加弹出信息
      searchMarker.bindPopup(`
        <div style="text-align: center;">
          <h4 style="margin: 0 0 8px 0; color: #2c3e50;">📍 ${suggestion.display_name.split(',')[0]}</h4>
          <p style="margin: 0; color: #6c757d;">${suggestion.display_name}</p>
          <p style="margin: 4px 0 0 0; color: #6c757d; font-size: 0.8rem;">Type: ${suggestion.type || 'Location'}</p>
        </div>
      `)
      
      searchMarker.addTo(map)
      
      // 自动打开弹出信息
      setTimeout(() => {
        searchMarker.openPopup()
      }, 500)
    }
  } else {
    // 如果没有坐标，回退到普通搜索
    handleMainSearch()
  }
}

// 隐藏建议列表
const hideSuggestions = () => {
  showSuggestions.value = false
  selectedSuggestionIndex.value = -1
}

// 处理输入框获得焦点
const handleFocus = () => {
  if (searchQuery.value.length >= 1) {
    fetchSuggestions(searchQuery.value)
  }
}

// 处理输入框失去焦点
const handleBlur = () => {
  setTimeout(() => hideSuggestions(), 200)
}

// 处理地图滚轮事件，防止影响页面滚动
const handleMapWheel = (event: WheelEvent) => {
  if (map) {
    event.preventDefault()
    event.stopPropagation()
    
    // 将滚轮事件转换为地图缩放
    const delta = event.deltaY
    if (delta < 0) {
      // 向上滚动，放大
      map.zoomIn()
    } else {
      // 向下滚动，缩小
      map.zoomOut()
    }
  }
}

// 自定义缩放功能
const zoomIn = () => {
  if (map) {
    map.zoomIn()
  }
}

const zoomOut = () => {
  if (map) {
    map.zoomOut()
  }
}

// 获取建议标题
const getSuggestionTitle = (suggestion: any) => {
  const parts = suggestion.display_name.split(',')
  return parts[0].trim()
}

// 获取建议副标题
const getSuggestionSubtitle = (suggestion: any) => {
  const parts = suggestion.display_name.split(',')
  if (parts.length > 1) {
    // 显示更简洁的地址信息
    const relevantParts = parts.slice(1, 3).join(',').trim()
    return relevantParts
  }
  return suggestion.type || 'Location'
}

// 获取建议图标 - 统一使用📍图标
const getSuggestionIcon = (suggestion: any) => {
  return '📍'
}

// 主搜索功能
const handleMainSearch = async () => {
  if (searchQuery.value.trim()) {
    // 隐藏建议列表
    hideSuggestions()
    
    // 清除之前的搜索标记
    if (map) {
      map.eachLayer((layer) => {
        if (layer instanceof L.Marker && (layer as any).isSearchMarker) {
          map?.removeLayer(layer)
        }
      })
    }
    
    try {
      // 使用OpenStreetMap Nominatim API进行地理编码，强制使用英文
      const encodedQuery = encodeURIComponent(searchQuery.value + ', Melbourne, Australia')
      const response = await fetch(ENDPOINTS.nominatimSearch(encodedQuery, 1))
      
      if (!response.ok) {
        throw new Error('Geocoding API request failed')
      }
      
      const data = await response.json()
      
      if (data && data.length > 0) {
        const result = data[0]
        const targetLat = parseFloat(result.lat)
        const targetLng = parseFloat(result.lon)
        // 获取英文地址名称，优先使用英文显示名称
        const locationName = result.name || result.display_name.split(',')[0] // 获取主要地址名称
        
        // 根据结果类型确定缩放级别 - 进一步增加缩放级别以显示更大视图
        let zoomLevel = 20
        if (result.type === 'city' || result.type === 'administrative') {
          zoomLevel = 17
        } else if (result.type === 'suburb' || result.type === 'neighbourhood') {
          zoomLevel = 19
        } else if (result.type === 'house' || result.type === 'building') {
          zoomLevel = 21
        }
        
        // 移动到目标位置
        map?.setView([targetLat, targetLng], zoomLevel)
        
        // 添加搜索标记
        if (map) {
          const searchMarker = L.marker([targetLat, targetLng], {
            icon: L.divIcon({
              className: 'search-marker',
              html: '📍',
              iconSize: [40, 40],
              iconAnchor: [20, 40]
            })
          })
          
          // 标记为搜索标记
          ;(searchMarker as any).isSearchMarker = true
          
          // 添加弹出信息
          searchMarker.bindPopup(`
            <div style="text-align: center;">
              <h4 style="margin: 0 0 8px 0; color: #2c3e50;">📍 ${locationName}</h4>
              <p style="margin: 0; color: #6c757d;">Searched for: "${searchQuery.value}"</p>
              <p style="margin: 4px 0 0 0; color: #6c757d; font-size: 0.8rem;">${result.display_name.replace(/[^\x00-\x7F]/g, '')}</p>
            </div>
          `)
          
          searchMarker.addTo(map)
          
          // 自动打开弹出信息
          setTimeout(() => {
            searchMarker.openPopup()
          }, 500)
        }
      } else {
        // 如果找不到位置，显示错误信息
        if (map) {
          const errorMarker = L.marker([-37.8136, 144.9631], {
            icon: L.divIcon({
              className: 'search-marker',
              html: '❌',
              iconSize: [30, 30],
              iconAnchor: [15, 30]
            })
          })
          
          ;(errorMarker as any).isSearchMarker = true
          
          errorMarker.bindPopup(`
            <div style="text-align: center;">
              <h4 style="margin: 0 0 8px 0; color: #dc3545;">❌ Location Not Found</h4>
              <p style="margin: 0; color: #6c757d;">Searched for: "${searchQuery.value}"</p>
              <p style="margin: 8px 0 0 0; color: #dc3545; font-size: 0.9rem;">Location not found. Showing Melbourne City Center.</p>
            </div>
          `)
          
          errorMarker.addTo(map)
          map.setView([-37.8136, 144.9631], 15)
          
          setTimeout(() => {
            errorMarker.openPopup()
          }, 500)
        }
      }
    } catch (error) {
      console.error('Geocoding error:', error)
      // 如果API调用失败，显示错误信息
      if (map) {
        const errorMarker = L.marker([-37.8136, 144.9631], {
          icon: L.divIcon({
            className: 'search-marker',
            html: '⚠️',
            iconSize: [30, 30],
            iconAnchor: [15, 30]
          })
        })
        
        ;(errorMarker as any).isSearchMarker = true
        
        errorMarker.bindPopup(`
          <div style="text-align: center;">
            <h4 style="margin: 0 0 8px 0; color: #ffc107;">⚠️ Search Error</h4>
            <p style="margin: 0; color: #6c757d;">Searched for: "${searchQuery.value}"</p>
            <p style="margin: 8px 0 0 0; color: #ffc107; font-size: 0.9rem;">Unable to search. Showing Melbourne City Center.</p>
          </div>
        `)
        
        errorMarker.addTo(map)
        map.setView([-37.8136, 144.9631], 15)
        
        setTimeout(() => {
          errorMarker.openPopup()
        }, 500)
      }
    }
  }
}

// 导航到Types of Greening页面
const navigateToTypesGreening = () => {
  router.push('/types-greening')
}

function navigateToGreenSolutions() {
  // rooftop ID
  console.log("leftDetail:", leftDetail.value);

  // intensive or extensive
  const isExt = selectedFilter.value === 'Green rooftop extensive';

  const exRoofId = (leftDetail.value?.in_roof_id || leftDetail.value?.ex_roof_id) ?? null;
  if (!exRoofId) {
    console.warn("No rooftop id found, cannot navigate");
    return;
  }


  router.push({
    path: '/green-simulator/customizable',
    query: {
      exRoofId: exRoofId,
      isExt: String(isExt) // 转成字符串传递
    }
  });
}

// 获取当前位置功能
const handleGetLocation = async () => {
  if (navigator.geolocation) {
    navigator.geolocation.getCurrentPosition(async (position) => {
      const { latitude, longitude } = position.coords
      
      // 清除之前的搜索标记
      if (map) {
        map.eachLayer((layer) => {
          if (layer instanceof L.Marker && (layer as any).isSearchMarker) {
            map?.removeLayer(layer)
          }
        })
      }
      
      // 移动到用户位置
      map?.setView([latitude, longitude], 19)
      
      // 使用反向地理编码获取地址
      try {
        const response = await fetch(ENDPOINTS.nominatimReverse(latitude, longitude))
        const data = await response.json()
        
        let addressText = 'Current Location'
        if (data && data.display_name) {
          // 提取主要地址信息（前几个部分）
          const addressParts = data.display_name.split(',')
          addressText = addressParts.slice(0, 3).join(', ') // 只显示前3个部分
        }
        
        // 添加位置标记
        if (map) {
          const locationMarker = L.marker([latitude, longitude], {
            icon: L.divIcon({
              className: 'location-marker',
              html: '📍',
              iconSize: [30, 30],
              iconAnchor: [15, 30]
            })
          })
          
          // 标记为搜索标记
          ;(locationMarker as any).isSearchMarker = true
          
          // 添加弹出信息
          locationMarker.bindPopup(`
            <div style="text-align: center;">
              <h4 style="margin: 0 0 8px 0; color: #2c3e50;">📍 Your Current Location</h4>
              <p style="margin: 0; color: #6c757d;">${addressText}</p>
              <p style="margin: 4px 0 0 0; color: #6c757d; font-size: 0.8rem;">${latitude.toFixed(6)}, ${longitude.toFixed(6)}</p>
            </div>
          `)
          
          locationMarker.addTo(map)
          
          // 自动打开弹出信息
          setTimeout(() => {
            locationMarker.openPopup()
          }, 500)
        }
      } catch (error) {
        console.error('Reverse geocoding error:', error)
        // 如果反向地理编码失败，使用默认显示
        if (map) {
          const locationMarker = L.marker([latitude, longitude], {
            icon: L.divIcon({
              className: 'location-marker',
              html: '📍',
              iconSize: [30, 30],
              iconAnchor: [15, 30]
            })
          })
          
          ;(locationMarker as any).isSearchMarker = true
          
          locationMarker.bindPopup(`
            <div style="text-align: center;">
              <h4 style="margin: 0 0 8px 0; color: #2c3e50;">📍 Your Current Location</h4>
              <p style="margin: 0; color: #6c757d;">Current Address</p>
              <p style="margin: 4px 0 0 0; color: #6c757d; font-size: 0.8rem;">${latitude.toFixed(6)}, ${longitude.toFixed(6)}</p>
            </div>
          `)
          
          locationMarker.addTo(map)
          
          setTimeout(() => {
            locationMarker.openPopup()
          }, 500)
        }
      }
    }, (error) => {
      console.error('Geolocation error:', error)
      alert('Unable to get your current location. Please check your browser permissions.')
    })
  } else {
    console.log('Geolocation not supported')
    alert('Geolocation is not supported by your browser.')
  }
}

// 搜索功能
const handleSearch = () => {
  if (searchQuery.value.trim()) {
    console.log('Searching for:', searchQuery.value)
    // 模拟搜索 - 移动到墨尔本市中心
    if (map) {
      map.setView([-37.8136, 144.9631], 15)
    }
  }
}

// 更新地图
// 更新地图
const updateMap = async () => {
  // 清除之前的图层
  if (map) {
    map.eachLayer((layer) => {
      if (layer instanceof L.CircleMarker) map?.removeLayer(layer)
    })
  }
  
  // 获取屋顶数据
  await fetchRooftopsIfNeeded()
}

// 组件挂载时初始化
onMounted(async () => {
  await nextTick()
  initMap()
  await fetchRooftopsIfNeeded()
})

// 组件卸载时清理
onUnmounted(() => {
  if (map) {
    map.remove()
    map = null
  }
})
</script>

<template>
    <!-- Hero Section -->
    <section class="hero">
      <div class="hero-background">
        <div class="hero-pattern"></div>
        <div class="hero-overlay"></div>
      </div>
      
      <div class="hero-content">
        <p class="hero-description">
          Explore rooftop infrastructure across Melbourne with our interactive mapping tool. Discover green roofs, solar installations, and sustainable building solutions.
        </p>
        <h3><span class="highlight">Reminder:</span>this interactive map only works for Melbourne CBD, sorry for the inconvenience</h3>
      </div>
    </section>

    <!-- Filter Buttons and Search -->
    <div class="filter-section">
      <div class="filter-container">
      <div class="filter-buttons">
        <button 
          v-for="option in filterOptions" 
          :key="option"
          :class="['filter-btn', { active: selectedFilter === option }]"
          :title="option === 'Green rooftop intensive' 
            ? 'Thicker soil layer, suitable for diverse plants, shrubs, or small trees.' 
            : 'Thinner soil layer, usually planted with drought-resistant herbs, low maintenance, and focused on insulation.'"
          @click="selectedFilter = option; updateMap()"
        >
          {{ option }}
        </button>
        </div>
        
        <!-- Search and Location Controls -->
        <div class="search-location-controls">
          <div class="search-box">
            <div class="search-input-container">
              <input 
                type="text" 
                placeholder="Search location..." 
                class="search-input" 
                id="main-search-input"
                v-model="searchQuery"
                @input="handleSearchInput"
                @keydown="handleKeyDown"
                @blur="handleBlur"
                @focus="handleFocus"
              >
              <!-- 自动补全建议列表 -->
              <div v-if="showSuggestions && suggestions.length > 0" class="suggestions-dropdown">
                <div 
                  v-for="(suggestion, index) in suggestions" 
                  :key="index"
                  class="suggestion-item"
                  :class="{ 'selected': index === selectedSuggestionIndex }"
                  @mousedown="selectSuggestion(suggestion)"
                  @mouseenter="selectedSuggestionIndex = index"
                >
                  <div class="suggestion-icon">{{ getSuggestionIcon(suggestion) }}</div>
                  <div class="suggestion-content">
                    <div class="suggestion-main">{{ getSuggestionTitle(suggestion) }}</div>
                    <div class="suggestion-detail">{{ getSuggestionSubtitle(suggestion) }}</div>
                  </div>
                </div>
              </div>
              <!-- 加载状态 -->
              <div v-if="isSearching" class="suggestions-loading">
                <div class="loading-spinner"></div>
                <span>Searching...</span>
              </div>
            </div>
            <button class="search-btn" @click="handleMainSearch">Search</button>
          </div>
          <button class="location-btn" @click="handleGetLocation" title="Get My Location">
            🎯
          </button>
        </div>
      </div>
    </div>
    

    <!-- Main Content -->
    <div class="main-content">
      <!-- Left Panel - Feature Details -->
      <div class="left-panel">
        <div class="image-container" v-if="!selectedFeature">
          <div class="feature-image">
            <div class="image-placeholder">
              <div class="image-icon">🌿</div>
              <div class="image-text">Rooftop Garden</div>
            </div>
          </div>
        </div>

        <!-- Rooftop details card -->
        <div v-if="selectedFeature && selectedFeature.kind === 'rooftop'" class="details-card">
          <h3 class="details-title">{{ selectedFeature.title }}</h3>
          <p class="details-sub"><b>Green rooftop Type:</b> {{ selectedFeature.type }}</p>
          <p class="details-sub"><b>Rating:</b> {{ selectedFeature.rating }}</p>
          <p class="details-sub"><b>Area:</b> {{ selectedFeature.areaText }}</p>

          <!-- backend detail states -->
          <p v-if="leftLoading" class="details-sub">Loading building details…</p>
          <p v-else-if="leftError" class="details-sub" style="color:#dc3545">{{ leftError }}</p>

          <template v-else-if="detailView">
            <p v-if="detailView.roofType" class="details-sub"><b>Roof type:</b> {{ detailView.roofType }}</p>
            <p v-if="detailView.footprintType" class="details-sub"><b>Footprint type:</b> {{ detailView.footprintType }}</p>

            <p v-if="detailView.shapeLength != null" class="details-sub"><b>Perimeter:</b> {{ formatNumber(detailView.shapeLength) }}</p>

            <p v-if="detailView.fpMinElev != null || detailView.fpMaxElev != null" class="details-sub">
              <b>Footprint elevation:</b>
              {{ detailView.fpMinElev != null ? formatNumber(detailView.fpMinElev) : '—' }}
              –
              {{ detailView.fpMaxElev != null ? formatNumber(detailView.fpMaxElev) : '—' }}
            </p>
            <p v-if="detailView.stMinElev != null || detailView.stMaxElev != null" class="details-sub">
              <b>Structure elevation:</b>
              {{ detailView.stMinElev != null ? formatNumber(detailView.stMinElev) : '—' }}
              –
              {{ detailView.stMaxElev != null ? formatNumber(detailView.stMaxElev) : '—' }}
            </p>
          </template>

          <button class="clear-btn" @click="selectedFeature = null; leftDetail = null; leftError = null">Clear selection</button>
          <button 
            class="green-btn" 
            @click="navigateToGreenSolutions"
          >
            Green solutions
          </button>
        </div>

        <div v-else-if="selectedFeature && selectedFeature.kind !== 'rooftop'" class="details-card">
          <h3 class="details-title">{{ selectedFeature.name }}</h3>
          <p class="details-sub">Constraint level: 
            <span :class="['badge', 'level', selectedFeature.level]">{{ selectedFeature.level }}</span>
          </p>
          <div class="details-meter">
            <div class="bar" :style="{ width: Math.round((selectedFeature.score || 0)*100) + '%'}"></div>
          </div>
          <button class="clear-btn" @click="selectedFeature = null">Clear selection</button>
          <p class="details-note">* Demo data for interaction. Connect to backend to show real parcel polygons.</p>
        </div>

        <div class="description">
          <p>
            This map displays rooftops across Melbourne that have been assessed for their potential to support <b>green rooftop gardening</b>.
          </p>
          
          <!-- Learn More Section -->
          <div class="learn-more-section">
            <button class="learn-more-btn" @click="navigateToTypesGreening">
              <div class="btn-icon">🏡</div>
              <div class="btn-text">Understand green rooftop types</div>
            </button>
          </div>
        </div>
      </div>

      <!-- Right Panel - Map -->
      <div class="map-panel">
        <div class="map-container">
          <!-- Map Area -->
          <div class="map-area" @wheel.prevent="handleMapWheel">
            <div ref="mapContainer" class="map-placeholder"></div>
            
            <!-- Custom Zoom Controls -->
            <div class="custom-zoom-controls">
              <button class="zoom-btn zoom-in" @click="zoomIn" title="Zoom In">+</button>
              <button class="zoom-btn zoom-out" @click="zoomOut" title="Zoom Out">−</button>
            </div>
          </div>

          <!-- Legend -->
          <div class="legend">

            <!-- Points legend (green rooftops) -->
            <div class="legend-group" >
              <div class="legend-group-title">Rooftop Potential Ratings<span v-if="legendSuffix">: {{ legendSuffix }}</span></div>
                <div class="legend-items">
                  <label v-for="(color, rating) in ratingColors" :key="rating" class="toggle-row rating-label">
                    <input type="checkbox" :value="rating" v-model="selectedRatings" @change="fetchRooftopsIfNeeded" class="rating-checkbox"/>
                    <span class="rating-text" :data-rating="rating">{{ rating }}</span>
                  </label>
                </div>

              <div class="legend-divider" style="border-top:1px solid #ccc;margin:8px 0;"></div>
              <label class="toggle-row" style="display:flex;align-items:center;">
                <input type="checkbox" v-model="showRooftops" @change="toggleShowRooftops" style="margin-right:6px"/>
                <span>Show rooftops</span>
              </label>
            </div>
          </div>

          <!-- Map Attribution -->
          <div class="map-attribution">
            <span>COM, Vicmap, Esri, HERE, Garmin, USGS, METI/NASA</span>
            <span>POWERED BY esri</span>
          </div>

        </div>
          </div>
        </div>
    </template>

<style scoped>
.explore-map {
  min-height: 100vh;
  background: white; /* 改为白色背景 */
}

/* Hero Section */
.hero {
  position: relative;
  height: 250px;
  overflow: hidden;
  margin-bottom: 1rem;
  background: #8E44AD; /* 使用更鲜艳的紫色 */
  display: flex;
  align-items: flex-end;
  justify-content: center;
}

.hero-background {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: #8E44AD; /* 使用更鲜艳的紫色 */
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
  background: rgba(0, 0, 0, 0.2); /* 减少遮罩透明度 */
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
  padding-bottom: 2rem;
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
  font-size: 1.1rem;
  line-height: 1.6;
  margin-bottom: 1.5rem;
  text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.6);
  margin-top: 0;
  color: white;
  font-weight: 400;
}

.hero-content h3 {
  font-size: 0.85rem;
  font-weight: 600;
  line-height: 1.4;
  margin: 0;
  margin-top: -0.5rem;
  text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.6);
  color: white;
}

.hero-content h3 .highlight {
  color: #FFD700;
  font-weight: 700;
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
  border: 2px solid #d0d0d0;
  border-radius: 50px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
  position: relative;
}

.search-input-container {
  position: relative;
  flex: 1;
}

.search-input {
  padding: 0.8rem 1.2rem;
  border: none;
  outline: none;
  font-size: 0.9rem;
  min-width: 250px;
  background: white;
  border-radius: 50px;
}

.search-input:focus {
  outline: none;
}

.search-input::placeholder {
  color: #999;
}

.search-btn {
  padding: 0.8rem 1.8rem;
  background: #4CAF50;
  color: white;
  border: none;
  border-radius: 50px;
  cursor: pointer;
  font-size: 0.9rem;
  font-weight: 600;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(76, 175, 80, 0.2);
}

.search-btn:hover {
  background: #45a049;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(76, 175, 80, 0.3);
}

.location-btn {
  width: 48px;
  height: 48px;
  background: #4CAF50;
  color: white;
  border: none;
  border-radius: 50%;
  cursor: pointer;
  font-size: 1.3rem;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(76, 175, 80, 0.2);
}

.location-btn:hover {
  background: #45a049;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(76, 175, 80, 0.3);
}

/* 自动补全建议列表样式 */
.suggestions-dropdown {
  position: absolute;
  top: 100%;
  left: 0;
  right: 0;
  background: white;
  border: 2px solid #007bff;
  border-top: none;
  border-radius: 0 0 8px 8px;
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
  border-top: 2px solid #007bff;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.filter-btn {
  background: white;
  border: 2px solid #d0d0d0;
  padding: 0.8rem 1.8rem;
  border-radius: 50px;
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  color: #555;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
  position: relative;
}

.filter-btn:hover {
  background: #4CAF50;
  color: white;
  border-color: #4CAF50;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(76, 175, 80, 0.3);
}

.filter-btn.active {
  background: #4CAF50;
  color: white;
  border-color: #4CAF50;
  box-shadow: 0 2px 8px rgba(76, 175, 80, 0.2);
}

/* Custom tooltip styling */
/* First button (intensive) - tooltip above */
.filter-btn:first-child[title]:hover::after {
  content: attr(title);
  position: absolute;
  bottom: 100%;
  left: 50%;
  transform: translateX(-50%);
  margin-bottom: 12px;
  padding: 1rem 1.5rem;
  background: linear-gradient(135deg, #4CAF50 0%, #45a049 100%);
  color: white;
  font-size: 0.85rem;
  font-weight: 500;
  border-radius: 12px;
  white-space: normal;
  width: 280px;
  text-align: center;
  line-height: 1.4;
  z-index: 9999 !important;
  box-shadow: 0 8px 25px rgba(76, 175, 80, 0.4);
  pointer-events: none;
  border: 1px solid rgba(255, 255, 255, 0.2);
  backdrop-filter: blur(10px);
  animation: tooltipFadeInUp 0.3s ease-out;
  hyphens: auto;
  word-break: break-word;
}

.filter-btn:first-child[title]:hover::before {
  content: '';
  position: absolute;
  bottom: 100%;
  left: 50%;
  transform: translateX(-50%);
  margin-bottom: 6px;
  border: 8px solid transparent;
  border-top-color: #4CAF50;
  z-index: 10000 !important;
  pointer-events: none;
  animation: tooltipFadeInUp 0.3s ease-out;
}

/* Second button (extensive) - tooltip on right */
.filter-btn:last-child[title]:hover::after {
  content: attr(title);
  position: absolute;
  top: 50%;
  right: -320px;
  transform: translateY(-50%);
  padding: 1rem 1.5rem;
  background: linear-gradient(135deg, #4CAF50 0%, #45a049 100%);
  color: white;
  font-size: 0.85rem;
  font-weight: 500;
  border-radius: 12px;
  white-space: normal;
  width: 280px;
  text-align: left;
  line-height: 1.4;
  z-index: 9999 !important;
  box-shadow: 0 8px 25px rgba(76, 175, 80, 0.4);
  pointer-events: none;
  border: 1px solid rgba(255, 255, 255, 0.2);
  backdrop-filter: blur(10px);
  animation: tooltipFadeInRight 0.3s ease-out;
  hyphens: auto;
  word-break: break-word;
}

.filter-btn:last-child[title]:hover::before {
  content: '';
  position: absolute;
  top: 50%;
  right: -308px;
  transform: translateY(-50%);
  border: 8px solid transparent;
  border-right-color: #4CAF50;
  z-index: 10000 !important;
  pointer-events: none;
  animation: tooltipFadeInRight 0.3s ease-out;
}

/* Animation for tooltip above */
@keyframes tooltipFadeInUp {
  from {
    opacity: 0;
    transform: translateX(-50%) translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateX(-50%) translateY(0);
  }
}

/* Animation for tooltip on right */
@keyframes tooltipFadeInRight {
  from {
    opacity: 0;
    transform: translateY(-50%) translateX(20px);
  }
  to {
    opacity: 1;
    transform: translateY(-50%) translateX(0);
  }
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

/* Fix Leaflet controls z-index to prevent overlapping with navigation */
.leaflet-control-zoom {
  z-index: 400 !important;
}

.leaflet-control-layers {
  z-index: 400 !important;
}

.leaflet-control-attribution {
  z-index: 400 !important;
}

.leaflet-popup {
  z-index: 401 !important;
}

.leaflet-popup-pane {
  z-index: 401 !important;
}

.leaflet-control-layers-expanded {
  z-index: 400 !important;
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
  z-index: 400;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.zoom-btn {
  width: 40px;
  height: 40px;
  background: white;
  border: 2px solid #007bff;
  border-radius: 6px;
  cursor: pointer;
  font-size: 1.2rem;
  font-weight: bold;
  color: #007bff;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(0, 123, 255, 0.2);
  user-select: none;
}

.zoom-btn:hover {
  background: #007bff;
  color: white;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 123, 255, 0.3);
}

.zoom-btn:active {
  transform: translateY(0);
  box-shadow: 0 2px 6px rgba(0, 123, 255, 0.2);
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
  top: 1rem;
  right: 1rem;
  background: rgba(255,255,255,0.95);
  padding: 0.75rem;
  border-radius: 8px;
  box-shadow: 0 2px 6px rgba(0,0,0,0.2);
  max-width: 200px;
  font-size: 14px;
  z-index: 400;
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
  background: #007bff;
  color: white;
  border: none;
  cursor: pointer;
  font-size: 0.9rem;
  transition: background 0.3s ease;
}

.custom-search-control .search-btn:hover {
  background: #0056b3;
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
    position: absolute;
    top: 0.5rem;
    right: 0.5rem;
    max-width: 180px;
    font-size: 12px;
  }
  
  .custom-zoom-controls {
    position: absolute;
    top: 0.5rem;
    left: 0.5rem;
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

/* Rating colors */
.rating-text[data-rating="Very Poor"] {
  background: linear-gradient(135deg, #ff6b6b, #ee5a52);
}

.rating-text[data-rating="Poor"] {
  background: linear-gradient(135deg, #ffa726, #ff9800);
}

.rating-text[data-rating="Moderate"] {
  background: linear-gradient(135deg, #ffeb3b, #fdd835);
  color: #333333;
}

.rating-text[data-rating="Good"] {
  background: linear-gradient(135deg, #66bb6a, #4caf50);
}

.rating-text[data-rating="Excellent"] {
  background: linear-gradient(135deg, #4caf50, #388e3c);
}
</style>
<style scoped>
/* "Green solutions" button style */
.green-btn {
  align-self: start;
  background: #28a745; /* Bootstrap green */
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
.details-meter {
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
</style>