# Sources

This is for fun. Use what you know about each tool, take the numbers that are easy to get, and move on. Three to five good numbers are enough.

## What to look for

See which kinds of tool are connected, and look only at those. Any tool of the same kind works the same way. Take the numbers first, and a curiosity only if the same calls already show it.

| Kind | Such as | Numbers | Curiosities |
|---|---|---|---|
| Code | GitHub, GitLab, Bitbucket | changes merged, reviewed, commits, repositories, people helped | ranking of programming languages, fastest merge, single-line changes, longest title in characters, Friday afternoon merges |
| Documents | Notion, Confluence, a wiki | pages written, tasks noted, documents signed as author, topics | most tasks written down in one day, longest title, busiest month |
| Tickets | Jira, Linear, Asana | finished, written up, initiatives, projects | fastest and slowest to close, most closed in one day, bugs reported that got fixed |
| Support | Zendesk, Intercom | tickets solved | most solved in one day, fastest solution |
| Data | Tableau, Looker, Hex, a warehouse | dashboards, reports or notebooks made | views of the most popular one |
| Design | Figma, Canva | files, projects | the file with most versions, most files in one project |
| Marketing and sales | HubSpot, Salesforce | campaigns, posts, deals (never money) | biggest audience of one campaign, busiest month |
| Claude | their own artifacts | artifacts worked on, kinds | the most common kind |

Do not say that something was new or a first this year. Tools rarely show the whole history, so it is often false.

## Keep it light

- Use only tools that are already connected. Do not search for more or explore how a tool is organised.
- Up to twelve quick calls for a tool where most of the work lives, usually the documentation tool or the ticket tool. That is enough for one call a month, which also gives a chart. About five for any other tool. Run them in parallel. If a call is slow or fails, skip it.
- Never run queries on company data, reports, refreshes or jobs. If a tool can only answer that way, skip it.
- Only read. Never create or change anything.

## Keep it true

- The number is about this person and this year. If the tool cannot filter by both, leave it out.
- If you saw only part of a list, mark the fact `at_least`. It is then shown as "29+". Lists cannot show that, so use a ranked list or a set of names only if you saw all of it.
- Leave out what an automation or import made under their name.
- Write down totals only, never titles, names or contents. Curiosities too: "one pull request had 84 commits", not what it was about.

## Traps in common tools

- **Jira:** ask for counts, not lists, one for each month if you want the chart. For finished work, use `resolution = Done` and leave out epics. Otherwise cancelled, duplicate and parent items are counted too. For the fastest to close or the busiest day, ask only for `created` and `resolutiondate`, with `view: "evidence"`: the short view leaves the closing date out.
- **Notion:** see below. Pages are only half of it: tasks and documents usually live in databases.
- **Artifacts:** lists give the last change, not the creation date, so say "worked on".

## Notion

1. **Pages.** Search with an empty query, `created_by_user_ids: ["me"]`, `max_highlight_length: 0` and a date range. Four searches, one for each quarter, or one for each month if Notion is the main tool. Results stop at 50, so mark totals `at_least`. Count the results that have no `parent_data_source_url`.
2. **Databases.** The other results show which databases the person writes in, such as a task list, documents or meeting notes. Take up to three that they fill themselves. Skip one that an automation fills: many entries with the same time to the minute, or a tracker fed from chat.
3. **Count inside each database.** Fetch its `collection://` address once for the columns, then let one SQL query count. This is a small count in Notion, not a query on company data. Select only counts and category names, never titles:

   ```sql
   WITH t AS (SELECT * FROM "collection://<id>" WHERE createdTime >= '2026-01-01' AND createdTime < '2027-01-01')
   SELECT 'month' AS k, strftime('%m', createdTime) AS v, COUNT(*) AS n FROM t GROUP BY 2
   UNION ALL SELECT 'status', "Status", COUNT(*) FROM t GROUP BY 2
   UNION ALL SELECT 'project', "Project", COUNT(*) FROM t GROUP BY 2
   UNION ALL SELECT * FROM (SELECT 'busiest day', date(createdTime), COUNT(*) FROM t GROUP BY 2 ORDER BY 3 DESC LIMIT 1)
   UNION ALL SELECT 'longest title', '', MAX(LENGTH("<title column>")) FROM t
   ```

   - A private list, such as "My work", is all theirs. In a shared one, count only rows where a people column has their user id: `"Authors" LIKE '%<id>%'`.
   - A column with several values comes back as combinations. Add them up for each value.
   - The project or topic column makes a good set of names.
   - Do not show how many tasks are still open.

If `notion_initiatives` in `config.json` has a source, one count of the rows that name the person gives their initiatives.

## GitHub

One script makes a few quick calls and prints totals. Use the `github_org` from `config.json`, or the one that `gh api user/orgs --jq '.[].login'` prints. If there are several, ask which is work.

```bash
bash <skill-dir>/scripts/github.sh <org> 2026
```

- If `read` is lower than `merged`, only `merged` and `by_month` are complete. Mark the other numbers `at_least`, and leave out the fastest, the weekday and the lists.
- `languages` ranks the main language of each repository by merged changes. Say "projects in seven languages".
- If GitHub refuses the main call, the script uses the ordinary search and prints fewer totals. An error message above the totals is then normal.
- If a line of totals is missing, GitHub did not answer. Leave those numbers out.
- Do not use the contributions API: it can return zeros without an error.
- With a GitHub, GitLab or Bitbucket connector instead, take the same totals from its search.

## Leave alone

Chat messages, email, calendars and HR tools, even when they are connected. They are full of other people's data.

## Facts format

One file for each tool, such as `jira.json`:

```json
{"facts": {
  "jira.finished": {"value": 142, "how": "tickets assigned to me, resolved as Done in 2026"},
  "notion.pages": {"value": 29, "at_least": true, "how": "pages I created in 2026, four searches"},
  "jira.top_projects": {"value": [{"name": "Guest App", "value": 31}], "how": "the same tickets by project"}
}}
```

A value is a number, a short text, 12 monthly numbers, a ranked list of up to 5, or a list of up to 10 short names. `how` says where it came from.
