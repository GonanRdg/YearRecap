# Without Python

The page can draw itself from a small data file. No installation is needed.

1. Copy `assets/template.html` to `recap.html` in the output folder, with a file copy command. Do not read it: it is long because the fonts are inside.
2. Next to it, write `recap-data.js`:

   ```js
   window.RECAP = {
     "year": "2026", "lang": "en-GB", "theme": "sage", "mascot": "book",
     "title": "Your 2026 at work",
     "archetype": {"name": "The Storyteller", "because": "61 pages written to get 5 teams pulling the same way."},
     "stats": [
       {"value": "14", "label": "initiatives moved forward"},
       {"value": "203", "label": "stories written"},
       {"value": "61", "label": "pages published"}
     ],
     "activity": {"label": "Your year in pages", "note": "Confluence pages published each month", "months": [4, 6, 5, 7, 3, 6, 2, 1, 8, 9, 6, 4]},
     "top": {"title": "Your biggest stories", "note": "Jira stories by initiative", "items": [{"name": "Smart pricing", "value": 48, "shown": "48"}]},
     "trivia": ["Every initiative took about 14 stories to tell."],
     "footer": "Made from Jira and Confluence"
   };
   ```

3. Nothing checks this file, so do it yourself before going on. Every number must match a facts file, sums must be calculated by a tool, and there must be no names, emails, @mentions or links. Keep the title under 26 characters, labels under 34 and curiosities under 125.
4. Open `recap.html` for them with `open` (macOS), `start` (Windows) or `xdg-open` (Linux). The page shows the image and nothing else. If it does not open, give its `file://` address.

To publish it as an artifact, include both files. If the artifact tool takes a single file only, replace the line that loads `recap-data.js` with a script holding its contents.

`activity`, `top` and `tags` are optional, as in the normal route. `tags` looks like `{"title": "Your favourite languages this year", "note": "by pull requests merged", "items": [{"name": "PHP", "value": 24, "shown": "24"}]}`. `value` and `shown` are optional, but use both or neither. All three can have a `note`. For the computer's language, use `defaults read -g AppleLanguages` (macOS), `Get-UICulture` (Windows) or `$LANG` (Linux).
