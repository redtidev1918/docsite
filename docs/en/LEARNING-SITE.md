# Write a technical learning site

**语言 / Language:** [中文](/LEARNING-SITE.md) · English

A technical learning site serves readers who need to learn a concept in order and readers who need to look up a term, an implementation, or a failure. Decide what the reader should be able to explain before designing the pages and navigation.

## Writing guide

1. **Start with an observable result.** For example, a file upload stops when the connection drops and resumes at the same point after reconnection. Describe the action and outcome, then explain how the client looks up the number of bytes the server received.
2. **Explain one mechanism per chapter.** Identify the entry point, inputs, conditions, state changes, and result. Include a case that changes the outcome, such as a missing upload session. Define terms where readers first need them.
3. **Keep evidence next to each claim.** Link to the file and line range at a fixed revision. For a test result, record the version, environment, steps, and observation. Label conclusions inferred from source separately from observed results. Describe what sample code simplifies.
4. **Make the prose stand on its own.** Use disclosure blocks for questions, answers, or long code examples. Add an interactive component when readers can learn by changing a condition and predicting the outcome. Explain the same mechanism in the prose.
5. **Give readers context they can use with AI.** Offer a prompt that states what the reader knows, what result they want explained, and which references they can share. Keep the key branches, counterexamples, and evidence in the chapter. Have the author verify the source and conclusions before publication.

For natural Chinese technical prose, use [plain-chinese-docs](https://github.com/redtidev1918/docsite/tree/main/skills/plain-chinese-docs). For source-grounded architecture, class, sequence and state diagrams, use [source-diagrams](https://github.com/redtidev1918/docsite/tree/main/skills/source-diagrams); verify implementations and revisions before drawing relationships.

## Navigation example

Use the homepage to identify the audience and point to the first chapter and reference section. The sidebar links to standalone pages. The page outline handles headings within a chapter. Keep chapter numbers in the reading sequence and organize the reference section around the terms readers look up.

This example is for `docs/en/_sidebar.md`. Replace the paths with pages that exist in your repository.

```markdown
- Get started
  - [Overview](/en/)
  - [Reading path](/en/learning/start.md)
- Read in order
  - [1. How an upload starts](/en/learning/upload.md)
  - [2. How a client resumes an upload](/en/learning/resume.md)
- Reference
  - [Glossary](/en/reference/glossary.md)
  - [Troubleshooting](/en/reference/troubleshooting.md)
```

Keep Chinese navigation in `docs/_sidebar.md` with paths for that locale. If the reference section grows, use the site's theme to collapse reference groups where supported. Keep the reading sequence easy to find. After editing a sidebar source, run the docsite CLI commands `update` and `navcheck .` from the site repository root. See [Navigation rules](/en/NAVIGATION.md).

## Publish an isolated site from a mixed or private repository

A public reading site does not require a public source repository. Keep the full local reading site separate from public output; publish only approved chapters and dependencies.

1. **Define the publication allowlist.** List pages, interactive components, their data, images and required theme resources. Do not copy the entire docs tree, public directory or existing configuration. Build hooks, development middleware, search indexes and theme imports can expose internal files.
2. **Build in isolation.** Copy the allowlist to a fresh staging directory, generate a dedicated configuration, and remove or rewrite links to excluded material in the staged copy (plain text is acceptable). Preserve the original Markdown. Remove private source, edit and internal-document links; retain only approved references.
3. **Inspect the real output.** Build from the lockfile, then audit HTML, JS, CSS, JSON, SVG and other text assets in the exact deployment directory. Review allowed binary assets too. Define expected pages and allowed file extensions independently of the current build. Disable source maps and exclude credentials, contact details, local paths, internal directories and private media. Hiding a page from navigation is not access control.
4. **Fail closed.** Put build and audit in the same release command. Keep existing GitHub Pages deployments when appropriate. For a public site backed by a private repository, Cloudflare Workers Static Assets with Git integration is an alternative: grant access only to the intended repo, select the production branch and disable unwanted public previews. Match VitePress base to the target root or Pages subpath. Verify the homepage, representative chapter, search and excluded routes after deployment; exercise a normal production-branch update as well. Consult current official platform documentation and the project's existing CLI for exact settings.

The optional, standard-library Python [verify_public_dist.py](https://github.com/redtidev1918/docsite/blob/main/skills/docsite-publish/scripts/verify_public_dist.py) checks a built directory. Copy and adapt the [example policy](https://github.com/redtidev1918/docsite/blob/main/skills/docsite-publish/assets/public-policy.example.json) to your actual expected HTML pages; `files` lists optional exact files and `assets` allows suffixes under specific directories:

```bash
python3 /path/to/docsite/skills/docsite-publish/scripts/verify_public_dist.py build/public/dist --policy public-policy.json
```

Use `--deny-file` with a UTF-8 file outside the output containing one forbidden literal per line. Do not commit real names, email addresses or internal repository paths to a public template or print them in CI logs; materialize the file from secrets in CI if needed. Default output reports categories without matched values or filenames; `--show-paths` is for local diagnosis only. The gate checks the output allowlist and selected privacy patterns. It does not inspect binary contents or cover every encoding and does not replace checks of links, anchors, interactions or manual privacy review. Existing docsite builds are unchanged.

## Keep maintenance proportional

- Batch related fixes. Prioritize prerequisites used before they are taught, undefined terms, unmet cross-chapter promises and examples with incorrect preconditions. Build, check links/navigation and audit once after a batch; focus browser regressions on changed UI or interactions instead of freezing every chapter repeatedly.
- Separate technical correctness, teaching continuity and actual learner outcomes. A successful build only demonstrates engineering checks. Without real readers independently completing a transfer task, do not mark learning effectiveness verified.
- Maintain after publication: read, fix and push. Run the same gate on production branch updates. Do not add release ceremonies, repeated approvals or planning documents for ordinary Markdown edits.

See the reusable [docsite-publish skill](https://github.com/redtidev1918/docsite/tree/main/skills/docsite-publish) for agent workflows.

## VitePress compatibility: sidebar scrollbar and long site titles

A long title can overlap the sidebar scrollbar or navigation when the default sidebar is narrow. Reproduce the issue on the installed theme and browser before applying a fix: values that work for one site are not a global theme standard. A real publication using VitePress 1.6.4 used this local adjustment (the original width was about 272px):

```css
:root {
  --vp-sidebar-width: 296px;
}

@media (min-width: 960px) {
  .VPNavBarTitle.has-sidebar .title {
    font-size: 14px;
    letter-spacing: -0.01em;
    white-space: nowrap;
  }

  .VPSidebar {
    scrollbar-width: thin;
  }
}
```

Treat these values as a starting point, not a universal recommendation. If a title still does not fit, allow suitable wrapping or use a shorter title instead of hiding scrollbar access or overlaying content with absolute positioning. Selectors, variables and the 960px breakpoint depend on the default theme version; recheck after upgrades. Apply CSS in an author-owned theme extension or an isolated build's CSS source, not the minified dist output or a compulsory downstream template.

Recheck title, sidebar, page outline and scroll behavior at desktop, around 1024px and a narrow 390px viewport. Check light/dark modes, keyboard navigation and mobile sidebar toggling. Do not claim a breakpoint was verified without actually testing it. The docsite default theme and managed template remain unchanged.

## Pre-publish checklist

- [ ] **Check the reading path.** Open the first chapter from the homepage and follow the next chapter link. Review heading order, prerequisites, first uses of terms, and counterexamples.
- [ ] **Check the evidence.** Spot-check fixed revisions and line ranges. Confirm each example, inference, and observed result describes its scope. Check that pages, media, and samples are cleared for publication.
- [ ] **Check navigation and links.** Run `navcheck .` for the sidebars and generated navigation. Check body links, heading anchors, images, and filename case separately. Review incoming links after renaming a heading or file.
- [ ] **Build and preview.** Install from the lockfile with `npm ci` and run `npm run docs:build`. Preview the homepage, a representative chapter, and a reference page. Check Markdown formatting, code, disclosure blocks, search, and the mobile sidebar. On bilingual sites, check the language switch.
- [ ] **Try the interactions.** Where a page has a demo, change one input with a keyboard or touchscreen. Check the result and the reset control. Read the prose on its own to check that it conveys the essential information.
