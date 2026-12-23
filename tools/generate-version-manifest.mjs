#!/usr/bin/env node
// Generate a generic per-page content manifest for non-blocking reader update notices.
import { createHash } from 'node:crypto'
import { execFileSync } from 'node:child_process'
import { readdirSync, readFileSync, mkdirSync, writeFileSync } from 'node:fs'
import { dirname, join, relative, resolve, sep } from 'node:path'

const root = process.cwd()
const docsRoot = resolve(root, 'docs')
const publicRoot = resolve(docsRoot, 'public')
const pages = {}

function collect(directory) {
  for (const entry of readdirSync(directory, { withFileTypes: true })) {
    if (entry.name === '.vitepress' || entry.name === 'public' || entry.name === 'node_modules') continue
    const absolute = join(directory, entry.name)
    if (entry.isDirectory()) collect(absolute)
    else if (entry.isFile() && entry.name.toLowerCase().endsWith('.md') && entry.name !== '_sidebar.md') {
      const key = relative(docsRoot, absolute).split(sep).join('/')
      pages[key] = createHash('sha256').update(readFileSync(absolute)).digest('hex')
    }
  }
}

let commit = process.env.GITHUB_SHA || ''
try {
  if (!commit) commit = execFileSync('git', ['rev-parse', 'HEAD'], { cwd: root, encoding: 'utf8' }).trim()
} catch {
  commit = `local-${Date.now()}`
}

let repository = process.env.GITHUB_REPOSITORY || ''
if (!repository) {
  try {
    const remote = execFileSync('git', ['remote', 'get-url', 'origin'], { cwd: root, encoding: 'utf8' }).trim()
    const match = remote.match(/github\.com[:/]([^/]+)\/([^/]+?)(?:\.git)?$/)
    if (match) repository = `${match[1]}/${match[2]}`
  } catch {}
}

collect(docsRoot)
mkdirSync(publicRoot, { recursive: true })
const manifest = {
  commit,
  generatedAt: new Date().toISOString(),
  pages,
  compareUrl: repository && !commit.startsWith('local-')
    ? `https://github.com/${repository}/commit/${commit}`
    : '',
}
writeFileSync(join(publicRoot, 'version.json'), JSON.stringify(manifest, null, 2) + '\\n', 'utf8')
console.log(`[docsite] version manifest: ${Object.keys(pages).length} Markdown pages, commit ${commit}`)
