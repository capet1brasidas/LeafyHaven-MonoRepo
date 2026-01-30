import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  scrollBehavior(to, from, savedPosition) {
    // 如果有保存的位置（浏览器前进/后退），则恢复到该位置
    if (savedPosition) {
      return savedPosition
    }
    // 否则滚动到页面顶部
    return { top: 0 }
  },
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },
    {
      path: '/explore/green-rooftop',
      name: 'green-rooftop-suitability',
      component: () => import('../views/GreenRooftopSuitabilityView.vue'),
    },
    {
      path: '/explore/heat-island',
      name: 'heat-island',
      component: () => import('../views/HeatIslandView.vue'),
    },
    {
      path: '/myths-facts',
      name: 'myths-facts',
      component: () => import('../views/MythsFactsView.vue'),
    },
    {
      path: '/types-greening',
      name: 'types-greening',
      component: () => import('../views/TypesGreeningView.vue'),
    },
    {
      path: '/global-inspirations',
      name: 'global-inspirations',
      component: () => import('../views/GlobalInspirationsView.vue'),
    },
    {
      path: '/games',
      name: 'games',
      component: () => import('../views/GamesView.vue'),
    },
    {
      path: '/green-simulator/static',
      name: 'green-simulator-static',
      component: () => import('../views/GreenSimulatorView.vue'),
    },
    {
      path: '/green-simulator/customizable',
      name: 'green-simulator-customizable',
      component: () => import('../views/GreenSimulatorCustomView.vue'),
    },
    {
      path: '/green-simulator/grow-my-roof',
      name: 'grow-my-roof',
      component: () => import('../views/GrowMyRoofView.vue'),
    },
    {
      path: '/resources',
      name: 'resources',
      component: () => import('../views/ResourcesView.vue'),
    },
    {
      path: '/sitemap',
      name: 'sitemap',
      component: () => import('../views/SitemapView.vue'),
    },
    {
      path: '/about',
      name: 'about',
      // route level code-splitting
      // this generates a separate chunk (About.[hash].js) for this route
      // which is lazy-loaded when the route is visited.
      component: () => import('../views/AboutView.vue'),
    },
  ],
})

export default router
