"""Lightweight GitHub GraphQL helper used by profile_data.py."""
import json
import os
import urllib.request


def graphql(query, variables=None):
    token = os.environ.get('GITHUB_TOKEN', '')
    data = json.dumps({'query': query, 'variables': variables or {}}).encode()
    req = urllib.request.Request(
        'https://api.github.com/graphql',
        data=data,
        headers={
            'Authorization': f'bearer {token}',
            'Content-Type': 'application/json',
            'User-Agent': 'profile-updater',
        },
    )
    with urllib.request.urlopen(req) as resp:
        result = json.loads(resp.read())
    if 'errors' in result:
        raise RuntimeError(result['errors'])
    return result['data']
