# Sigma Hawkes Skills

A private Claude plugin **marketplace** for Sigme's Hawkes question-bank skills.
Instead of emailing `SKILL.md` files back and forth, the team edits skills here in
Git and everyone syncs the latest version inside Claude Cowork.

## What's inside

```
sigme-hawkes-skills/
├── .claude-plugin/
│   └── marketplace.json          # the catalog (marketplace name: "sigma-skills")
├── plugins/
│   └── hawkes-skills/            # one plugin bundling all skills
│       ├── .claude-plugin/
│       │   └── plugin.json
│       └── skills/
│           ├── beg4-widget-simplify/
│           ├── hawkes-beg-authoring-rules/
│           ├── hawkes-interactive-html/
│           ├── hawkes-qb-authoring/
│           ├── hawkes-qb-method-blocks/
│           ├── hawkes-widget-accessibility/
│           ├── qb-dashboard-builder/
│           ├── qb-question-review/
│           └── question-evaluation/
└── README.md
```

## One-time: push this to GitHub

From inside this folder, create a **private** repo in the `sigme` org and push:

```bash
cd sigme-hawkes-skills
git init
git add .
git commit -m "Initial Hawkes skills marketplace"

# Option A — GitHub CLI (easiest):
gh repo create sigme/hawkes-skills --private --source=. --remote=origin --push

# Option B — manual: create the empty private repo on github.com first, then:
git remote add origin https://github.com/sigme/hawkes-skills.git
git branch -M main
git push -u origin main
```

## Each teammate: connect the marketplace in Cowork

1. In the Claude desktop app, open **Settings → Capabilities → Plugins** (or run
   `/plugin` in a Cowork session).
2. **Add marketplace** → point it at `Hawkes-Team-Sigma/hawkes-skills`
   (GitHub `owner/repo` shorthand).
3. **Install** the `hawkes-skills` plugin from the `sigme-skills` marketplace.
4. The seven skills now appear, namespaced as `hawkes-skills:<skill-name>`.

> Private-repo note: each person needs read access to the repo and to be signed in
> to GitHub (`gh auth login`) so Claude can clone it.

## Editing a skill (the whole point)

1. Edit the relevant `SKILL.md` (or supporting files) on a branch.
2. Open a PR, review, merge to `main`.
3. Teammates refresh: **Update marketplace** in the Plugins UI (or
   `/plugin marketplace update`). They get the new version automatically.

No `version` field is pinned in the manifests, so **every commit to `main` is
treated as a new version** — ideal for actively-developed internal skills. If you
later want explicit release control, add a `"version"` field to
`plugins/hawkes-skills/.claude-plugin/plugin.json` and bump it on each release.

## Org-wide distribution (optional)

A Team/Enterprise org **owner** can push this marketplace to everyone at once via
**Organization settings → Plugins/Marketplaces** instead of each person adding it
manually. Owners can also enable a private GitHub-synced marketplace org-wide.
