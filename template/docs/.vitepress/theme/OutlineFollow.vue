<!-- docsite: managed file — VitePress default-theme outline follow -->
<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue'

const marker = ref<HTMLElement>()
let outline: HTMLElement | undefined
let pane: HTMLElement | null | undefined
let observer: MutationObserver | undefined
let frame: number | undefined
let lastActive: HTMLAnchorElement | null = null
let force = false

function revealActiveHeading() {
  frame = undefined
  const item = outline?.querySelector<HTMLAnchorElement>('a.outline-link.active') ?? null
  const changed = item !== lastActive
  lastActive = item
  const mustRecheck = force
  force = false
  if (!pane || !item || (!changed && !mustRecheck) || !pane.clientHeight || !item.getClientRects().length) return

  const bounds = pane.getBoundingClientRect()
  const row = item.getBoundingClientRect()
  const nav = document.querySelector<HTMLElement>('.VPNavBar')
  const top = Math.max(bounds.top, nav?.getBoundingClientRect().bottom ?? bounds.top) + 8
  const curtain = pane.parentElement?.querySelector<HTMLElement>('.aside-curtain')
  const bottom = Math.min(bounds.bottom - 8, curtain?.getBoundingClientRect().top ?? bounds.bottom)
  if (bottom <= top) return

  // Do not use scrollIntoView: it can move the document, not just the outline.
  if (row.top < top) pane.scrollTop += row.top - top
  else if (row.bottom > bottom) pane.scrollTop += row.bottom - bottom
}

function schedule() {
  if (frame === undefined) frame = requestAnimationFrame(revealActiveHeading)
}

function recheckOnResize() {
  force = true
  schedule()
}

onMounted(() => {
  pane = marker.value?.closest<HTMLElement>('.aside-container')
  outline = pane?.querySelector<HTMLElement>('.VPDocAsideOutline') ?? undefined
  if (!outline || !pane) return

  // VitePress owns highlighting. Only reveal the link it already selected.
  observer = new MutationObserver(schedule)
  observer.observe(outline, {
    attributes: true,
    attributeFilter: ['class', 'href'],
    childList: true,
    subtree: true,
  })
  window.addEventListener('resize', recheckOnResize)
  schedule()
})

onUnmounted(() => {
  observer?.disconnect()
  window.removeEventListener('resize', recheckOnResize)
  if (frame !== undefined) cancelAnimationFrame(frame)
})
</script>

<template><span ref="marker" hidden /></template>
