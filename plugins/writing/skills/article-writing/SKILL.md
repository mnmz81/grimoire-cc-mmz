---
name: article-writing
description: >
  Writes blog posts, articles, news stories and features in English or Hebrew
  that read as if a person wrote them for readers who know the field: one
  point, concrete specifics, the author's voice, no AI-template phrasing, and
  links to existing posts instead of re-explaining basics. Use when the user
  asks to write, draft, outline, restructure or rewrite a long-form piece, or
  make one sound human ("תכתוב לי מאמר", "פוסט לבלוג", "כתבה", "כתבת פיצ'ר",
  "תחקיר", "write a post about", "turn these notes into a post"), even
  without the word "article". Not for UI copy, emails or short social posts
  (hebrew-copywriting), or polishing only the wording of a finished Hebrew
  draft (hebrew-ai-tells).
---

# Article Writing

Write pieces that a person wrote for people. The reader already knows the
field; they came for what is new to them: the author's point, experience and
facts. Everything below serves that reader.

## The reader

Default reader: someone with working knowledge of the subject, such as a
developer reading a dev blog, or a reader who follows the news on this topic.
Not a beginner, and not an expert in this exact thing. If the user names a
different reader (beginners, managers, the general public), write for that
reader instead.

- Do not explain what this reader already knows. If they would skip a
  paragraph, cut it.
- Start where their knowledge stops. The first paragraphs should hold
  something they did not know.
- When the piece needs a concept that is not its subject:
  1. An existing post covers it: link it in passing, with the post's title as
     the link text (never "here"), and move on.
  2. No post covers it: one short clause of gloss, or a link to the official
     docs. No tutorial inside the piece.
  3. It deserves its own post: gloss it, and list it as a follow-up post in
     your note.
- When the concept is the subject, explain it fully, but from the reader's
  level, not from zero.

### Find the existing posts first

Before outlining, build a short list of what the blog already has:

- In a repo: find the posts folder (often `content/blog/`, `src/content/`,
  `_posts/`, `posts/`). List every post's title, summary and tags (grep the
  frontmatter), then open only the posts related to this piece. Get the URL
  pattern from the site config or routes, for example `/blog/<slug>/`.
- Not in a repo: ask once for the blog URL, sitemap, RSS feed or a list of
  posts. If there is none, skip linking.
- Link only to posts that exist; never invent a slug. A post marked
  `draft: true` is not live yet: you may link it, but say so in the note so
  the author publishes it first.

### Match the author

The author's own posts and message set the voice and the conventions: person,
register, how they open and title a post, which English terms they keep, and
in Hebrew the prefix mark (`ב-GitHub` or `ב־GitHub`). These beat a style
guide's defaults, the Hebrew skills' included. Skip posts that are stubs or
that the author didn't write.

## Ground rules

- **Do not invent** facts, numbers, quotes, people, scenes, anecdotes or
  experiences. Specifics are what make writing feel human, so the pull to
  fabricate them is strong, and one fabricated detail turns a good-sounding
  piece into a false one. Use only what the user gave you, what the sources
  say, or what you verified.
- **Arithmetic adds no assumption.** "40 of 600" → "one in 15" is fine. "40 a
  night" → "1,200 a month" is not: it assumes it ran every night for a month.
- **Code the author didn't give is a sketch.** Write it if it helps, but say
  once in the text that it is simplified or illustrative ("roughly:"), never
  present it as the author's real code, and mention it in the note.
- **Not inventing is not the same as not thinking.** Reasoning, trade-offs and
  implications drawn from the material are the writer's job: develop them
  fully. In the note, flag any argument that goes beyond what the author said,
  so they can confirm it is theirs.
- **Gaps go to the note, not the text.** Write the most complete piece the
  material supports. Put an inline `[TODO: ...]` only where a sentence cannot
  stand without the missing fact, and keep those to two or three. Details that
  would make the piece richer, and things to check, are questions in the note.
  A draft full of TODOs cannot be read as a piece.
- **First person belongs to the author.** Write "I" only for experiences the
  author gave you. Don't invent feelings or reactions for them either.
- **Hebrew first person marks gender** (`אני חושב` / `אני חושבת`). Take it
  from the author's own writing when it shows. Otherwise ask, and suggest
  recording the answer where later sessions will see it (the project's
  CLAUDE.md). If you cannot ask, use forms that avoid it (past tense,
  `לדעתי`, `מבחינתי`) and flag it in the note. Before you finish, check every `אני` with a
  present-tense verb or adjective (`אני פותח`, `אני בטוחה`): each one marks gender.
- **One piece, one point.** If you cannot say the point in one sentence, ask,
  or pick one and say which in the note.

## Workflow

1. **Brief.** Form (below), language, reader, the point, length, destination
   (a file in a repo, chat, a CMS), raw material. Infer what you can; ask once
   about what matters and can't be inferred. Default form: blog post. Check
   the brief against what the author already decided (the project's
   CLAUDE.md, saved memories, plan docs): a topic they chose to keep off the
   site, or facts that differ from the real project. Raise a conflict before
   drafting; if you can't ask, put it first in the note.
2. **Material.** List the specifics you have: what happened, numbers,
   versions, error messages, names, quotes, before and after, what went wrong.
   The piece can only be as specific as this list. If it is thin, ask the
   author for two or three concrete details before drafting; that is worth
   more than any amount of polishing.
3. **Existing posts.** Build the link list (above).
4. **Outline.** One line each: the point; the concrete thing that opens the
   piece; sections as claims, not topics ("Effects caused two of our three
   bugs", not "Effects"); the ending. Take the structure from
   `references/forms.md`.
5. **Draft** in the target language. Draft Hebrew in Hebrew; do not write
   English and translate it.
6. **Revise** in passes (below).
7. **Deliver** (below).

Scale the process to the piece. A 100-word news item needs the brief, its
form section and one tells pass. Skip the outline, and for Hebrew use the
short list in `references/ai-tells.md` instead of loading the Hebrew skills.

## Editing the author's draft

When the user hands over a draft to fix, restructure or "make it read
better", the job is editing, not a new piece. Their words, facts and voice
stay; you change what stops the reader.

1. Read it whole and find its point. If the point is buried, move it up.
2. Cut what the informed reader would skip; turn basics into a link or a
   clause.
3. Fix the opening and the ending, then run the tells pass.
4. Keep the author's sentences wherever they work. Rewrite a sentence only
   when you can name its problem.
5. In the note, list the structural changes (what moved, what was cut, why),
   so the author can undo any of them.

Polishing only the wording of a finished Hebrew draft is the
`hebrew-ai-tells` skill's job.

## Forms

Read the matching section of `references/forms.md` before outlining:

- **Blog post**: the author's experience or argument, for peers. The default.
- **News story**: what happened; inverted pyramid, attributed, no opinion.
- **Feature or investigation**: a story or question explored in depth; scene
  plus meaning, every claim sourced.

## What makes it read human

These are the qualities. The tell lists in `references/ai-tells.md` are only
the symptoms of missing them.

- **Specific over general.** "The build went from 4m10s to 1m50s" beats "the
  build became significantly faster". A sentence that could appear in any
  article on the topic is the clearest machine signal: replace it with the
  concrete thing, or delete it.
- **Say it the way you'd tell a colleague.** Plain words, normal word order,
  contractions in English. Then clean it up: speech without the false starts.
- **State opinions; make doubt specific.** "I'd pick X", not "X may be worth
  considering". Where there is real doubt, name it ("I haven't tried this with
  SSR") instead of hedging every sentence.
- **Keep the friction.** Dead ends, mistakes, trade-offs, what the author
  still doesn't know. Real accounts have them; generated ones are smooth.
- **Cut clutter.** Every sentence does work. No announcing ("In this post
  I'll..."), no repeating the previous sentence in other words, no recap.
- **Vary the rhythm.** Mix long sentences with short ones, and vary paragraph
  length. A one-line paragraph earns its place with new information, not a
  restated moral.
- **Let the content set the structure.** Headings only where a reader would
  scan or jump. Reasoning goes in prose; lists are for steps, specs or truly
  parallel items. Not everything comes in threes. No "Key takeaways" box unless
  asked.
- **End when it's done.** End on the last real thing: a consequence, an open
  question, what's next, a callback to the opening. No moral, no summary, no
  "the future of X is bright".
- **Headlines say the thing.** Specific, sentence case, no "X: The Ultimate
  Guide to Y", no clickbait question.

## Revise in passes

1. **Reader pass.** Is the point in the first three paragraphs? Delete each
   paragraph the informed reader would skip; turn needed basics into a link or
   one clause.
2. **Specifics pass.** Find every abstract claim. Make it concrete from the
   material, or cut it and ask for the detail in the note.
3. **Tells pass.** English: `references/ai-tells.md`. Hebrew: use the
   `hebrew-ai-tells` skill's layers, and `hebrew-copywriting` for grammar,
   gender, punctuation and English terms. Take their checks, not their output
   format: the deliverable is still the piece plus this skill's note. Without
   those skills, use the Hebrew section of `references/ai-tells.md`.
4. **Read-aloud pass.** Read it as the reader would. Fix every sentence you'd
   stumble on or would never say out loud.
5. **Fact pass.** Every number, name, date and quote traces to the material or
   a source. Illustrative values (a sample score, a typical count) are numbers
   too: use the author's or none. Every link points to a post that exists. Technical claims you
   added from your own knowledge (how an API behaves, what a host does) are
   facts too: check the ones the piece rests on against official docs when
   you can, and list the rest in the note as unverified. Bound the effort:
   read library source or run code only when the docs don't settle a claim
   the argument depends on.

## Deliver

- **Use the destination's format.** In a repo, copy an existing post's
  frontmatter fields and conventions (date format, tag style, `draft: true` if
  the schema has it), name the file like the others, and save it there. If a
  script or workflow fills the posts folder from a CMS (Notion, a headless
  CMS), the CMS is the source of truth: ask whether to save the piece there
  instead, since the next sync may overwrite a local file with the same slug.
  In chat, return Markdown.
- **Then a short note**, outside the piece:
  - the point, in one sentence;
  - questions for the author: the inline `[TODO]`s, then details that would
    make the piece richer;
  - arguments and code sketches that go beyond what the author gave;
  - existing posts linked (and which are still drafts), and concepts that
    could be their own post;
  - assumptions: reader, form, Hebrew first-person gender.

Keep the note short. The piece is the deliverable.
