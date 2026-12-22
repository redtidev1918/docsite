<!-- docsite: managed file — VitePress default-theme sidebar follow -->
<script setup lang="ts">
import { useData } from 'vitepress'
import { onMounted, onUnmounted, ref, watch } from 'vue'

const marker = ref<HTMLElement>()
const { page } = useData()
let frame: number | undefined

function revealActivePage() {
  if (frame !== undefined) cancelAnimationFrame(frame)
  frame = requestAnimationFrame(() => {
    frame = undefined
    const sidebar = marker.value?.closest<HTMLElement>('.VPSidebar')
    const item = sidebar?.querySelector<HTMLElement>(
      '.VPSidebarItem.is-active > .item > a.link'
    )
    if (!sidebar || !item || !item.getClientRects().length) return

    const bounds = sidebar.getBoundingClientRect()
    const row = item.getBoundingClientRect()
    const desktop = matchMedia('(min-width: 960px)').matches
    const navHeight = desktop
      ? parseFloat(getComputedStyle(sidebar).getPropertyValue('--vp-nav-height')) || 0
      : 0
    const top = bounds.top + navHeight + 8
    const bottom = bounds.bottom - 8
    // Scroll only the sidebar, not the page or its fragment target.
    if (row.top < top) sidebar.scrollTop += row.top - top
    else if (row.bottom > bottom) sidebar.scrollTop += row.bottom - bottom
  })
}

onMounted(revealActivePage)
watch(() => page.value.relativePath, revealActivePage, { flush: 'post' })
onUnmounted(() => {
  if (frame !== undefined) cancelAnimationFrame(frame)
})
</script>

<template><span ref="marker" hidden></span></template>
