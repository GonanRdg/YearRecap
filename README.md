# Year Recap

A fun recap of your own year at work, made by Claude and drawn as stickers on a laptop lid. It works for everyone, not only for people who write code.

<img src="docs/example.png" alt="Example recap with invented numbers: The Storyteller, with a skyline of the year, topics as round stickers and a podium" width="360">

## Install

**Claude app** (desktop or web)

1. Go to **Customize > Plugins** and select **Add > Add marketplace**.
2. Enter `GonanRdg/YearRecap` and install **year-recap**.
3. Check that **Code execution and file creation** is on in the settings.

If your company does not allow new marketplaces, download [`year-recap.skill`](year-recap.skill) and upload it in **Customize > Skills**.

**Claude Code**

```
/plugin install year-recap --marketplace GonanRdg/YearRecap
```

On versions before 2.1.275, use two commands:

```
/plugin marketplace add GonanRdg/YearRecap
/plugin install year-recap@year-recap
```

To update later, run this in a terminal and restart Claude Code:

```bash
claude plugin marketplace update year-recap && claude plugin update year-recap@year-recap
```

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

Made by [GonanRdg](https://github.com/GonanRdg). The fonts are Bagel Fat One and Gabarito, under the [SIL Open Font License](skills/year-recap/assets/FONT-LICENSES.txt).
