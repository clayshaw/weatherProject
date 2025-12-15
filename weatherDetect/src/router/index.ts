import MainLayout from '@/layouts/MainLayout.vue'
import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '',
      redirect: '/dashboard'
    },
    {
      path: '/',
      component:MainLayout,

      children:[
        {
          path: '/dashboard',
          name: 'dashboard',
          component: () => import('../view/Dashboard.vue')
        }
      ]
    }
  ],
})

export default router
