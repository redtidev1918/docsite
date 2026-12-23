---
name: docsite-publish
description: Maintain or publish technical documentation and learning sites with VitePress/docsite. Use for chapter organization, shared documentation templates, Markdown rendering checks, private-source/public-site isolation, artifact privacy audits, or automatic static deployment to GitHub Pages or Cloudflare Workers.
---

# Maintain and publish a documentation site

## Start with the existing site

- Read the target repository's README, build scripts, configuration, sidebar sources and deployment workflow. Preserve its language conventions and the distinction between generated files and author-owned Markdown.
- Define the deliverable and the audience before editing. Treat a content update, template change, and public publication as different scopes. Prefer a single batch with proportionate checks; do not introduce repeated approvals, planning files or a new theme by default.
- Use the existing engine/theme, pinned dependencies and supported commands. If changing a managed template, test both initialization and update without overwriting author-owned content.

## Write teachable technical material

- Begin with a visible problem, then explain responsibilities, state, dependencies and execution. Introduce the minimum concepts before using them; distinguish a main reading path from optional references.
- Use examples that change a condition and make a different result predictable. Label illustrative code, source inference, observed experiments, and unverified hypotheses differently. Use fixed revisions for evidence that may be shared.
- Check cross-page prerequisites and links, including promised explanations and exercises whose answers require later material. Fold answers or lengthy reference material without making essential explanations optional. Keep core prose intelligible without interactive components.
- Keep engineering checks, technical/editorial review, and actual learner outcomes separate. Do not infer the latter from a successful build or an automated exercise scan. See the repository's bilingual learning-site guide for further detail.

## Establish the public boundary before deploying

- For an already-public documentation-only repository, keep its normal build. For a mixed/private repository, do not deploy the complete docs tree or repository. Create a clean staging tree under an ignored build directory using an explicit allowlist of pages, media, component/data dependencies and a purpose-built site configuration.
- Keep the ordinary internal build intact. Do not copy its config wholesale: inspect public-dir copying, post-build hooks, custom dev-file servers, theme imports, search indexing and source maps. Disable edit links or repository metadata that reveal private paths. Review external source links explicitly; retain only approved references.
- Rewrite or remove links to non-published material in the staged copy, using the Markdown parser where appropriate. Avoid global replacements that corrupt fenced code, escaping, identifiers or inline HTML. All published navigation and cross-page links must resolve inside the intended public route space.
- Do not write private values into a public commit or shared log. Keep project-specific deny literals in a local ignored file or CI secret. Do not transfer a source repository's contacts, path names, account identifiers, private media, deployment credentials or internal decision logs into reusable templates.

## Gate the generated artifact

Run the project's locked build with a freshly cleared staging/output directory, then check the exact directory the host will deploy. Use the bundled optional Python gate:

```sh
python3 skills/docsite-publish/scripts/verify_public_dist.py build/public/dist --policy public-policy.json
# Add --deny-file /path/to/local-deny.txt for project-specific private literals.
```

Copy and adapt `assets/public-policy.example.json` from this skill. Enumerate every expected HTML output (including index and 404), list permitted exact extra files, and limit asset directories to required suffixes. Do not generate the policy from the current dist. Exit nonzero on unexpected/missing pages, unexpected output, symlinks, source maps and configured privacy matches. The gate suppresses filenames in logs by default; use `--show-paths` only for local debugging.

The gate is not a security proof or a general dead-link checker. Review every binary and plugin-generated asset, search index and JS bundle. Expand the local deny list for the actual project; inspect private repository links, encoded data and any unrecognized output types. Check navigation, canonical/internal links, anchors and rendered Markdown with the project's own tools. Never whitelist an unexpected file just to get green output.

## Deploy and maintain

- Choose the existing hosting platform unless the task calls for a change. Preserve GitHub Pages base paths; root-hosted static sites need the matching root base. For Cloudflare, use Workers Static Assets for a new static site, current official configuration guidance and the repository's existing CLI. Do not replace a working Pages workflow across all downstream repositories.
- Connect only the intended private repository and production branch using a narrowly scoped repository integration; do not change its visibility. Disable public preview builds when draft publishing is not intended. Set the hosted build command to build **and audit**, and point deployment only to the verified static directory. An audit failure must block deployment.
- Verify the first build log, deployed version, homepage, representative chapter, search, and selected excluded routes returning 404. Check the mobile layout and real interactions when the UI changes. Then verify a normal authorized production-branch update uses the same gate; distinguish a configured trigger from an exercised trigger.
- Report the commit, actual checks and remaining gaps. For subsequent prose-only updates, build/audit once per batch; use browser regressions for changed UI or representative pages, not repeated exhaustive screenshots. Never claim human learning effectiveness or absolute privacy from automation.
