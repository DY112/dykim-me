#!/usr/bin/env python3
"""Builds the site into docs/ (what GitHub Pages serves) from the page bodies in src/.

Each page is src/<name>.html: the inside of <main>. This script wraps it in the shared head, bar and scripts,
fills in the search metadata, and writes sitemap.xml and robots.txt. Images, style.css, site.js and slider.html
live in docs/ already. Run: python3 build.py
"""
import json
from pathlib import Path

SITE = 'https://www.dykim.me'          # the address search engines should keep, whichever host serves the files
ROOT = Path(__file__).parent
ME = 'DongYoung Kim'

HEAD = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="author" content="DongYoung Kim">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{ogtype}">
<meta property="og:site_name" content="DongYoung Kim">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@dongyong0112">
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#121417" media="(prefers-color-scheme: dark)">
<link rel="icon" href="{R}img/logo.gif">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Lato:ital,wght@0,300;0,400;0,700;1,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{R}style.css">
<script type="application/ld+json">{ld}</script>
<script>
// before the first paint: the visitor's choice here (light, dark or system), and the theme it comes to
{{
  const m = localStorage.getItem('theme') || 'system', r = document.documentElement;
  r.dataset.mode = m; r.dataset.theme = m === 'system' ? (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light') : m;
}}
</script>
</head>
<body>
<header class="top">
  <a class="brand" href="{R}"><img src="{R}img/logo.gif" alt="" width="40" height="40">DongYoung Kim</a>
  <nav aria-label="Site">
    <a href="{R}"{cur_home}>Home</a>
    <div class="drop">
      <button type="button" aria-haspopup="true"{cur_proj}>Projects 🔍<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7.4 8.6 12 13.2l4.6-4.6L18 10l-6 6-6-6z"/></svg></button>
      <ul>
        <li><a href="{R}projects/lsmi/">LSMI</a></li>
        <li><a href="{R}projects/aid/">AID</a></li>
        <li><a href="{R}projects/ccmnet/">CCMNet</a></li>
        <li><a href="https://dy112.github.io/rawgen-page/">RawGen</a></li>
      </ul>
    </div>
    <a href="{R}gallery/"{cur_gal}>Gallery 📷</a>
    <div class="mode" role="group" aria-label="Colour mode">
      <button type="button" data-set="light" aria-label="Light" aria-pressed="false"><svg class="g-sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path class="rays" d="M12 2.5v2.3M12 19.2v2.3M2.5 12h2.3M19.2 12h2.3M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M5.3 18.7l1.6-1.6M17.1 6.9l1.6-1.6"/></svg></button>
      <button type="button" data-set="system" aria-label="Match this device" aria-pressed="false"><svg class="g-sys" viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="4.5" width="17" height="11.5" rx="2"/><path class="stand" d="M9 20h6M12 16v4"/></svg></button>
      <button type="button" data-set="dark" aria-label="Dark" aria-pressed="false"><svg class="g-moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/><path class="star" d="M17 4.2v2.6M15.7 5.5h2.6"/></svg></button>
    </div>
  </nav>
</header>

<main>
'''
TAIL = '''</main>
<script src="{R}site.js"></script>
</body>
</html>
'''

PERSON = {
    '@type': 'Person', '@id': SITE + '/#me', 'name': ME, 'alternateName': 'Dongyoung Kim', 'url': SITE + '/',
    'image': SITE + '/img/profile.png', 'jobTitle': 'Senior Research Scientist',
    'worksFor': {'@type': 'Organization', 'name': 'Samsung AI Center, Toronto', 'url': 'https://research.samsung.com/aicenter_toronto'},
    'alumniOf': {'@type': 'CollegeOrUniversity', 'name': 'Yonsei University'},
    'knowsAbout': ['Computational photography', 'Color constancy', 'White balance', 'Camera raw image generation', 'Deep learning'],
    'sameAs': ['https://scholar.google.co.kr/citations?user=7LmyboQAAAAJ', 'https://github.com/DY112', 'https://www.linkedin.com/in/dykim95/', 'https://x.com/dongyong0112'],
}


def paper(name, venue, year, authors, same):
    return {'@context': 'https://schema.org', '@type': 'ScholarlyArticle', 'headline': name, 'name': name, 'datePublished': str(year),
            'author': [{'@type': 'Person', 'name': a} for a in authors], 'publisher': {'@type': 'Organization', 'name': venue}, 'sameAs': same}


# path under the site, source body, title, description, picture for link previews, structured data, which bar entry is current
PAGES = [
    ('', 'home', f'{ME} | Senior Research Scientist, Samsung AI Center Toronto',
     'DongYoung Kim is a Senior Research Scientist at Samsung AI Center, Toronto, working on computational photography with deep learning: RawGen, CCMNet, AID, LSMI and other publications, experience and awards.',
     'img/profile.png', {'@context': 'https://schema.org', '@graph': [
         {'@type': 'WebSite', '@id': SITE + '/#site', 'url': SITE + '/', 'name': ME, 'author': {'@id': SITE + '/#me'}},
         {'@type': 'ProfilePage', 'url': SITE + '/', 'name': ME, 'mainEntity': {'@id': SITE + '/#me'}}, PERSON]}, 'home'),
    ('projects/lsmi/', 'lsmi', 'LSMI: Large Scale Multi-Illuminant Dataset (ICCV 2021) | ' + ME,
     'LSMI is a dataset of 7,486 images of more than 2,700 scenes lit by two or three illuminants, with pixel-wise ground truth illumination, for multi-illuminant white balance. ICCV 2021.',
     'img/lsmi/teaser.png', paper('Large Scale Multi-Illuminant (LSMI) Dataset for Developing White Balance Algorithm Under Mixed Illumination', 'ICCV', 2021,
                                  ['Dongyoung Kim', 'Jinwoo Kim', 'Seonghyeon Nam', 'Dongwoo Lee', 'Yeonkyung Lee', 'Nahyup Kang', 'Hyong-Euk Lee', 'ByungIn Yoo', 'Jae-Joon Han', 'Seon Joo Kim'],
                                  'https://openaccess.thecvf.com/content/ICCV2021/html/Kim_Large_Scale_Multi-Illuminant_LSMI_Dataset_for_Developing_White_Balance_Algorithm_ICCV_2021_paper.html'), 'proj'),
    ('projects/aid/', 'aid', 'AID: Attentive Illumination Decomposition for Multi-Illuminant White Balancing (CVPR 2024) | ' + ME,
     'AID is a white balancing model built on slot attention: each slot stands for one illuminant, giving its chromaticity and weight map, which allows the lights in a photo to be edited one by one. CVPR 2024.',
     'img/aid/method.png', paper('Attentive Illumination Decomposition Model for Multi-Illuminant White Balancing', 'CVPR', 2024,
                                 ['Dongyoung Kim', 'Jinwoo Kim', 'Junsang Yu', 'Seon Joo Kim'], 'https://arxiv.org/abs/2402.18277'), 'proj'),
    ('projects/ccmnet/', 'ccmnet', 'CCMNet: Calibrated Color Correction Matrices for Cross-Camera Color Constancy (ICCV 2025) | ' + ME,
     'CCMNet is a learning-based white balance method that works on cameras it was never trained on, using the color correction matrices already calibrated in each camera ISP. ICCV 2025.',
     'img/ccmnet/teaser.png', paper('CCMNet: Leveraging Calibrated Color Correction Matrices for Cross-Camera Color Constancy', 'ICCV', 2025,
                                    ['Dongyoung Kim', 'Mahmoud Afifi', 'Dongyun Kim', 'Michael S. Brown', 'Seon Joo Kim'], 'https://arxiv.org/abs/2504.07959'), 'proj'),
    ('gallery/', 'gallery', 'Gallery | ' + ME, 'Photographs by DongYoung Kim: city skylines, bridges at night, forests and light trails.',
     'img/gallery/01.jpg', {'@context': 'https://schema.org', '@type': 'ImageGallery', 'name': 'Gallery', 'url': SITE + '/gallery/', 'author': {'@id': SITE + '/#me'}}, 'gal'),
]

CUR = ' aria-current="page"'
out = ROOT / 'docs'
for path, src, title, desc, image, ld, cur in PAGES:
    R = '../' * path.count('/')          # the way back to the site's top from this page, so it works at any address
    body = (ROOT / 'src' / f'{src}.html').read_text().replace('{R}', R)
    page = HEAD.format(title=title, desc=desc, url=f'{SITE}/{path}', ogtype='profile' if src == 'home' else 'article', image=f'{SITE}/{image}', R=R,
                       ld=json.dumps(ld, ensure_ascii=False), cur_home=CUR * (cur == 'home'), cur_proj=' class="here"' * (cur == 'proj'), cur_gal=CUR * (cur == 'gal'))
    (out / path).mkdir(parents=True, exist_ok=True)
    (out / path / 'index.html').write_text(page + body + TAIL.format(R=R))

# the old site's home address was /home: send it to the top
(out / 'home').mkdir(exist_ok=True)
(out / 'home' / 'index.html').write_text(f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><title>{ME}</title><link rel="canonical" href="{SITE}/">'
                                         '<meta http-equiv="refresh" content="0; url=../"></head><body><a href="../">DongYoung Kim</a></body></html>\n')
(out / '404.html').write_text(f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Page not found | {ME}</title>'
                              '<meta name="robots" content="noindex"><style>body{font:16px/1.6 Lato,sans-serif;margin:20vh auto;max-width:30rem;padding:0 1.5rem;color-scheme:light dark}</style></head>'
                              f'<body><h1>Page not found</h1><p>This address has no page. <a href="{SITE}/">Go to the home page</a>.</p></body></html>\n')
(out / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                 + ''.join(f'  <url><loc>{SITE}/{p[0]}</loc></url>\n' for p in PAGES) + '</urlset>\n')
(out / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
(out / 'CNAME').write_text('www.dykim.me\n')          # the address GitHub Pages serves this site at
(out / '.nojekyll').touch()
print('built', len(PAGES), 'pages into', out)
