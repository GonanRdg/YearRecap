# Year Recap

A fun recap of your own year at work, made by Claude and drawn as stickers on a laptop lid. It works for everyone, not only for people who write code.

<img src="docs/example.png" alt="Example recap with invented numbers: The Storyteller, with a skyline of the year, topics as round stickers and a podium" width="360">

## Install

**Claude app** (desktop or web)

1. Go to **Customize > Plugins** and select **Add > Add marketplace**.
2. Enter `GonanRdg/Year-Recap` and install **year-recap**.
3. Check that **Code execution and file creation** is on in the settings.

If your company does not allow new marketplaces, download [`year-recap.skill`](year-recap.skill) and upload it in **Customize > Skills**.

**Claude Code**

```
/plugin install year-recap --marketplace GonanRdg/Year-Recap
```

On versions before 2.1.275, use two commands:

```
/plugin marketplace add GonanRdg/Year-Recap
/plugin install year-recap@year-recap
```

To update later, run `/plugin marketplace update year-recap`.

## Use

Ask Claude: **"make my year recap"**. In Claude Code, `/year-recap:year-recap` also works.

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

Make your own copy of this repo, edit `skills/year-recap/config.json`, and let people install from your copy:

| Setting | What it does |
|---|---|
| `github_org` | The GitHub organisation to count. Only needed if people belong to several |
| `notion_initiatives` | The Notion database of initiatives (`collection://...`), its people columns and its period column |
| `output_dir` | Where recaps are saved |

Then update the file for direct upload:

```bash
cd skills && zip -FSr ../year-recap.skill year-recap -x '*__pycache__*' '*.DS_Store'
```

The fonts are Bagel Fat One and Gabarito, under the [SIL Open Font License](skills/year-recap/assets/FONT-LICENSES.txt).
