# Publish a learning site: navigation, public scope, and build checks

**语言 / Language:** [中文](/LEARNING-SITE.md) · English

<span id="writing-guide"></span>

This guide covers navigation, public builds from a private repository, and checks before and after deployment. For chapter writing, see [plain-chinese-docs](https://github.com/redtidev1918/docsite/tree/main/skills/plain-chinese-docs) (in Chinese).

<span id="navigation-example"></span>

## Organize navigation

Link to the first chapter and the reference index from the homepage. Use the sidebar for standalone pages and the page outline for headings within a chapter. Number chapters in the reading sequence, and group reference entries by the terms or questions readers look up.

Edit `docs/_sidebar.md` for Chinese and `docs/en/_sidebar.md` for English. English links start with `/en/`. From the site repository root, run:

```bash
python3 /path/to/docsite/docsite.py update
python3 /path/to/docsite/docsite.py navcheck .
```

Check paths, groups, and language routes. See the [navigation rules](/en/NAVIGATION.md).

<span id="publish-an-isolated-site-from-a-mixed-or-private-repository"></span>

## Decide what to publish

Keep the full local reading site in the private repository. Generate the public site from a fresh staging directory. Copy only approved pages, images, components, and the data those components use.

1. Maintain a publication allowlist. Do not copy the entire `docs/` or `public/` tree. Check search indexing, theme imports, static-file copying, and build hooks for paths outside the allowlist.
2. Generate a separate public configuration. Disable source maps and private repository edit links. Remove or rewrite internal links in the staged copy; leave the original Markdown intact.
3. Deploy only the checked output directory, never the full local site. Set the VitePress `base` for the target path. A root-hosted site and a GitHub Pages project site use different settings.

<span id="keep-maintenance-proportional"></span>
<span id="pre-publish-checklist"></span>

## Check the build and production site

1. **Build.** Install from the lockfile (for example, with `npm ci`) and run the site's public build. A standard docsite uses `npm run docs:build`; an isolated site uses its own public-build entry point.
2. **Inspect the output.** Check pages, assets, and links in the actual deployment directory. Scan HTML, JS, CSS, JSON, SVG, and other text output for secrets, personal contact information, and internal paths. Review allowed binary assets separately. Do not derive the allowlist from what this build happened to produce, and do not treat hidden navigation entries as access controls. Stop deployment if a check fails.
3. **Verify production.** Open the homepage, a representative chapter, and a known anchor. Test search, the language switch, and the mobile sidebar. Request an excluded private path directly to confirm it is unavailable, and check that the deployed version is the one you built. When setting up automation, exercise one ordinary production-branch update as well.

The optional [verify_public_dist.py](https://github.com/redtidev1918/docsite/blob/main/skills/docsite-publish/scripts/verify_public_dist.py) uses only Python's standard library. Adapt the [example policy](https://github.com/redtidev1918/docsite/blob/main/skills/docsite-publish/assets/public-policy.example.json) to the pages and assets you intend to publish, then check the deployment directory:

```bash
python3 /path/to/docsite/skills/docsite-publish/scripts/verify_public_dist.py build/public/dist --policy public-policy.json
```

Use `--deny-file` with a local file outside the output to check project-specific sensitive literals. Do not commit those values to public templates or print them in CI logs. The script does not replace link, anchor, interaction, or binary-asset checks. For the full workflow, see [docsite-publish](https://github.com/redtidev1918/docsite/tree/main/skills/docsite-publish).

<span id="vitepress-compatibility-sidebar-scrollbar-and-long-site-titles"></span>

For the VitePress workaround, see [Sidebar scrollbar and long titles](/en/NAVIGATION.md#sidebar-scrollbar-and-long-titles).
