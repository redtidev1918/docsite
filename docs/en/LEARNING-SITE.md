# Write a technical learning site

**语言 / Language:** [中文](/LEARNING-SITE.md) · English

A technical learning site serves readers who need to learn a concept in order and readers who need to look up a term, an implementation, or a failure. Decide what the reader should be able to explain before designing the pages and navigation.

## Writing guide

1. **Start with an observable result.** For example, a file upload stops when the connection drops and resumes at the same point after reconnection. Describe the action and outcome, then explain how the client looks up the number of bytes the server received.
2. **Explain one mechanism per chapter.** Identify the entry point, inputs, conditions, state changes, and result. Include a case that changes the outcome, such as a missing upload session. Define terms where readers first need them.
3. **Keep evidence next to each claim.** Link to the file and line range at a fixed revision. For a test result, record the version, environment, steps, and observation. Label conclusions inferred from source separately from observed results. Describe what sample code simplifies.
4. **Make the prose stand on its own.** Use disclosure blocks for questions, answers, or long code examples. Add an interactive component when readers can learn by changing a condition and predicting the outcome. Explain the same mechanism in the prose.
5. **Give readers context they can use with AI.** Offer a prompt that states what the reader knows, what result they want explained, and which references they can share. Keep the key branches, counterexamples, and evidence in the chapter. Have the author verify the source and conclusions before publication.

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

## Pre-publish checklist

- [ ] **Check the reading path.** Open the first chapter from the homepage and follow the next chapter link. Review heading order, prerequisites, first uses of terms, and counterexamples.
- [ ] **Check the evidence.** Spot-check fixed revisions and line ranges. Confirm each example, inference, and observed result describes its scope. Check that pages, media, and samples are cleared for publication.
- [ ] **Check navigation and links.** Run `navcheck .` for the sidebars and generated navigation. Check body links, heading anchors, images, and filename case separately. Review incoming links after renaming a heading or file.
- [ ] **Build and preview.** Install from the lockfile with `npm ci` and run `npm run docs:build`. Preview the homepage, a representative chapter, and a reference page. Check Markdown formatting, code, disclosure blocks, search, and the mobile sidebar. On bilingual sites, check the language switch.
- [ ] **Try the interactions.** Where a page has a demo, change one input with a keyboard or touchscreen. Check the result and the reset control. Read the prose on its own to check that it conveys the essential information.
