# QB Question Tags in Bulk Upload files

Tested 2026-12-17 (Hala). The Question Tags release went live 2026-12-17. A bulk file with all 21 tags was
uploaded to the Playground folder (CLC Admin installation): 1 created, 0 failed, and QB kept every tag.
The test question is "Tag test: all 21 tags (Hala 2026-12-17)".

## Where tags go

Each question in the bulk file (the JSON array) has a top-level `Tags` list. Each tag is an object with one
number:

```json
"Tags": [ { "Tag": 2 }, { "Tag": 7 } ]
```

- No tags: `"Tags": []`.
- Use the number, not the name. QB fills in `QuestionId`, `DateCreated` and `ToBeDeleted` itself when it saves.
  Don't send them.
- Order doesn't matter. QB returns tags in no fixed order.
- The tags option has to be turned on for the installation (QB feature `QBQuestionTags`). Ask Cade to turn it on.
  It's on for CLC Admin / HawkesCalculus as of 2026-12-17.

## The tags

| Tag | Name in QB |
|---:|---|
| 1 | Test Only (shown separately in QB as the Test Only Yes/No switch) |
| 2 | Applications |
| 3 | Agriculture and Horticulture |
| 4 | Allied Health |
| 5 | Automotive |
| 6 | Aviation |
| 7 | Business |
| 8 | CAD/Drafting |
| 9 | Construction |
| 10 | Culinary Arts |
| 11 | Electronics |
| 12 | Fire Fighting |
| 13 | HVAC |
| 14 | Industrial Trades |
| 15 | Interactive Graphing |
| 16 | Lifestyle |
| 17 | Landscaping |
| 18 | Manufacturing |
| 19 | Online Only |
| 20 | Personal Finance |
| 21 | Welding |

The source is QB's own script (`TagType` and `questionTagOptions` in the Question Builder bundle). If QB adds a
tag, it shows up there first.

## Example: one question with tags

```json
[
  {
    "Id": "<new guid>",
    "Name": "Example question",
    "Description": "",
    "Difficulty": "Medium",
    "Steps": [ ... ],
    "Variables": [],
    "Expressions": [],
    "Graphs": [],
    "DesmosGraphs": [],
    "Tags": [ { "Tag": 2 }, { "Tag": 7 }, { "Tag": 20 } ]
  }
]
```

This question is tagged Applications, Business and Personal Finance.

## Scraped writer files

QB Collector 4.39.5 and later write a question's tags into the writer file by name, in the table's order:

```json
"_testOnly": false,
"qbTags": ["Applications", "Business", "Personal Finance"]
```

`make_bulk.js` (bulk upload converter, 2026-12-17 and later) turns these back into `Tags`. Each name in `qbTags`
becomes its number from the table, and `_testOnly: true` adds 1. A name that isn't in the table stops the build,
and no file is written. Write the names exactly as the table gives them. A writer file with no `qbTags` and no
`_testOnly` uploads with no tags, as before.

## HQ Writer (updating a question already in QB)

HQ Writer 2.11.60 and later set the tags when they paste a writer file into a question:

- `qbTags` replaces the question's tags (2–21) with the names listed. `"qbTags": []` removes them all.
- `_testOnly` set to true or false turns Test Only on or off.
- A file with neither leaves the question's tags as they are.
- A name that isn't in the table is left out, and the Writer shows a warning.
- `bulkReplace` mode still keeps the question's own tags.
