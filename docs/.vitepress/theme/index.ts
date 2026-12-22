// docsite: managed file — default VitePress theme
import { h } from 'vue'
import type { Theme } from 'vitepress'
import DefaultTheme from 'vitepress/theme'
import SidebarFollow from './SidebarFollow.vue'

export default {
  extends: DefaultTheme,
  Layout: () => h(DefaultTheme.Layout, null, {
    'sidebar-nav-after': () => h(SidebarFollow),
  }),
} satisfies Theme
