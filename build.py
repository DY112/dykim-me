#!/usr/bin/env python3
"""Builds the site into docs/ (what GitHub Pages serves) from the page bodies in src/.

Each page is src/<name>.html: the inside of <main>. This script wraps it in the shared head, bar and scripts,
fills in the search metadata, and writes sitemap.xml and robots.txt. Images, style.css, site.js and slider.html
live in docs/ already. Run: python3 build.py
"""
import hashlib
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
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@dongyong0112">
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#1a1c20" media="(prefers-color-scheme: dark)">
<link rel="icon" type="image/png" href="{R}img/favicon.png"> <link rel="apple-touch-icon" href="{R}img/apple-touch-icon.png">
<link rel="preload" href="{R}fonts/hanken-grotesk.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{R}{style}">
<link rel="stylesheet" href="{R}{refine}">
<script type="application/ld+json">{ld}</script>
<script>
// before the first paint: the mode chosen here before (light, dark or system) and the theme it comes to
{{
  const s = localStorage.getItem('theme'), m = s === 'light' || s === 'dark' ? s : 'system', r = document.documentElement;
  r.dataset.mode = m; r.dataset.theme = m === 'system' ? (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light') : m;
}}
</script>
</head>
<body>
<header class="top">
  <a class="brand" href="{R}"><img src="{R}img/logo.gif" alt="" width="40" height="40">DongYoung Kim</a>
  <nav aria-label="Site" id="nav"><div class="navin">
    <a href="{R}"{cur_home}>Home</a>
    <div class="drop">
      <button type="button" aria-haspopup="true"{cur_proj}>Projects<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7.4 8.6 12 13.2l4.6-4.6L18 10l-6 6-6-6z"/></svg></button>
      <ul>
        <li><a href="{R}projects/lsmi/">LSMI</a></li>
        <li><a href="{R}projects/aid/">AID</a></li>
        <li><a href="{R}projects/ccmnet/">CCMNet</a></li>
        <li><a href="https://dy112.github.io/rawgen-page/">RawGen</a></li>
      </ul>
    </div>
    <a href="{R}gallery/"{cur_gal}>Gallery</a>
  </div></nav>
  <button type="button" class="theme" id="theme" aria-label="Colour mode"><svg viewBox="0 0 24 24" aria-hidden="true"><mask id="tm"><rect width="24" height="24" fill="#fff"/><circle class="cut" cx="6.5" cy="6.5" r="7" fill="#000"/></mask><g class="sys"><rect x="3.5" y="4.5" width="17" height="11.5" rx="2"/><path d="M9 20h6M12 16v4"/></g><g mask="url(#tm)"><circle class="orb" cx="12" cy="12" r="5"/></g><path class="rays" d="M12 1.8v2.4M12 19.8v2.4M1.8 12h2.4M19.8 12h2.4M4.8 4.8l1.7 1.7M17.5 17.5l1.7 1.7M4.8 19.2l1.7-1.7M17.5 6.5l1.7-1.7"/></svg></button>
  <button type="button" class="burger" id="burger" aria-label="Menu" aria-expanded="false" aria-controls="nav"><i></i><i></i><i></i></button>
</header>

<main>
'''
TAIL = '''</main>
<script src="{R}{js}"></script>
</body>
</html>
'''

PERSON = {
    '@type': 'Person', '@id': SITE + '/#me', 'name': ME, 'alternateName': ['Dongyoung Kim', 'Dong Young Kim', 'Dong-Young Kim'], 'url': SITE + '/',
    'image': SITE + '/img/profile.webp', 'jobTitle': 'Senior Research Scientist',
    'worksFor': {'@type': 'Organization', 'name': 'Samsung AI Center, Toronto', 'url': 'https://research.samsung.com/aicenter_toronto'},
    'alumniOf': {'@type': 'CollegeOrUniversity', 'name': 'Yonsei University'},
    'knowsAbout': ['Computational photography', 'Color constancy', 'White balance', 'Multi-illuminant white balance', 'Camera raw image generation', 'Reverse ISP', 'Image signal processor', 'Image quality assessment', 'Vision-language models', 'Deep learning'],
    'sameAs': ['https://scholar.google.co.kr/citations?user=7LmyboQAAAAJ', 'https://github.com/DY112', 'https://www.linkedin.com/in/dykim95/', 'https://x.com/dongyong0112'],
}


# every paper on the home page, for search engines: title, venue, year, where it can be read
PAPERS = [
    ('RawGen: Learning Camera Raw Image Generation', 'ECCV', 2026, 'https://arxiv.org/abs/2604.00093'),
    ('LIIFusion: Coarse-to-fine Framework for Generative MEF via Implicit Neural Representation', 'ECCV', 2026, 'https://arxiv.org/abs/2607.17611'),
    ('CCMNet: Leveraging Calibrated Color Correction Matrices for Cross-Camera Color Constancy', 'ICCV', 2025, SITE + '/projects/ccmnet/'),
    ('ORIDa: Object-centric Real-world Image Composition Dataset', 'CVPR', 2025, 'https://arxiv.org/abs/2506.08964'),
    ('ATTIQA: Generalizable Image Quality Feature Extractor using Attribute-aware Pretraining', 'ACCV', 2024, 'https://arxiv.org/abs/2406.01020'),
    ('Attentive Illumination Decomposition Model for Multi-Illuminant White Balancing', 'CVPR', 2024, SITE + '/projects/aid/'),
    ('Large Scale Multi-Illuminant (LSMI) Dataset for Developing White Balance Algorithm Under Mixed Illumination', 'ICCV', 2021, SITE + '/projects/lsmi/'),
]
WORKS = [{'@type': 'ScholarlyArticle', 'headline': n, 'name': n, 'datePublished': str(y), 'url': u, 'author': {'@id': SITE + '/#me'}, 'publisher': {'@type': 'Organization', 'name': v}} for n, v, y, u in PAPERS]


def paper(name, venue, year, authors, same):
    return {'@context': 'https://schema.org', '@type': 'ScholarlyArticle', 'headline': name, 'name': name, 'datePublished': str(year),
            'author': [{'@type': 'Person', 'name': a} for a in authors], 'publisher': {'@type': 'Organization', 'name': venue}, 'sameAs': same}


# path under the site, source body, title, description, picture for link previews, structured data, which bar entry is current
PAGES = [
    ('', 'home', f'{ME} | Senior Research Scientist, Samsung AI Center Toronto',
     'DongYoung Kim, Senior Research Scientist at Samsung AI Center, Toronto. Computational photography with deep learning: white balance, color constancy and camera raw image generation.',
     'img/og/home.jpg', {'@context': 'https://schema.org', '@graph': [
         {'@type': 'WebSite', '@id': SITE + '/#site', 'url': SITE + '/', 'name': ME, 'author': {'@id': SITE + '/#me'}},
         {'@type': 'ProfilePage', 'url': SITE + '/', 'name': ME, 'mainEntity': {'@id': SITE + '/#me'}}, PERSON, *WORKS]}, 'home'),
    ('projects/lsmi/', 'lsmi', 'LSMI: Large Scale Multi-Illuminant Dataset (ICCV 2021) | ' + ME,
     'LSMI is a dataset of 7,486 images of more than 2,700 scenes lit by two or three illuminants, with pixel-wise ground truth illumination, for multi-illuminant white balance. ICCV 2021.',
     'img/og/lsmi.jpg', paper('Large Scale Multi-Illuminant (LSMI) Dataset for Developing White Balance Algorithm Under Mixed Illumination', 'ICCV', 2021,
                                  ['Dongyoung Kim', 'Jinwoo Kim', 'Seonghyeon Nam', 'Dongwoo Lee', 'Yeonkyung Lee', 'Nahyup Kang', 'Hyong-Euk Lee', 'ByungIn Yoo', 'Jae-Joon Han', 'Seon Joo Kim'],
                                  'https://openaccess.thecvf.com/content/ICCV2021/html/Kim_Large_Scale_Multi-Illuminant_LSMI_Dataset_for_Developing_White_Balance_Algorithm_ICCV_2021_paper.html'), 'proj'),
    ('projects/aid/', 'aid', 'AID: Attentive Illumination Decomposition for Multi-Illuminant White Balancing (CVPR 2024) | ' + ME,
     'AID is a white balancing model built on slot attention: each slot stands for one illuminant, giving its chromaticity and weight map, which allows the lights in a photo to be edited one by one. CVPR 2024.',
     'img/og/aid.jpg', paper('Attentive Illumination Decomposition Model for Multi-Illuminant White Balancing', 'CVPR', 2024,
                                 ['Dongyoung Kim', 'Jinwoo Kim', 'Junsang Yu', 'Seon Joo Kim'], 'https://arxiv.org/abs/2402.18277'), 'proj'),
    ('projects/ccmnet/', 'ccmnet', 'CCMNet: Calibrated Color Correction Matrices for Cross-Camera Color Constancy (ICCV 2025) | ' + ME,
     'CCMNet is a learning-based white balance method that works on cameras it was never trained on, using the color correction matrices already calibrated in each camera ISP. ICCV 2025.',
     'img/og/ccmnet.jpg', paper('CCMNet: Leveraging Calibrated Color Correction Matrices for Cross-Camera Color Constancy', 'ICCV', 2025,
                                    ['Dongyoung Kim', 'Mahmoud Afifi', 'Dongyun Kim', 'Michael S. Brown', 'Seon Joo Kim'], 'https://arxiv.org/abs/2504.07959'), 'proj'),
    ('gallery/', 'gallery', 'Gallery | ' + ME, 'Photographs by DongYoung Kim: city skylines, bridges at night, forests and light trails.',
     'img/og/gallery.jpg', {'@context': 'https://schema.org', '@type': 'ImageGallery', 'name': 'Gallery', 'url': SITE + '/gallery/', 'author': {'@id': SITE + '/#me'}}, 'gal'),
]

CUR = ' aria-current="page"'
out = ROOT / 'docs'
# the stylesheets and the script are asked for with a stamp of their contents, so a new page never meets an older copy a browser has kept
STAMP = {n: f'{n}?v={hashlib.md5((out / n).read_bytes()).hexdigest()[:8]}' for n in ('style.css', 'refine.css', 'site.js')}
for path, src, title, desc, image, ld, cur in PAGES:
    R = '../' * path.count('/')          # the way back to the site's top from this page, so it works at any address
    body = (ROOT / 'src' / f'{src}.html').read_text().replace('{R}', R)
    page = HEAD.format(title=title, desc=desc, url=f'{SITE}/{path}', ogtype='profile' if src == 'home' else 'article', image=f'{SITE}/{image}', R=R,
                       ld=json.dumps(ld, ensure_ascii=False), style=STAMP['style.css'], refine=STAMP['refine.css'], cur_home=CUR * (cur == 'home'), cur_proj=' class="here"' * (cur == 'proj'), cur_gal=CUR * (cur == 'gal'))
    (out / path).mkdir(parents=True, exist_ok=True)
    (out / path / 'index.html').write_text(page + body + TAIL.format(R=R, js=STAMP['site.js']))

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
