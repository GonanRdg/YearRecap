---
name: year-recap
description: Builds a short, fun "year at work" recap with a few real numbers, some trivia, a playful title and an infographic drawn as stickers on a laptop lid. Use it whenever someone asks for their year recap, a Spotify Wrapped for work, year in review, "my year in numbers", "how many repos or projects did I work on this year", or a shareable end-of-year summary of their own work. It works for anyone (developers, QA, product, design, support) from whatever their team uses and has connected, such as Notion, Jira, artifacts, data or design tools, or GitHub. Not for performance reviews, reports on other people or team metrics.
metadata:
  author: GonanRdg
  source: https://github.com/GonanRdg/YearRecap
---

# Year recap

Make one person smile about their own year in under a minute of reading: a short recap in chat, then one infographic. Everything must be true, because the fun disappears the moment someone spots a made-up number.

## 1. Find the data, without an interview

Many people who use this are not technical. Do the work silently and talk about the recap, not about scripts, files, queries or errors. Do not ask for the person's role or classify them.

Look at the tools that are already connected and take a few easy numbers from each. [references/sources.md](references/sources.md) says what to look for, how to keep it quick and which traps to avoid. No source comes first: code is one kind of work among many.

- **Whatever they use:** Notion, Jira, a data tool, a CRM, a help desk, a design tool, their own artifacts. You know these tools, so use your judgement.
- **GitHub:** always check it, wherever the skill runs. If `gh api user` works, one command in the sources file gives everything. Do not test with `gh auth status`: it can call a working token invalid. If not, use a GitHub connector if there is one. If neither works, leave code out. Do not replace it with git history or ask for access to folders: that only shows what was downloaded.

A tool that is missing, signed out or nearly empty is normal. Leave it out without mentioning it, and do not install or troubleshoot anything. Suggest `gh auth login` only if they clearly are a developer (they say so, or the folder is a git repository they work in).

The default year is the current one from July on, otherwise the previous one.

Artifacts alone are enough for a small recap. With fewer than three facts in total, ask once for one of these, and stop there if neither is possible. Do not pad it out:

- connect the tool where most of their work lives, in Claude's settings under Connectors
- attach an export, such as a CSV of their Jira items. Count from the file with code

## 2. Pick the story

Read [references/story.md](references/story.md) for titles, trivia and tone. Choose:

- **the main tool**, where most of their work lives. It is GitHub if they merged code in at least six months of the year. Otherwise it is the tool with the most things made or finished, such as Notion, Jira or Tableau. Things that pile up by themselves, such as views received or messages sent, never decide this: a thousand views are not more work than ten dashboards. They decide only if there is nothing else. Do not tell the person what role you think they have
- **a title** (such as "The Unblocker") that a strong number from the main tool supports, and the sentence that proves it
- **3 to 5 numbers.** The first two come from the main tool. Then the best number from each other tool with data, so the rest of their year shows too. A tool with a lot of data also gets a list, a set of names or a curiosity, not only one number. If there are too few tools, take more numbers from the ones there are. With a single tool, all of them come from it: what they made, what they finished, how many areas it reached, and who used it. Prefer breadth and helping others over raw volume
- **the monthly chart and a top list**, from the main tool if it has them. A second list can come from another tool
- **a set of names**, such as languages or areas, if there are at least three
- **2 to 5 curiosities** that a colleague would repeat over coffee. They are the best part, so take them from different tools if you can

Write everything, chat included, in the computer's language. `python3 <skill-dir>/scripts/render.py --language` prints it. Use English when it prints `en`, when it fails, or when the skill runs on a server rather than the person's own computer. If the person asks for another language, use that.

The fonts cover Western European languages. For others, use English unless the person asks.

## 3. Build the infographic

Write `<work-dir>/recap.json`:

```json
{
  "year": 2026,
  "lang": "en-GB",
  "theme": "sage",
  "mascot": "book",
  "title": "Your 2026 at work",
  "archetype": {
    "name": "The Storyteller",
    "because": "{notion.pages} pages written in Notion this year."
  },
  "stats": [
    {"fact": "notion.pages", "label": "Notion pages written"},
    {"fact": "notion.initiatives", "label": "initiatives you worked on"},
    {"fact": "jira.finished", "label": "Jira tickets finished"}
  ],
  "top": {"title": "Where your pages live", "note": "Notion pages written", "fact": "notion.top_areas"},
  "derived": {"fun.per_initiative": {"expr": "notion.pages / notion.initiatives"}},
  "trivia": ["Every initiative took about {fun.per_initiative} pages to tell."],
  "footer": "1 January to 21 December 2026. Made from Notion and Jira"
}
```

If there are monthly numbers, add a chart: `"activity": {"fact": "github.by_month", "label": "Your contributions this year", "note": "pull requests merged each month"}`. Leave it out if a month is missing or was cut.

- Each number's label says what was counted and in which tool: "Jira epics you worked on", not "initiatives moved forward". Someone who sees only the sticker must know what the number means.
- Numbers must not seem to disagree. If the sentence says four projects, the list cannot show five. Count both from the same items, or use only one of them.
- Compare like with like. Speed records and averages use one kind of item, never tickets together with epics.
- Numbers go in as `{fact.key}` slots and sums go in `derived`, so each one traces back to a query. The renderer refuses typed-in numbers, unknown facts, emails, @mentions, links and text that is too long.
- For a set of names, add `"tags": {"title": "Your favourite languages this year", "note": "by pull requests merged", "fact": "github.languages"}`. With counts, a bigger number makes a bigger sticker.
- For two lists, make `top` a list of two. The first becomes a podium, the second a till receipt.
- The chart, the names and the lists get a playful `title` (`label` for the chart) and a plain `note` that says what was counted. The story reference has ideas.
- A curiosity that starts with its number shows it big, on a badge or a ticket. Start about half of them that way, so the picture has a good mix.
- `activity`, `top`, `tags` and `derived` are optional. Leave out what has no data.
- `theme` is the laptop colour: `silver`, `midnight`, `blush`, `sage` or `sky`. Vary it, so that a channel full of recaps looks lively.
- `mascot` says the sentence under the title: `key`, `plant`, `compass`, `bug`, `book`, `spanner`, `parcel` or `star`. The story reference pairs them with titles.
- If the person will share it outside the company, add `"hide_names": "Project"` inside `top` to show "Project A", "Project B".

Then render, using the `output_dir` from `config.json`:

```bash
python3 <skill-dir>/scripts/render.py <work-dir>/recap.json --facts <work-dir>/notion.json <work-dir>/jira.json --out ~/year-recap/2026
```

Fix whatever it reports and run it again. When it succeeds, it opens the picture in the person's default browser. To look at `recap.png` first, add `--no-open`, then run it once more without it.

Pass only the facts files that exist. On a Mac, `python3` can be a placeholder that asks to install developer tools: if `xcode-select -p` fails and `command -v python3` prints `/usr/bin/python3`, do not run it. Without Python, follow [references/no-python.md](references/no-python.md): it needs nothing installed.

## 4. Deliver

The script says whether it opened the picture. In a Claude chat, including the desktop app, scripts usually run on a server and cannot open anything on the person's computer.

1. **It printed `opened in`:** the picture is on their screen. The page holds the image and nothing else. If there is an artifact tool, offer in one line to make a private link they can share, and publish only if they say yes.
2. **It could not open it:** publish `recap.html` as an artifact, which starts private. Without an artifact tool, give them `recap.png` as a file, or the page if there is no PNG.

If publishing is refused, say in plain words that the link could not be made, and give them the file. Do not look for another way to publish it.

If you can send or show files, give them `recap.png` too.

Keep the chat part short enough to read without scrolling:

```
**Your 2026: The Unblocker**
<the sentence that proves it>

- <number> <label>   (3 to 5 of these)

**Bet you didn't know**
- <curiosity>        (2 to 5 of these)

<where the picture is: open in the browser, or a link>
Made from <the tools used>.
```

End by reminding them, in one line, to look it over before posting, because it shows project names and quieter months.

## Keep it fun and safe

- **Only the person's own data.** Decline to build one about a colleague, or to rank people. A recap that can be aimed at others becomes surveillance.
- **No personal data.** Never show names, emails, handles, customer names, ticket titles or message contents. Other people appear only as a count.
- **No remarks on gaps, quiet months, late nights or weekends.** These can reveal leave or illness, or praise overwork. If a month is empty, leave out `activity` unless the person wants it.
- **It is not a performance review.** No targets, scores, percentiles or advice.
