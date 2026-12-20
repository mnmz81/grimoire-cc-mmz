---
tags: [article-writing]
max_turns: 25
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Write a blog post for my site about how I built the dark/light theme toggle. My notes:
- Angular 21, zoneless, prerendered (SSG) to GitHub Pages
- theme is a signal in ThemeService; an effect sets data-theme on <html> and saves the choice to localStorage
- bug: first load showed the wrong theme for a split second (flash) because the prerendered HTML has no theme yet. fixed with a ~10 line inline script in index.html that reads localStorage / prefers-color-scheme before Angular boots
- while the page is open I listen to matchMedia('(prefers-color-scheme: dark)') changes, but only if the user never picked a theme manually
- the toggle button itself comes from my UI library, Mushilu-San-UI

Posts live in content/blog. Save it there as a draft.

Input files: content/blog/angular-signals-in-practice.md, content/blog/building-agents-with-google-adk.md, content/blog/notes-on-streaming-algorithms.md
