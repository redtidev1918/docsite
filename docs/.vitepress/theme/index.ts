// docsite: managed file — default VitePress theme
import { h } from 'vue'
import type { Theme } from 'vitepress'
import DefaultTheme from 'vitepress/theme'
import SidebarFollow from './SidebarFollow.vue'
import OutlineFollow from './OutlineFollow.vue'
import LiveReadingUpdates from './components/LiveReadingUpdates.vue'

export default {
  extends: DefaultTheme,
  Layout: () => h(DefaultTheme.Layout, null, {
    'sidebar-nav-after': () => h(SidebarFollow),
    'aside-outline-after': () => h(OutlineFollow),
    'layout-bottom': () => h(LiveReadingUpdates),
  }),
} satisfies Theme
