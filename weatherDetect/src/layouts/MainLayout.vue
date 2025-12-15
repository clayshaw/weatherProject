<script setup lang="ts">
import {RouterView} from 'vue-router'
import Navbar from '@/components/NavbarUI.vue'


</script>

<template>
  <div class="flex h-screen bg-background">

    <div class="flex-1 flex flex-col overflow-hidden">
      <Navbar />

      <main class="flex-1 overflow-auto">
        <div class="p-4 md:p-4 via-green-50 to-blue-100 bg-linear-to-tr min-h-full">
          <RouterView />
        </div>
        
      </main>
    </div>
  </div>
</template>
