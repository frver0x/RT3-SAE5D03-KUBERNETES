#!/usr/bin/env python3
"""Read only audit of the Koy project board (specification, section 10.8).

Compares the GitHub board (Projects v2) with the repository activity and
reports the five deviations defined in section 10.8:

  1. an "In progress" card with no activity (commit, comment, PR) for more
     than the threshold: 48 h in sprint mode, 7 days in async mode;
  2. an open issue that is not on the board;
  3. a pull request that references no issue (#n);
  4. an issue created after the first commit that concerns it;
  5. an issue closed without a pull request, except "no-code tasks"
     (section 10.5).

Data comes only from `gh`, through read only commands: `gh issue list`,
`gh pr list`, `gh project item-list` and `gh api --method GET` on REST
endpoints. The wrapper `run_gh` refuses anything else, so the script cannot
create, edit, comment on or close anything.

No-code exception (rule 5)
--------------------------
A closed issue without a merged PR is accepted only if all three hold:
  a. it carries the label `sans-code` (option --no-code-label);
  b. it was closed by the Product Owner (option --product-owner, frver0x);
  c. one of its comments (not from a bot) contains an http(s) link to the
     proof (Drive document, meeting notes).
If the label is there but (b) or (c) is missing, it is still a deviation and
the report says what is missing. Issues closed as "not planned" or
"duplicate" were not done: they are outside rule 5 and listed separately so
the auditor can check them by hand. Section 10.5 names no label and does not
mention "not planned": these choices still have to be validated by the team.

How each rule is computed, and what it cannot see
-------------------------------------------------
Linked PR (used by rules 1, 4, 5): a PR of the same repository that GitHub
links to the issue (closing keyword or Development panel), or whose title or
description cites #n, or that cross-references the issue in its timeline.

1. Inactive card. Activity = non-bot comments on the issue, commits whose
   message cites #n, "referenced" commit events, and linked PRs (opened,
   closed or merged, their commits, non-bot comments and reviews). The idle
   time starts at the latest of: last activity, last board status change.
   Without either, it starts at the issue creation.
   Cannot see: work not pushed yet, discussions outside GitHub. The status
   change event does not say which board or which value: the last one is
   assumed to be the move into "In progress". The mode is chosen by the
   user, not read from the sprint calendar. Draft cards are not checked.
2. Missing from board. Open issues of the repository versus the issue cards
   of the board. A sub-issue counts like any other issue; the report shows
   its parent. Cannot see: issues of other repositories, or whether a card
   sits in the right column.
3. PR without issue. Looks for #n (an existing issue, not a PR) in the PR
   title and description, plus the issues GitHub links to the PR.
   Commit messages are not used: the CI check (AJ-20) reads the PR.
4. Issue after its first commit. Commits concerning #n = commits whose
   message cites #n, plus commits of PRs linked to #n, plus commits listed
   in "referenced" events. Compared on the commit author date.
   Cannot see: commits that cite no issue and belong to no linked PR, and
   commits never pushed. The author date comes from the committer's clock.
   A PR that cites an issue in passing makes all its commits concern it.
5. Closed without PR. A PR counts only if it is linked and merged.
   Cannot see: a PR in another repository, or whether the proof link of a
   no-code task actually opens the right document.

Usage
-----
  python3 tools/board_audit/audit_board.py --mode sprint --out audit-board.md
  python3 tools/board_audit/audit_board.py --mode async --now 2026-12-18T09:00
  python3 tools/board_audit/audit_board.py --self-test
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from urllib.parse import quote

try:
    from zoneinfo import ZoneInfo

    LOCAL_TZ = ZoneInfo("Europe/Paris")
except Exception:  # tz database missing: fall back to UTC
    LOCAL_TZ = timezone.utc

DEFAULT_REPO = "frver0x/RT3-SAE5D03-KUBERNETES"
THRESHOLDS = {"sprint": timedelta(hours=48), "async": timedelta(days=7)}
THRESHOLD_LABELS = {"sprint": "48 h", "async": "7 jours"}
BOARD_COLUMNS = ["Backlog", "Ready", "In progress", "In review", "Done"]
EXEMPT_REASONS = {"NOT_PLANNED", "DUPLICATE"}

# Optional map: GitHub login -> display name. Empty on purpose: the repository is public.
TEAM: dict[str, str] = {}

SHORT_REF_RE = re.compile(r"(?<![\w&/])#(\d+)\b")
URL_RE = re.compile(r"https?://\S+")

RULE_TITLES = {
    1: "Carte \"In progress\" sans activité au-delà du seuil",
    2: "Issue ouverte absente du board",
    3: "PR qui ne référence aucune issue",
    4: "Issue créée après le premier commit qui la concerne",
    5: "Issue fermée sans PR (hors tâche sans code)",
}

RULE_FIXES = {
    1: "le responsable commente l'issue (avancement ou blocage) ou remet la "
       "carte dans la bonne colonne.",
    2: "le responsable ajoute l'issue au board n°2 et remplit ses champs "
       "(Priority, Size, Estimate, jalon), ou la ferme en \"duplicate\" si "
       "elle fait doublon. Une sous-issue compte aussi : elle doit être sur le "
       "board, même si son parent y est.",
    3: "l'auteur ajoute \"Refs #n\" ou \"Closes #n\" dans la description de la "
       "PR. S'il n'existait aucune issue, l'écart est consigné dans le CR "
       "d'audit.",
    4: "l'historique ne se corrige pas : l'écart est consigné dans le CR "
       "d'audit et l'auteur du commit crée l'issue avant de coder la "
       "prochaine fois.",
    5: "avec du code, rouvrir l'issue et la faire fermer par une PR "
       "\"Closes #n\" ; sans code, appliquer la règle \"tâche sans code\" "
       "(label, fermeture par le Product Owner, lien vers la preuve).",
}

RULE_LIMITS = {
    1: (
        "Activité prise en compte : commentaires sur l'issue (hors robots), "
        "commits dont le message cite #n, commits référencés dans l'issue, PR "
        "liées (ouverture, fermeture, commits, commentaires, relectures). Le "
        "délai part de la plus récente de ces dates ou du dernier changement "
        "de colonne de la carte, à défaut de la création de l'issue.",
        "Le travail non poussé, les échanges hors GitHub. L'événement de "
        "changement de colonne ne dit ni quel board ni quelle colonne : le "
        "dernier est supposé être l'entrée en \"In progress\". Le mode "
        "(sprint ou asynchrone) est choisi à la main. Les brouillons du board "
        "ne sont pas contrôlés.",
    ),
    2: (
        "Compare les issues ouvertes du dépôt avec les cartes du board n°2. "
        "Indique aussi si l'issue est une sous-issue, et si son parent est sur "
        "le board.",
        "Les issues d'un autre dépôt. Le fait qu'une carte soit dans la bonne "
        "colonne.",
    ),
    3: (
        "Cherche un #n qui désigne une issue (pas une PR) dans le titre et la "
        "description de la PR, et les issues liées par GitHub (mot-clé de "
        "fermeture ou panneau Development).",
        "Les messages de commit ne sont pas lus : c'est la description de la "
        "PR qui compte, comme pour le contrôle de la CI (AJ-20). Une référence "
        "écrite sous la forme d'un lien complet vers un autre dépôt n'est pas "
        "reconnue.",
    ),
    4: (
        "Commits qui concernent #n : message qui cite #n, commits d'une PR "
        "liée, commits référencés dans l'issue. Compare la date d'auteur du "
        "plus ancien avec la date de création de l'issue.",
        "Un commit qui ne cite aucune issue et n'appartient à aucune PR liée. "
        "Les commits jamais poussés. La date d'auteur vient de l'horloge du "
        "poste. Une PR qui cite une issue en passant rattache tous ses commits "
        "à cette issue.",
    ),
    5: (
        "Une issue fermée est conforme si une PR liée a été fusionnée, ou si "
        "elle remplit les trois conditions de la tâche sans code. Les issues "
        "fermées en \"not planned\" ou \"duplicate\" sont listées à part.",
        "Une PR d'un autre dépôt. Le fait que le lien de preuve ouvre bien le "
        "bon document. Une fermeture en \"not planned\" utilisée pour cacher "
        "un travail fait : la liste à part sert à le vérifier à la main.",
    ),
}


# --------------------------------------------------------------------------
# Read only access to gh
# --------------------------------------------------------------------------

class GhError(RuntimeError):
    pass


class ReadOnlyError(RuntimeError):
    pass


READ_COMMANDS = {
    ("issue", "list"),
    ("pr", "list"),
    ("project", "item-list"),
    ("project", "field-list"),
}
API_EXTRA_FLAGS = {"--paginate", "--slurp"}


def check_read_only(args: list[str]) -> None:
    """Raise ReadOnlyError unless args is a read only gh command."""
    if not args:
        raise ReadOnlyError("empty gh command")
    if args[0] == "api":
        if len(args) < 4 or args[1:3] != ["--method", "GET"]:
            raise ReadOnlyError("gh api must be called as: api --method GET <endpoint>")
        endpoint = args[3]
        if endpoint.startswith("-") or endpoint.lstrip("/").startswith("graphql"):
            raise ReadOnlyError(f"endpoint refused: {endpoint}")
        extra = set(args[4:]) - API_EXTRA_FLAGS
        if extra:
            raise ReadOnlyError(f"flags refused: {sorted(extra)}")
        return
    if tuple(args[:2]) not in READ_COMMANDS:
        raise ReadOnlyError(f"command refused: gh {' '.join(args[:2])}")


def run_gh(args: list[str]):
    check_read_only(args)
    proc = subprocess.run(["gh", *args], capture_output=True, text=True)
    if proc.returncode != 0:
        raise GhError(f"gh {' '.join(args)}: {proc.stderr.strip()}")
    out = proc.stdout.strip()
    return json.loads(out) if out else None


def api_get(endpoint: str, paginate: bool = True):
    args = ["api", "--method", "GET", endpoint]
    if not paginate:
        return run_gh(args)
    pages = run_gh(args + ["--paginate", "--slurp"]) or []
    items = []
    for page in pages:
        items.extend(page if isinstance(page, list) else [page])
    return items


# --------------------------------------------------------------------------
# Collection: gh output -> normalized data
# --------------------------------------------------------------------------

def parse_dt(value):
    if not value:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def login_of(event: dict) -> str:
    return (event.get("user") or event.get("actor") or {}).get("login", "")


def new_issue(number, title, state, created, author, url="", state_reason=None,
              closed=None, assignees=(), labels=()):
    return {
        "number": number, "title": title, "state": state,
        "state_reason": state_reason, "created": created, "closed": closed,
        "author": author, "assignees": list(assignees), "labels": list(labels),
        "url": url,
        # filled from the timeline
        "comments": [],        # {"at", "login", "body"}
        "closes": [],          # {"at", "login", "commit", "reason"}
        "status_changes": [],  # datetimes
        "board_moves": [],     # {"at", "event", "login"}
        "pr_xrefs": set(),     # PR numbers that cross-reference the issue
        "referenced": [],      # {"at", "sha"}
        "parent": None,        # parent issue number (sub-issue), same repo
    }


def new_pr(number, title, body, state, created, author, url="", closed=None,
           merged=None, closing=()):
    return {
        "number": number, "title": title, "body": body or "", "state": state,
        "created": created, "closed": closed, "merged": merged,
        "author": author, "url": url, "closing": set(closing),
        "commits": [], "comments": [], "reviews": [], "status_changes": [],
    }


def new_commit(sha, message, author_date, committer_date, login):
    return {"sha": sha, "message": message, "author_date": author_date,
            "committer_date": committer_date, "login": login, "where": set()}


def apply_issue_events(issue: dict, events: list, repo: str) -> None:
    for ev in events:
        kind = ev.get("event")
        at = parse_dt(ev.get("created_at"))
        if kind == "commented":
            issue["comments"].append({"at": at, "login": login_of(ev), "body": ev.get("body") or ""})
        elif kind == "closed":
            issue["closes"].append({
                "at": at, "login": login_of(ev), "commit": ev.get("commit_id"),
                "reason": (ev.get("state_reason") or "").upper() or None,
            })
        elif kind == "project_v2_item_status_changed":
            issue["status_changes"].append(at)
        elif kind in ("added_to_project_v2", "removed_from_project_v2"):
            issue["board_moves"].append({"at": at, "event": kind, "login": login_of(ev)})
        elif kind == "cross-referenced":
            src = (ev.get("source") or {}).get("issue") or {}
            same_repo = (src.get("repository") or {}).get("full_name", "").lower() == repo.lower()
            if src.get("pull_request") and same_repo:
                issue["pr_xrefs"].add(src["number"])
        elif kind == "referenced" and ev.get("commit_id"):
            issue["referenced"].append({"at": at, "sha": ev["commit_id"]})
        elif kind in ("parent_issue_added", "parent_issue_removed"):
            # Timeline events are chronological: the last one wins.
            parent = ev.get("parent_issue") or {}
            same_repo = (parent.get("repository") or {}).get("full_name", "").lower() == repo.lower()
            issue["parent"] = parent.get("number") if kind == "parent_issue_added" and same_repo else None


def collect(repo: str, owner: str, number: int, log) -> dict:
    log("issues")
    issues = {}
    for i in run_gh(["issue", "list", "-R", repo, "--state", "all", "--limit", "5000", "--json",
                     "number,title,state,stateReason,createdAt,closedAt,assignees,labels,author,url"]):
        issues[i["number"]] = new_issue(
            i["number"], i["title"], i["state"], parse_dt(i["createdAt"]),
            (i.get("author") or {}).get("login", ""), url=i.get("url", ""),
            state_reason=(i.get("stateReason") or "").upper() or None,
            closed=parse_dt(i.get("closedAt")),
            assignees=[a["login"] for a in i.get("assignees") or []],
            labels=[lb["name"] for lb in i.get("labels") or []],
        )

    log("pull requests")
    prs = {}
    owner_login, repo_name = repo.split("/", 1)
    for p in run_gh(["pr", "list", "-R", repo, "--state", "all", "--limit", "5000", "--json",
                     "number,title,body,state,createdAt,closedAt,mergedAt,author,closingIssuesReferences,url"]):
        closing = set()
        for ref in p.get("closingIssuesReferences") or []:
            r = ref.get("repository") or {}
            if not r or (r.get("name", "").lower() == repo_name.lower()
                         and (r.get("owner") or {}).get("login", "").lower() == owner_login.lower()):
                closing.add(ref["number"])
        prs[p["number"]] = new_pr(
            p["number"], p["title"], p.get("body"), p["state"], parse_dt(p["createdAt"]),
            (p.get("author") or {}).get("login", ""), url=p.get("url", ""),
            closed=parse_dt(p.get("closedAt")), merged=parse_dt(p.get("mergedAt")), closing=closing,
        )

    log("board")
    board = []
    raw_board = run_gh(["project", "item-list", str(number), "--owner", owner,
                        "--limit", "5000", "--format", "json"]) or {}
    for it in raw_board.get("items", []):
        c = it.get("content") or {}
        board.append({
            "type": c.get("type") or "DraftIssue", "number": c.get("number"),
            "repo": c.get("repository") or "", "status": it.get("status") or "",
            "title": it.get("title") or c.get("title") or "",
        })

    commits = {}

    def add_commit(raw: dict, where: str) -> str:
        sha = raw["sha"]
        if sha not in commits:
            info = raw["commit"]
            commits[sha] = new_commit(
                sha, info.get("message", ""), parse_dt(info["author"]["date"]),
                parse_dt(info["committer"]["date"]),
                (raw.get("author") or {}).get("login") or info["author"].get("name", "?"),
            )
        commits[sha]["where"].add(where)
        return sha

    log("branches and commits")
    branches = [b["name"] for b in api_get(f"repos/{repo}/branches?per_page=100")]
    for name in branches:
        for raw in api_get(f"repos/{repo}/commits?sha={quote(name, safe='')}&per_page=100"):
            add_commit(raw, name)

    log("pull request commits and timelines")

    def pr_details(n):
        return (n, api_get(f"repos/{repo}/pulls/{n}/commits?per_page=100"),
                api_get(f"repos/{repo}/issues/{n}/timeline?per_page=100"))

    with ThreadPoolExecutor(max_workers=6) as pool:
        for n, raw_commits, events in pool.map(pr_details, list(prs)):
            p = prs[n]
            p["commits"] = [add_commit(rc, f"PR #{n}") for rc in raw_commits]
            for ev in events:
                kind = ev.get("event")
                if kind == "commented":
                    p["comments"].append((parse_dt(ev.get("created_at")), login_of(ev)))
                elif kind == "reviewed" and ev.get("submitted_at"):
                    p["reviews"].append((parse_dt(ev["submitted_at"]), login_of(ev)))
                elif kind == "project_v2_item_status_changed":
                    p["status_changes"].append(parse_dt(ev.get("created_at")))

    log("issue timelines")

    def timeline(n):
        return n, api_get(f"repos/{repo}/issues/{n}/timeline?per_page=100")

    with ThreadPoolExecutor(max_workers=6) as pool:
        for n, events in pool.map(timeline, list(issues)):
            apply_issue_events(issues[n], events, repo)

    # Commits only known through a "referenced" event (deleted branch, fork...).
    for issue in issues.values():
        for ref in issue["referenced"]:
            if ref["sha"] not in commits:
                try:
                    add_commit(api_get(f"repos/{repo}/commits/{ref['sha']}", paginate=False), "référencé")
                except GhError as err:
                    log(f"commit {ref['sha'][:7]} not readable: {err}")

    return {"repo": repo, "issues": issues, "prs": prs, "commits": commits,
            "board": board, "branches": branches}


# --------------------------------------------------------------------------
# Analysis: pure functions on the normalized data
# --------------------------------------------------------------------------

@dataclass
class Finding:
    rule: int
    kind: str            # "issue" or "pr"
    number: int
    title: str
    owners: list
    owner_note: str
    fixers: list
    proof: str


def is_bot(login: str) -> bool:
    return (login or "").endswith("[bot]")


def issue_refs(text: str, valid, repo: str | None = None) -> set:
    """Issue numbers cited as #n (or owner/repo#n, or an issue URL) in text."""
    text = text or ""
    found = {int(m) for m in SHORT_REF_RE.findall(text)}
    if repo:
        long_ref = re.compile(re.escape(repo) + r"(?:#|/issues/)(\d+)\b", re.IGNORECASE)
        found |= {int(m) for m in long_ref.findall(text)}
    return found & set(valid)


def person(login: str) -> str:
    return f"{TEAM[login]} ({login})" if login in TEAM else (login or "inconnu")


def fmt(dt) -> str:
    return dt.astimezone(LOCAL_TZ).strftime("%d/%m/%Y %H:%M") if dt else "aucun"


def fmt_duration(td: timedelta) -> str:
    minutes = int(abs(td.total_seconds()) // 60)
    days, rest = divmod(minutes, 1440)
    hours, mins = divmod(rest, 60)
    if days:
        return f"{days} j {hours} h" if hours else f"{days} j"
    if hours:
        return f"{hours} h {mins} min" if mins else f"{hours} h"
    return f"{mins} min"


def owners_of(issue: dict):
    if issue["assignees"]:
        return list(issue["assignees"]), ""
    return ([issue["author"]] if issue["author"] else []), "auteur de l'issue, aucun responsable assigné"


def linked_prs(data: dict) -> dict:
    issues, repo = data["issues"], data["repo"]
    links = {n: set() for n in issues}
    for p in data["prs"].values():
        refs = (p["closing"] & issues.keys()) | issue_refs(f"{p['title']}\n{p['body']}", issues, repo)
        for n in refs:
            links[n].add(p["number"])
    for n, issue in issues.items():
        links[n] |= {pr for pr in issue["pr_xrefs"] if pr in data["prs"]}
    return links


def concerning_commits(data: dict, links: dict) -> dict:
    """Issue number -> {sha: (commit, how it is tied to the issue)}."""
    issues, commits, repo = data["issues"], data["commits"], data["repo"]
    out = {n: {} for n in issues}
    for c in commits.values():
        for n in issue_refs(c["message"], issues, repo):
            out[n].setdefault(c["sha"], (c, f"son message cite #{n}"))
    for n, prs in links.items():
        for pr in sorted(prs):
            for sha in data["prs"][pr]["commits"]:
                if sha in commits:
                    out[n].setdefault(sha, (commits[sha], f"commit de la PR #{pr}"))
    for n, issue in issues.items():
        for ref in issue["referenced"]:
            if ref["sha"] in commits:
                out[n].setdefault(ref["sha"], (commits[ref["sha"]], "commit référencé dans l'issue"))
    return out


def pr_activity(p: dict, commits: dict) -> list:
    n = p["number"]
    acts = [(p["created"], f"PR #{n} ouverte")]
    if p["merged"]:
        acts.append((p["merged"], f"PR #{n} fusionnée"))
    elif p["closed"]:
        acts.append((p["closed"], f"PR #{n} fermée"))
    acts += [(commits[s]["committer_date"], f"commit {s[:7]} (PR #{n})") for s in p["commits"] if s in commits]
    acts += [(at, f"commentaire de {person(lg)} sur la PR #{n}") for at, lg in p["comments"] if not is_bot(lg)]
    acts += [(at, f"relecture de {person(lg)} sur la PR #{n}") for at, lg in p["reviews"] if not is_bot(lg)]
    return [a for a in acts if a[0]]


def issue_activity(n: int, data: dict, links: dict, concerning: dict) -> list:
    issue = data["issues"][n]
    acts = [(c["at"], f"commentaire de {person(c['login'])}") for c in issue["comments"] if not is_bot(c["login"])]
    acts += [(c["committer_date"], f"commit {c['sha'][:7]} ({how})") for c, how in concerning[n].values()]
    acts += [(r["at"], f"commit {r['sha'][:7]} référencé") for r in issue["referenced"]]
    for pr in links[n]:
        acts += pr_activity(data["prs"][pr], data["commits"])
    return [a for a in acts if a[0]]


def analyse(data: dict, now: datetime, threshold: timedelta, *, in_progress="In progress",
            product_owner="frver0x", no_code_label="sans-code", project_number=2) -> dict:
    issues, prs, commits, repo = data["issues"], data["prs"], data["commits"], data["repo"]
    links = linked_prs(data)
    concerning = concerning_commits(data, links)
    findings, watch, unchecked, not_planned, no_code_ok = [], [], [], [], []

    # Rule 1: "In progress" card without activity.
    for card in data["board"]:
        if card["status"] != in_progress:
            continue
        n = card["number"]
        same_repo = card["repo"].lower() == repo.lower()
        if card["type"] == "Issue" and same_repo and n in issues:
            item = issues[n]
            acts = issue_activity(n, data, links, concerning)
            owners, note = owners_of(item)
            kind = "issue"
        elif card["type"] == "PullRequest" and same_repo and n in prs:
            item = prs[n]
            acts = pr_activity(item, commits)
            owners, note, kind = [item["author"]], "auteur de la PR", "pr"
        else:
            unchecked.append(card)
            continue
        last = max(acts, key=lambda a: a[0]) if acts else None
        last_change = max(item["status_changes"]) if item["status_changes"] else None
        starts = [d for d in ((last[0] if last else None), last_change) if d]
        start = max(starts) if starts else item["created"]
        idle = now - start
        late = idle > threshold
        watch.append({"kind": kind, "number": n, "title": item["title"], "owners": owners,
                      "last": last, "last_change": last_change, "start": start,
                      "idle": idle, "deadline": start + threshold, "late": late})
        if late:
            last_txt = f"{last[1]} le {fmt(last[0])}" if last else "aucune"
            findings.append(Finding(
                1, kind, n, item["title"], owners, note, owners,
                f"dernière activité : {last_txt} ; dernier changement de colonne : {fmt(last_change)} ; "
                f"sans activité depuis {fmt_duration(idle)} (seuil {fmt_duration(threshold)})"))

    # Rule 2: open issue absent from the board.
    on_board = {c["number"] for c in data["board"]
                if c["type"] == "Issue" and c["repo"].lower() == repo.lower()}
    for n, issue in sorted(issues.items()):
        if issue["state"] != "OPEN" or n in on_board:
            continue
        moves = sorted(issue["board_moves"], key=lambda m: m["at"])
        if moves and moves[-1]["event"] == "removed_from_project_v2":
            history = f"retirée d'un board le {fmt(moves[-1]['at'])} par {person(moves[-1]['login'])}"
        elif moves:
            history = f"ajoutée à un board le {fmt(moves[-1]['at'])}, mais absente du board n°{project_number}"
        else:
            history = "jamais ajoutée à un board"
        if issue["parent"]:
            where = "sur le board" if issue["parent"] in on_board else "absente du board"
            history += f" ; sous-issue de #{issue['parent']} ({where})"
        owners, note = owners_of(issue)
        findings.append(Finding(2, "issue", n, issue["title"], owners, note, owners,
                                f"ouverte, créée le {fmt(issue['created'])} par {person(issue['author'])} ; {history}"))

    # Rule 3: PR that references no issue.
    for n, p in sorted(prs.items()):
        refs = (p["closing"] & issues.keys()) | issue_refs(f"{p['title']}\n{p['body']}", issues, repo)
        if refs:
            continue
        if p["merged"]:
            state = f"fusionnée le {fmt(p['merged'])}"
        elif p["closed"]:
            state = f"fermée sans fusion le {fmt(p['closed'])}"
        else:
            state = "encore ouverte"
        findings.append(Finding(3, "pr", n, p["title"], [p["author"]], "auteur de la PR", [p["author"]],
                                f"ouverte le {fmt(p['created'])} par {person(p['author'])}, {state} ; "
                                "aucun #n vers une issue dans le titre ou la description, aucune issue liée"))

    # Rule 4: issue created after the first commit that concerns it.
    for n, issue in sorted(issues.items()):
        if not concerning[n]:
            continue
        first, how = min(concerning[n].values(), key=lambda t: t[0]["author_date"])
        if first["author_date"] >= issue["created"]:
            continue
        owners, note = owners_of(issue)
        fixers = [first["login"]] if first["login"] else owners
        gap = issue["created"] - first["author_date"]
        findings.append(Finding(4, "issue", n, issue["title"], owners, note, fixers,
                                f"issue créée le {fmt(issue['created'])} ; premier commit {first['sha'][:7]} "
                                f"le {fmt(first['author_date'])} par {person(first['login'])} ({how}), "
                                f"soit {fmt_duration(gap)} avant"))

    # Rule 5: issue closed without PR, outside the no-code exception.
    for n, issue in sorted(issues.items()):
        if issue["state"] != "CLOSED":
            continue
        close = max(issue["closes"], key=lambda c: c["at"]) if issue["closes"] else None
        closer = close["login"] if close else ""
        reason = issue["state_reason"] or (close["reason"] if close else None)
        if reason in EXEMPT_REASONS:
            last_comment = max(issue["comments"], key=lambda c: c["at"]) if issue["comments"] else None
            not_planned.append({"number": n, "title": issue["title"], "closed": issue["closed"],
                                "closer": closer, "reason": reason,
                                "comment": last_comment["body"] if last_comment else ""})
            continue
        linked = sorted(links[n])
        if any(prs[pr]["merged"] for pr in linked):
            continue
        has_proof_link = any(URL_RE.search(c["body"]) for c in issue["comments"] if not is_bot(c["login"]))
        owners, note = owners_of(issue)
        if no_code_label in issue["labels"]:
            missing = []
            if closer != product_owner:
                missing.append(f"fermée par {person(closer)} et non par le Product Owner")
            if not has_proof_link:
                missing.append("aucun commentaire avec un lien vers la preuve")
            if not missing:
                no_code_ok.append({"number": n, "title": issue["title"], "closed": issue["closed"], "closer": closer})
                continue
            detail = f"label {no_code_label} présent, mais " + " ; ".join(missing)
        else:
            detail = "aucune PR fusionnée liée"
            if linked:
                detail += " (PR liées non fusionnées : " + ", ".join(f"#{pr}" for pr in linked) + ")"
            if close and close["commit"]:
                detail += f" ; fermée par le commit {close['commit'][:7]}"
            detail += f" ; pas de label {no_code_label}"
        fixers = owners or ([closer] if closer else [])
        findings.append(Finding(5, "issue", n, issue["title"], owners, note, fixers,
                                f"fermée le {fmt(issue['closed'])} par {person(closer)} ; {detail}"))

    return {"findings": findings, "watch": watch, "unchecked": unchecked,
            "not_planned": not_planned, "no_code_ok": no_code_ok}


# --------------------------------------------------------------------------
# Markdown report
# --------------------------------------------------------------------------

def md(text) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ").strip()


def ref(f: Finding) -> str:
    return f"PR #{f.number}" if f.kind == "pr" else f"#{f.number}"


def people(logins) -> str:
    return ", ".join(person(lg) for lg in logins) if logins else "personne"


def findings_table(findings: list) -> list:
    lines = ["| N° | Titre | Responsable | Preuve (dates) | À corriger par |", "|---|---|---|---|---|"]
    for f in findings:
        owner = people(f.owners) + (f", {f.owner_note}" if f.owner_note else "")
        lines.append(f"| {ref(f)} | {md(f.title)} | {md(owner)} | {md(f.proof)} | {md(people(f.fixers))} |")
    return lines


def render_report(data: dict, result: dict, *, now, mode, me, project_owner, project_number,
                  product_owner, no_code_label, in_progress, command="") -> str:
    issues, prs, board = data["issues"], data["prs"], data["board"]
    findings = result["findings"]
    mine = [f for f in findings if me in f.fixers]
    others = [f for f in findings if me not in f.fixers]
    threshold_txt = THRESHOLD_LABELS[mode]
    mode_txt = "sprint" if mode == "sprint" else "asynchrone"

    out = [f"# Audit du board du {now.astimezone(LOCAL_TZ).strftime('%d/%m/%Y')}", ""]
    out += [
        f"* Produit par `tools/board_audit/audit_board.py` le {fmt(now)} (heure de Paris), en lecture seule : "
        "rien n'a été modifié sur GitHub.",
        f"* Dépôt : `{data['repo']}`. Board : GitHub Projects n°{project_number} de `{project_owner}`.",
        f"* Mode : {mode_txt}, seuil d'inactivité de {threshold_txt}.",
        f"* Les écarts sont ceux de la section 10.8 du cahier des charges. {person(me)} corrige les siens "
        "et signale les autres à leur responsable.",
    ]
    if command:
        out.append(f"* Commande : `{command}`")
    out.append("")

    # What was analysed.
    n_open = sum(1 for i in issues.values() if i["state"] == "OPEN")
    by_status = {}
    for c in board:
        by_status[c["status"] or "sans colonne"] = by_status.get(c["status"] or "sans colonne", 0) + 1
    order = [s for s in BOARD_COLUMNS if s in by_status] + sorted(s for s in by_status if s not in BOARD_COLUMNS)
    by_type = {t: sum(1 for c in board if c["type"] == t) for t in ("Issue", "PullRequest", "DraftIssue")}
    n_merged = sum(1 for p in prs.values() if p["merged"])
    n_pr_open = sum(1 for p in prs.values() if p["state"] == "OPEN")
    out += [
        "## Ce qui a été analysé", "",
        "| Élément | Nombre | Détail |", "|---|---|---|",
        f"| Issues du dépôt | {len(issues)} | {n_open} ouvertes, {len(issues) - n_open} fermées |",
        f"| Cartes du board | {len(board)} | "
        + ", ".join(f"{s} : {by_status[s]}" for s in order)
        + f" ; {by_type['Issue']} issues, {by_type['PullRequest']} PR, {by_type['DraftIssue']} brouillons |",
        f"| Cartes \"{in_progress}\" contrôlées (règle 1) | {len(result['watch'])} | "
        f"{len(result['unchecked'])} non contrôlable(s) |",
        f"| Pull requests | {len(prs)} | {n_pr_open} ouvertes, {n_merged} fusionnées, "
        f"{len(prs) - n_pr_open - n_merged} fermées sans fusion |",
        f"| Commits examinés | {len(data['commits'])} | branches : {', '.join(data['branches']) or 'aucune'} ; "
        "plus les commits des PR |",
        "",
    ]

    # Summary per rule.
    out += ["## Synthèse des écarts", "",
            f"| Règle | Écarts | À corriger par {TEAM.get(me, me)} | À signaler aux autres |", "|---|---|---|---|"]
    for rule, title in RULE_TITLES.items():
        title = title if rule != 1 else f"{title} ({threshold_txt})"
        n_all = sum(1 for f in findings if f.rule == rule)
        n_mine = sum(1 for f in mine if f.rule == rule)
        out.append(f"| {rule}. {title} | {n_all} | {n_mine} | {n_all - n_mine} |")
    out.append(f"| **Total** | **{len(findings)}** | **{len(mine)}** | **{len(others)}** |")
    out.append("")

    def per_rule(block: list) -> list:
        lines = []
        if not block:
            return ["Aucun écart.", ""]
        for rule, title in RULE_TITLES.items():
            subset = [f for f in block if f.rule == rule]
            if not subset:
                continue
            lines += [f"### Règle {rule} : {title}", "", f"Correction attendue : {RULE_FIXES[rule]}", ""]
            lines += findings_table(subset) + [""]
        return lines

    out += [f"## Écarts à corriger par {TEAM.get(me, me)}", "",
            f"Ce sont les écarts où {person(me)} figure dans la colonne \"À corriger par\".", ""]
    out += per_rule(mine)
    out += ["## Écarts des autres membres, à signaler", "",
            f"{TEAM.get(me, me)} ne les corrige pas : il les signale à la personne de la colonne "
            "\"À corriger par\".", ""]
    out += per_rule(others)
    if others:
        out += ["### À signaler, par personne", ""]
        by_person = {}
        for f in others:
            for lg in f.fixers:
                by_person.setdefault(lg, []).append(f)
        for lg in sorted(by_person, key=person):
            items = by_person[lg]
            parts = []
            for rule in RULE_TITLES:
                refs = [ref(f) for f in items if f.rule == rule]
                if refs:
                    parts.append(f"règle {rule} : {', '.join(refs)}")
            out.append(f"* {person(lg)} : {' ; '.join(parts)}.")
        out.append("")

    # Rule 1 detail.
    out += [f"## Règle 1 : détail des cartes \"{in_progress}\"", "",
            "Le délai part de la plus récente des deux dates : dernière activité ou dernier changement "
            "de colonne. La dernière colonne indique quand la carte deviendra un écart si rien ne bouge.", ""]
    if result["watch"]:
        out += ["| N° | Titre | Responsable | Dernière activité | Dernier changement de colonne "
                "| Sans activité depuis | Devient un écart le |", "|---|---|---|---|---|---|---|"]
        for w in sorted(result["watch"], key=lambda w: w["deadline"]):
            last = f"{w['last'][1]} le {fmt(w['last'][0])}" if w["last"] else "aucune"
            num = f"PR #{w['number']}" if w["kind"] == "pr" else f"#{w['number']}"
            deadline = fmt(w["deadline"]) + (" (écart)" if w["late"] else "")
            out.append(f"| {num} | {md(w['title'])} | {md(people(w['owners']))} | {md(last)} | "
                       f"{fmt(w['last_change'])} | {fmt_duration(w['idle'])} | {deadline} |")
    else:
        out.append(f"Aucune carte \"{in_progress}\".")
    out.append("")

    # Information.
    out += ["## Pour information (non comptés comme écarts)", "",
            "### Issues fermées en \"not planned\" ou \"duplicate\"", "",
            "Elles sont hors règle 5 : elles n'ont pas été réalisées. À vérifier à la main qu'aucun travail "
            "n'a été fait dessus.", ""]
    if result["not_planned"]:
        out += ["| N° | Titre | Fermée le | Par | Raison | Dernier commentaire |", "|---|---|---|---|---|---|"]
        for x in result["not_planned"]:
            out.append(f"| #{x['number']} | {md(x['title'])} | {fmt(x['closed'])} | {md(person(x['closer']))} | "
                       f"{x['reason'].lower().replace('_', ' ')} | {md(x['comment'][:120]) or 'aucun'} |")
    else:
        out.append("Aucune.")
    out += ["", "### Exceptions \"tâche sans code\" acceptées", ""]
    if result["no_code_ok"]:
        out += ["| N° | Titre | Fermée le | Par |", "|---|---|---|---|"]
        for x in result["no_code_ok"]:
            out.append(f"| #{x['number']} | {md(x['title'])} | {fmt(x['closed'])} | {md(person(x['closer']))} |")
    else:
        out.append("Aucune.")
    out += ["", "### Cartes non contrôlées par la règle 1", ""]
    if result["unchecked"]:
        for c in result["unchecked"]:
            out.append(f"* {md(c['title'])} ({c['type']}, {c['repo'] or 'sans dépôt'})")
    else:
        out.append("Aucune.")
    out.append("")

    # No-code rule and limits.
    out += [
        "## Règle \"tâche sans code\"", "",
        "La section 10.5 du cahier des charges prévoit une exception pour les tâches sans code (devis, CR, "
        "RDV, audit, cahier des charges). Le script la reconnaît ainsi. Une issue fermée sans PR fusionnée "
        "n'est pas un écart si les trois conditions sont réunies :", "",
        f"1. elle porte le label `{no_code_label}` ;",
        f"2. elle a été fermée par le Product Owner, {person(product_owner)} ;",
        "3. un de ses commentaires contient un lien vers la preuve (document Drive, CR).", "",
        "S'il manque une condition, c'est un écart et la preuve dit laquelle. Les issues fermées en "
        "\"not planned\" ou \"duplicate\" ne sont pas des tâches terminées : elles sortent de la règle 5 "
        "et sont listées plus haut.", "",
        "Le label, le contrôle de la personne qui ferme et la sortie des issues \"not planned\" ou "
        "\"duplicate\" sont des choix de l'équipe : le cahier des charges ne les précise pas. Ils sont à "
        "valider en équipe, puis à présenter au client avec la question Q12 (section 21).", "",
        "## Limites des contrôles", "",
        "Une PR est \"liée\" à une issue si GitHub la relie à l'issue (mot-clé de fermeture ou panneau "
        "Development), si son titre ou sa description cite #n, ou si elle mentionne l'issue (référence "
        "croisée). Seules les PR du même dépôt comptent.", "",
        "| Règle | Ce que le script vérifie | Ce qu'il ne voit pas |", "|---|---|---|",
    ]
    for rule, (does, misses) in RULE_LIMITS.items():
        out.append(f"| {rule}. {RULE_TITLES[rule]} | {md(does)} | {md(misses)} |")
    out.append("")
    return "\n".join(out)


# --------------------------------------------------------------------------
# Self-test on fake data
# --------------------------------------------------------------------------

def _fake_data(now: datetime) -> dict:
    def ago(**kw):
        return now - timedelta(**kw)

    def comment(at, login, body="ok"):
        return {"at": at, "login": login, "body": body}

    def closed_by(at, login, reason="COMPLETED", commit=None):
        return {"at": at, "login": login, "commit": commit, "reason": reason}

    issues = {}

    def add(n, created, **kw):
        extra = {k: kw.pop(k) for k in ("comments", "closes", "status_changes", "board_moves") if k in kw}
        issue = new_issue(n, f"Issue {n}", kw.pop("state", "OPEN"), created, "Pierre3474",
                          assignees=kw.pop("assignees", ["Pierre3474"]), **kw)
        issue.update(extra)
        issues[n] = issue

    # Rule 1: last comment 3 days ago -> late in sprint mode only.
    add(1, ago(days=5), comments=[comment(ago(days=3), "NNNoak")], status_changes=[ago(days=4)])
    # Active card.
    add(2, ago(days=5), comments=[comment(ago(hours=1), "NNNoak")])
    # Rule 2: open, not on the board, removed from it.
    add(3, ago(days=1), assignees=["Pillar-Nebula"],
        board_moves=[{"at": ago(hours=20), "event": "added_to_project_v2", "login": "x"},
                     {"at": ago(hours=19), "event": "removed_from_project_v2", "login": "frver0x"}])
    apply_issue_events(issues[3], [
        {"event": "parent_issue_added", "created_at": "2026-11-26T10:00:00Z",
         "parent_issue": {"number": 2, "repository": {"full_name": DEFAULT_REPO}}},
    ], DEFAULT_REPO)
    # Rule 4: commit c4 cites #4 two hours before the issue exists.
    add(4, ago(hours=10))
    # Rule 5: closed by hand, no PR, no label.
    add(5, ago(days=2), state="CLOSED", state_reason="COMPLETED", closed=ago(days=1),
        closes=[closed_by(ago(days=1), "Pierre3474")])
    # No-code exception accepted.
    add(6, ago(days=2), state="CLOSED", state_reason="COMPLETED", closed=ago(days=1), labels=["sans-code"],
        comments=[comment(ago(days=1), "Pierre3474", "Preuve : https://drive.example/doc")],
        closes=[closed_by(ago(days=1), "frver0x")])
    # No-code label but closed by someone else than the PO -> rule 5.
    add(7, ago(days=2), state="CLOSED", state_reason="COMPLETED", closed=ago(days=1), labels=["sans-code"],
        comments=[comment(ago(days=1), "Pierre3474", "https://drive.example/doc")],
        closes=[closed_by(ago(days=1), "Pierre3474")])
    # Closed as not planned -> outside rule 5.
    add(8, ago(days=2), state="CLOSED", state_reason="NOT_PLANNED", closed=ago(days=1),
        closes=[closed_by(ago(days=1), "Pierre3474", "NOT_PLANNED")])
    # Closed by a merged PR -> compliant.
    add(9, ago(days=3), state="CLOSED", state_reason="COMPLETED", closed=ago(days=1),
        closes=[closed_by(ago(days=1), "frver0x", commit="m21")])
    # Rule 4 through a linked PR: PR 22 commit is older than the issue.
    add(10, ago(days=1))
    # Rule 1: only a bot comment, created 10 days ago -> late in both modes.
    add(11, ago(days=10), comments=[comment(ago(hours=1), "github-actions[bot]")])
    # Card moved into "In progress" one hour ago, no activity yet -> not late.
    add(12, ago(days=10), status_changes=[ago(hours=1)])

    prs = {
        21: new_pr(21, "feat: thing", "Closes #9", "MERGED", ago(days=2), "frver0x", merged=ago(days=1),
                   closed=ago(days=1)),
        22: new_pr(22, "wip", "no reference here", "OPEN", ago(hours=1), "NNNoak", closing={10}),
        23: new_pr(23, "docs", "follow-up of #21", "OPEN", ago(hours=2), "Pillar-Nebula"),
        24: new_pr(24, "colour #123456", "", "CLOSED", ago(hours=3), "Pierre3474", closed=ago(hours=2)),
    }
    prs[21]["commits"] = ["c21"]
    prs[22]["commits"] = ["c22"]
    commits = {
        "c4": new_commit("c4", "feat: start #4", ago(hours=12), ago(hours=12), "Pierre3474"),
        "c21": new_commit("c21", "feat: thing", ago(days=2), ago(days=2), "frver0x"),
        "c22": new_commit("c22", "wip", ago(days=2), ago(days=2), "NNNoak"),
    }
    board = [{"type": "Issue", "number": n, "repo": DEFAULT_REPO, "status": s, "title": f"Issue {n}"}
             for n, s in [(1, "In progress"), (2, "In progress"), (4, "Backlog"), (5, "Done"),
                          (10, "Backlog"), (11, "In progress"), (12, "In progress")]]
    board.append({"type": "DraftIssue", "number": None, "repo": "", "status": "In progress", "title": "Draft"})
    return {"repo": DEFAULT_REPO, "issues": issues, "prs": prs, "commits": commits,
            "board": board, "branches": ["main"]}


def self_test() -> int:
    now = datetime(2026, 11, 27, 15, 0, tzinfo=timezone.utc)
    checks = 0

    def expect(label, got, want):
        nonlocal checks
        checks += 1
        if got != want:
            raise AssertionError(f"{label}: got {sorted(got)}, expected {sorted(want)}")

    def rule(res, r):
        return {f.number for f in res["findings"] if f.rule == r}

    data = _fake_data(now)
    sprint = analyse(data, now, THRESHOLDS["sprint"])
    expect("rule 1 sprint", rule(sprint, 1), {1, 11})
    expect("rule 2", rule(sprint, 2), {3})
    expect("rule 3", rule(sprint, 3), {23, 24})
    expect("rule 4", rule(sprint, 4), {4, 10})
    expect("rule 5", rule(sprint, 5), {5, 7})
    expect("not planned listed", {x["number"] for x in sprint["not_planned"]}, {8})
    expect("no-code accepted", {x["number"] for x in sprint["no_code_ok"]}, {6})
    expect("draft card unchecked", {c["title"] for c in sprint["unchecked"]}, {"Draft"})
    expect("rule 2 shows the parent issue",
           {f.number for f in sprint["findings"] if f.rule == 2 and "sous-issue de #2 (sur le board)" in f.proof},
           {3})
    expect("rule 4 fixer is the commit author",
           {lg for f in sprint["findings"] if f.rule == 4 and f.number == 10 for lg in f.fixers}, {"NNNoak"})

    async_ = analyse(data, now, THRESHOLDS["async"])
    expect("rule 1 async", rule(async_, 1), {11})

    expect("refs", issue_refs("Closes #9, see &#39;x and abc#5 and #77", {5, 9, 77}), {9, 77})
    expect("long refs", issue_refs(f"{DEFAULT_REPO}#5 and https://github.com/{DEFAULT_REPO}/issues/9",
                                   {5, 9}, DEFAULT_REPO), {5, 9})

    refused = [["issue", "close", "1"], ["pr", "merge", "1"], ["project", "item-edit"],
               ["api", "repos/x/issues"], ["api", "--method", "POST", "repos/x/issues"],
               ["api", "--method", "GET", "graphql"], ["api", "--method", "GET", "repos/x", "-f", "a=b"]]
    for args in refused:
        checks += 1
        try:
            check_read_only(args)
        except ReadOnlyError:
            continue
        raise AssertionError(f"read only guard accepted: gh {' '.join(args)}")
    check_read_only(["api", "--method", "GET", "repos/x/issues?per_page=100", "--paginate", "--slurp"])
    checks += 1

    report = render_report(data, sprint, now=now, mode="sprint", me="Pierre3474", project_owner="frver0x",
                           project_number=2, product_owner="frver0x", no_code_label="sans-code",
                           in_progress="In progress")
    mine_part, others_part = report.split("## Écarts des autres membres", 1)
    checks += 1
    if "| #5 |" not in mine_part or "| #3 |" not in others_part.split("## Règle 1 : détail")[0]:
        raise AssertionError("report does not split own findings from the others")

    print(f"self-test OK ({checks} checks)")
    return 0


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def parse_now(value: str | None) -> datetime:
    if not value:
        return datetime.now(timezone.utc)
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return dt if dt.tzinfo else dt.replace(tzinfo=LOCAL_TZ)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Read only audit of the project board (CDC section 10.8).")
    ap.add_argument("--repo", default=DEFAULT_REPO)
    ap.add_argument("--project-owner", default="frver0x")
    ap.add_argument("--project-number", type=int, default=2)
    ap.add_argument("--mode", choices=sorted(THRESHOLDS), default="sprint",
                    help="sprint: 48 h inactivity threshold; async: 7 days")
    ap.add_argument("--now", help="reference date, ISO 8601 (naive = Europe/Paris); default: now")
    ap.add_argument("--out", help="Markdown report path; default: stdout")
    ap.add_argument("--me", default="Pierre3474", help="login whose findings are listed first")
    ap.add_argument("--product-owner", default="frver0x")
    ap.add_argument("--no-code-label", default="sans-code")
    ap.add_argument("--in-progress", default="In progress", help="name of the 'In progress' column")
    ap.add_argument("--self-test", action="store_true", help="check every rule on fake data and exit")
    args = ap.parse_args(argv)

    if args.self_test:
        return self_test()

    def log(msg):
        print(f"[audit] {msg}", file=sys.stderr)

    now = parse_now(args.now)
    try:
        data = collect(args.repo, args.project_owner, args.project_number, log)
    except (GhError, ReadOnlyError) as err:
        print(f"error: {err}", file=sys.stderr)
        return 2
    result = analyse(data, now, THRESHOLDS[args.mode], in_progress=args.in_progress,
                     product_owner=args.product_owner, no_code_label=args.no_code_label,
                     project_number=args.project_number)
    command = "python3 tools/board_audit/audit_board.py --mode " + args.mode + (f" --out {args.out}" if args.out else "")
    report = render_report(data, result, now=now, mode=args.mode, me=args.me,
                           project_owner=args.project_owner, project_number=args.project_number,
                           product_owner=args.product_owner, no_code_label=args.no_code_label,
                           in_progress=args.in_progress, command=command)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(report)
        log(f"report written to {args.out}")
    else:
        print(report)
    counts = {r: sum(1 for f in result["findings"] if f.rule == r) for r in RULE_TITLES}
    log("findings per rule: " + ", ".join(f"{r}={c}" for r, c in counts.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
