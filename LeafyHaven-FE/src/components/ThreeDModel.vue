<!-- src/components/ModelGLB.vue -->
<script setup lang="ts">
import { useGLTF } from '@tresjs/cientos'

// 顶层 await 现在发生在子组件里
const { scene } = await useGLTF('/PSFS.glb', { draco: true })
scene.position.set(0, 0, 0)
scene.scale.set(0.01, 0.01, 0.01)
</script>

<template>
  <primitive :object="scene" />
</template>