# Year Recap

A fun recap of your own year at work, made by Claude and drawn as stickers on a laptop lid. It works for everyone, not only for people who write code.

<img src="docs/example.png" alt="Example recap with invented numbers: The Storyteller, with a skyline of the year, topics as round stickers and a podium" width="360">

## Install

**Claude app** (desktop or web)

1. Download [`year-recap.skill`](year-recap.skill).
2. Go to **Customize > Skills** and upload it.
3. Check that **Code execution and file creation** is on in the settings.

**Claude Code**

```bash
git clone https://github.com/GonanRdg/Year-Recap.git
mkdir -p ~/.claude/skills && cp -R Year-Recap/year-recap ~/.claude/skills/
```

## Use

Ask Claude: **"make my year recap"**.

It looks at the tools you have already connected, such as Notion, Jira, a data tool or a help desk. In Claude Code it also uses GitHub, if the GitHub CLI (`gh`) is signed in.

- **Claude Code:** the picture opens in your browser and is saved in `~/year-recap`.
- **Claude app:** the picture arrives as a private artifact or as a file.

Look it over before you share it. It shows project names.

## Good to know

- **Only your own year.** It does not make recaps of other people, rankings or performance reviews.
- **Read only.** It takes totals from your tools and changes nothing in them.
- **Real numbers.** Every number comes from one of your tools. What it cannot count, it leaves out.
- **Best results** need Python 3.9 or later and Chrome, Edge, Brave or Chromium. It also works without them.

## Set up for a team (optional)

Edit `year-recap/config.json` before you share the folder:

| Setting | What it does |
|---|---|
| `github_org` | The GitHub organisation to count. Only needed if people belong to several |
| `notion_initiatives` | The Notion database of initiatives (`collection://...`), its people columns and its period column |
| `output_dir` | Where recaps are saved |

Then update the file for the Claude app:

```bash
zip -FSr year-recap.skill year-recap -x '*__pycache__*' '*.DS_Store'
```

The fonts are Bagel Fat One and Gabarito, under the [SIL Open Font License](year-recap/assets/FONT-LICENSES.txt).
