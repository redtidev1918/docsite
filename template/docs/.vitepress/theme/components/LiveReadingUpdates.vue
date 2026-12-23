<!-- docsite: managed file — generic non-blocking page update notice -->
<script setup lang="ts">
import { useData, withBase } from 'vitepress'
import { computed, nextTick, onMounted, onUnmounted, ref } from 'vue'

type VersionManifest = {
  commit: string
  pages: Record<string, string>
  compareUrl?: string
}

const { page } = useData()
const currentPage = computed(() => (page.value.relativePath || '').replaceAll('\\\\', '/'))
const update = ref<VersionManifest | null>(null)
const currentPageChanged = ref(false)
const dismissed = ref(false)
let timer: ReturnType<typeof setInterval> | undefined
let baseline: VersionManifest | null = null

async function checkVersion() {
  try {
    const response = await fetch(`${withBase('/version.json')}?t=${Date.now()}`, { cache: 'no-store' })
    if (!response.ok) return
    const latest = await response.json() as VersionManifest
    if (!baseline) {
      baseline = latest
      return
    }
    if (latest.commit === baseline.commit) return
    currentPageChanged.value = latest.pages?.[currentPage.value] !== baseline.pages?.[currentPage.value]
    update.value = latest
  } catch {
    // Offline and transient failures must not interrupt reading.
  }
}

function refreshSafely() {
  const state = { path: location.pathname, hash: location.hash, scrollY: window.scrollY }
  try { sessionStorage.setItem('docsite-reading-position', JSON.stringify(state)) } catch {}
  location.reload()
}

onMounted(async () => {
  try {
    const raw = sessionStorage.getItem('docsite-reading-position')
    if (raw) {
      const state = JSON.parse(raw) as { path: string; hash: string; scrollY: number }
      if (state.path === location.pathname) {
        await nextTick()
        requestAnimationFrame(() => {
          if (state.hash && document.getElementById(decodeURIComponent(state.hash.slice(1)))) {
            location.hash = state.hash
          } else {
            window.scrollTo({ top: state.scrollY, behavior: 'instant' })
          }
          sessionStorage.removeItem('docsite-reading-position')
        })
      }
    }
  } catch {}
  await checkVersion()
  timer = setInterval(checkVersion, 60_000)
})

onUnmounted(() => { if (timer) clearInterval(timer) })
</script>

<template>
  <Transition name="docsite-update">
    <aside v-if="update && !dismissed" class="docsite-update" role="status" aria-live="polite">
      <div class="docsite-update__heading">
        <span class="docsite-update__dot" />
        <strong>{{ currentPageChanged ? '当前页面已更新' : '文档站有新内容' }}</strong>
        <button class="docsite-update__close" aria-label="关闭提示" @click="dismissed = true">×</button>
      </div>
      <p>{{ currentPageChanged
        ? '你正在阅读的页面已经更新。可以查看提交记录，再决定何时切换。'
        : '其他页面已有更新，当前页面内容没有变化。' }}</p>
      <div class="docsite-update__actions">
        <a v-if="update.compareUrl" :href="update.compareUrl" target="_blank" rel="noopener">查看更新记录 ↗</a>
        <button v-if="currentPageChanged" @click="refreshSafely">更新并继续阅读</button>
        <button v-else class="docsite-update__quiet" @click="dismissed = true">知道了</button>
      </div>
    </aside>
  </Transition>
</template>

<style scoped>
.docsite-update {
  position: fixed; z-index: 100; right: 24px; bottom: 24px; width: min(380px, calc(100vw - 32px));
  padding: 16px; border: 1px solid var(--vp-c-divider); border-radius: 14px;
  background: var(--vp-c-bg); color: var(--vp-c-text-1); box-shadow: 0 8px 32px #0002;
}
.docsite-update__heading { display: flex; align-items: center; gap: 9px; }
.docsite-update__dot { width: 8px; height: 8px; border-radius: 50%; background: var(--vp-c-brand-1); }
.docsite-update__close { margin-left: auto; border: 0; background: transparent; color: var(--vp-c-text-2); font-size: 20px; cursor: pointer; }
.docsite-update p { margin: 9px 0 13px; color: var(--vp-c-text-2); font-size: 13px; line-height: 1.6; }
.docsite-update__actions { display: flex; align-items: center; justify-content: space-between; gap: 12px; font-size: 13px; }
.docsite-update__actions a { color: var(--vp-c-brand-1); text-decoration: none; }
.docsite-update__actions button { border: 0; border-radius: 7px; padding: 7px 11px; background: var(--vp-c-brand-1); color: white; cursor: pointer; }
.docsite-update__actions .docsite-update__quiet { background: var(--vp-c-bg-soft); color: var(--vp-c-text-1); }
.docsite-update-enter-active, .docsite-update-leave-active { transition: opacity .2s, transform .2s; }
.docsite-update-enter-from, .docsite-update-leave-to { opacity: 0; transform: translateY(8px); }
@media (max-width: 640px) { .docsite-update { right: 12px; bottom: 12px; width: calc(100vw - 24px); } }
</style>
