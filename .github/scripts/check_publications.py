import os
import urllib.parse
import urllib.request
import json
from pathlib import Path

orcid = os.environ['ORCID']
query = urllib.parse.urlencode({'filter': f'author.orcid:{orcid},from_publication_date:2020-01-01', 'per-page': 100, 'sort': 'publication_date:desc'})
request = urllib.request.Request('https://api.openalex.org/works?' + query, headers={'User-Agent': 'yshan-geo-publication-check/1.0'})
with urllib.request.urlopen(request, timeout=30) as response:
    works = json.load(response)['results']
bib = Path('publications.bib').read_text(encoding='utf-8').lower()
homepage = Path('content/_index.md').read_text(encoding='utf-8').lower()
missing = []
for work in works:
    doi = (work.get('doi') or '').lower().replace('https://doi.org/', '')
    # The homepage representative list is maintained separately from BibTeX.
    # Treat a DOI found in either source as already represented.
    if doi and doi not in bib and doi not in homepage:
        source = (work.get('primary_location') or {}).get('source') or {}
        missing.append(f"- **{work.get('publication_year')}** {work.get('title','').strip()} — {source.get('display_name','')}; DOI: https://doi.org/{doi}")
lines = ['# Automated publication review', '', 'Source: OpenAlex matched to ORCID `0000-0002-6513-1189`.', '']
lines += missing or ['No new DOI-bearing works were found.']
Path('.github/publication-review.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
