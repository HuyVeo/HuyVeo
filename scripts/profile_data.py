"""Fetch the GitHub numbers the themed profiles need (full contribution history, streaks, repos) in one place."""
import datetime as dt
import os
from types import SimpleNamespace

from ninja_kit import graphql

REPO = ('name description stargazerCount forkCount pushedAt isFork isPrivate primaryLanguage { name color } '
        'defaultBranchRef { target { ... on Commit { history { totalCount } } } }')
MAIN_Q = f'''query($login: String!) {{ user(login: $login) {{
  createdAt databaseId followers {{ totalCount }} following {{ totalCount }}
  pullRequests(first: 1) {{ totalCount }}
  mergedPRs: pullRequests(states: MERGED) {{ totalCount }}
  openIssues: issues(states: OPEN) {{ totalCount }}
  closedIssues: issues(states: CLOSED) {{ totalCount }}
  repositoriesContributedTo(first: 1, contributionTypes: [COMMIT, ISSUE, PULL_REQUEST, REPOSITORY]) {{ totalCount }}
  repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, orderBy: {{field: PUSHED_AT, direction: DESC}}) {{ totalCount nodes {{ {REPO} }} }}
  pinnedItems(first: 6, types: REPOSITORY) {{ nodes {{ ... on Repository {{ {REPO} }} }} }}
  contributionsCollection {{
    totalCommitContributions restrictedContributionsCount totalPullRequestReviewContributions
    contributionCalendar {{ totalContributions weeks {{ contributionDays {{ date contributionCount contributionLevel }} }} }}
  }}
}} }}'''
YEAR_Q = '''query($login: String!, $from: DateTime!, $to: DateTime!) { user(login: $login) {
  contributionsCollection(from: $from, to: $to) { contributionCalendar { weeks { contributionDays { date contributionCount } } } } } }'''


def load(login=None):
    login = login or os.environ.get('PROFILE_USER', 'HuyVeo')
    now = dt.datetime.now(dt.timezone.utc)
    user = graphql(MAIN_Q, {'login': login})['user']
    created = dt.datetime.fromisoformat(user['createdAt'].replace('Z', '+00:00'))

    daymap = {}
    for year in range(created.year, now.year + 1):  # the API caps a range at one year
        start = max(created, dt.datetime(year, 1, 1, tzinfo=dt.timezone.utc))
        end = min(now, dt.datetime(year, 12, 31, 23, 59, 59, tzinfo=dt.timezone.utc))
        cal = graphql(YEAR_Q, {'login': login, 'from': start.isoformat(), 'to': end.isoformat()})
        for week in cal['user']['contributionsCollection']['contributionCalendar']['weeks']:
            for day in week['contributionDays']:
                daymap[dt.date.fromisoformat(day['date'])] = day['contributionCount']
    days = sorted(daymap)

    last = days[-1]  # no contribution *today* does not break the streak yet
    d = last if daymap[last] > 0 else last - dt.timedelta(days=1)
    cur = 0
    while daymap.get(d, 0) > 0:
        cur += 1
        d -= dt.timedelta(days=1)
    longest = run = 0
    for day in days:
        run = run + 1 if daymap[day] > 0 else 0
        longest = max(longest, run)

    cc = user['contributionsCollection']
    weeks = cc['contributionCalendar']['weeks']
    year_days = [x for w in weeks for x in w['contributionDays']]

    def commits_of(r):
        ref = r.get('defaultBranchRef') or {}
        return ((ref.get('target') or {}).get('history') or {}).get('totalCount', 0)

    repos = [r for r in user['repositories']['nodes'] if not r['isFork']]
    for r in repos + user['pinnedItems']['nodes']:
        r['commits'] = commits_of(r)
    return SimpleNamespace(
        login=login, now=now, created=created, user_id=user['databaseId'],
        daymap=daymap, days=days, total_all=sum(daymap.values()), streak=cur, longest=longest,
        active30=sum(1 for day in days[-30:] if daymap[day] > 0),
        active_all=sum(1 for day in days if daymap[day] > 0),
        weeks=weeks, year_days=year_days, total_year=cc['contributionCalendar']['totalContributions'],
        commits=cc['totalCommitContributions'] + cc['restrictedContributionsCount'],
        prs=user['pullRequests']['totalCount'], merged=user['mergedPRs']['totalCount'],
        reviews=cc['totalPullRequestReviewContributions'],
        issues=user['openIssues']['totalCount'] + user['closedIssues']['totalCount'],
        closed_issues=user['closedIssues']['totalCount'],
        repos=repos, repo_count=user['repositories']['totalCount'], pinned=user['pinnedItems']['nodes'],
        stars=sum(r['stargazerCount'] for r in repos), followers=user['followers']['totalCount'],
        contributed=user['repositoriesContributedTo']['totalCount'],
    )
