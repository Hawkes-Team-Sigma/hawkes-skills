# Contributing to the Hawkes Skills marketplace

This repo holds the team's shared Claude skills. To keep `main` stable for
everyone who installs it, we use a lightweight **pull-request + approval**
workflow. GitHub's free plan won't *block* a direct push to `main` on a private
repo, so this is a team agreement, not an enforced lock: **please don't push
straight to `main` — always go through a PR.**

## Editing a skill (no terminal needed)

You can do everything in the GitHub web editor:

1. Open the file you want to change, e.g.
   `plugins/hawkes-skills/skills/<skill-name>/SKILL.md`.
2. Click the **pencil icon** (Edit) in the top-right of the file.
3. Make your changes.
4. At the bottom, choose **Create a new branch for this commit and start a pull
   request**, name the branch something like `edit-6.2-skill`, and click
   **Propose changes**.
5. On the next screen, click **Create pull request** and add a short note on
   what you changed.

## Reviewing and merging

6. Tag the other teammate (or message them) to review.
7. They open the PR, click **Files changed** to see the edit, and if it looks
   good click **Review changes → Approve**.
8. Once approved, click **Merge pull request** → **Confirm merge**.
9. Delete the branch when prompted (keeps the repo tidy).

## Everyone picks up the update

A merge to `main` publishes the new version. Each teammate then refreshes in
Claude:

- **Claude desktop → Cowork → Customize → Plugins**
- On the **hawkes-skills** marketplace, click **Update** (or the "…" menu →
  Update).

Updates are **not** pushed automatically — people pull them with that one click.
To know *when* to update, **Watch** this repo on GitHub
(**Watch → All Activity**) so you get notified on every merge, or just ping the
team chat after merging.

## Adding a teammate

- **Org owners** already have access — they only need to add the marketplace in
  Claude (`Hawkes-Team-Sigma/hawkes-skills`) and install.
- **Everyone else** needs read access: repo **Settings → Collaborators and teams
  → Add people** (or add the Team Sigma team). They accept the invite, then add
  the marketplace and install.

## If we ever want an enforced approval gate

Upgrading the org to a paid **GitHub Team** plan makes the existing branch
protection rule on `main` active automatically (pull request + 1 approval
required, no direct pushes). Nothing else to reconfigure.
