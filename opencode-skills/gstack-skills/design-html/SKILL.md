---
name: design-html
description: "Build a finished HTML page from a mockup, a plan or a description: match the design exactly, make every control work. Use to code a mockup or build the design real."
---
<!-- Adapted for OpenCode from gstack's /design-html skill (garrytan/gstack, MIT); gstack state-root and render-tool steps replaced with project-local discovery and any available screenshot tool. -->

# Build the page

**Keep the user's files.** Before you write, move or copy to a path, check that nothing is there. If you find a file you didn't create in this session, an earlier page included, name it and ask: replace it, or save beside it? If nobody can answer, save beside it. Don't ask when the user told you to change that file. Never print keys or run `env`.

**Run this first.** Find where this project keeps its designs and plans, so the page matches them:

```bash
ls design* designs 2>/dev/null; find . -maxdepth 3 \( -iname "*mockup*" -o -iname "DESIGN*.md" -o -iname "*.fig" \) -not -path "*/node_modules/*" 2>/dev/null | head
```

1. **Find what the page must match:** a mockup, a `DESIGN.md`, the project's own styles. Use the project's design folder, any approved pictures and their sections, and the plans that cover this screen only. Open images and look at them. The mockup wins over your taste: copy its layout, type sizes, colors, spacing and exact words.

2. **With no mockup, decide before you code.** Write three lines: who reads this and what they came to do; one visual idea that only this subject could have; the typefaces, colors and layout that follow from it. If those would suit another company as well, choose again.

3. **Show the thing itself.** Give the most space to the real subject: the working product, the drawn data, the place. No filler: icon cards, gradient blobs, rows of big numbers.

4. **Don't make up facts.** Numbers, quotes, customers, prices and dates come from the user. If one is missing, leave it out or mark it, like `[price]`. Invent data only for a sample screen, or when asked for sample content.

5. **Every control works, or it isn't there.** Links go somewhere, menus open, wrong input gets a useful message, and a double click never sends a form twice.

6. **Add what a picture doesn't show:** a page title and description, a skip link, visible keyboard focus, and reduced motion when asked for.

7. **Fit where it will live.** In a project with a framework, write a component for it. Otherwise write one HTML file that needs no build step.

8. **Look at it.** Take screenshots at 390 and 1440 pixels wide with whatever browser or screenshot tool your environment provides (a headless Chromium via Playwright/Puppeteer works; ask the user for one if none exists). Open each picture, next to the mockup if there is one. Fix text that is cut off, overlapping or hard to read, a first screen that doesn't say what this is, and anything unfinished. Look again after a fix, until nothing is left. With no browser at all, say so in the handover and review the rendered markup by hand.

9. **Hand it over briefly.** Give the path, what is missing and what you couldn't check. Ask a question only when the answer would change the page.
