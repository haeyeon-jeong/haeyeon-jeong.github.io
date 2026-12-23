#!/usr/bin/env python3
"""Build static, GitHub Pages-ready HTML from the data/ JSON files.
Run from any directory: python3 build.py
No third-party libraries required.
"""
from pathlib import Path
from html import escape
from urllib.parse import unquote, urlsplit
import json
import re

ROOT = Path(__file__).resolve().parent

def load(name):
    return json.loads((ROOT / 'data' / f'{name}.json').read_text(encoding='utf-8'))

def e(value):
    return escape(str(value), quote=True)

def url(value):
    if not value or not isinstance(value, str):
        raise ValueError('Invalid or empty URL')
    parsed = urlsplit(value)
    if parsed.scheme and parsed.scheme not in ('https', 'http', 'mailto'):
        raise ValueError(f'Unsupported URL: {value}')
    if value.startswith('//') or '\\' in value:
        raise ValueError(f'Invalid URL: {value}')
    return e(value)

def link(label, href, cls=''):
    parts = urlsplit(href)
    new_tab = parts.scheme in ('https', 'http') or parts.path.lower().endswith('.pdf')
    attributes = ' target="_blank" rel="noopener noreferrer"' if new_tab else ''
    return f'<a class="{e(cls)}" href="{url(href)}"{attributes}>{e(label)}</a>'

profile = load('profile')
projects = load('projects')
experience = load('experience')
skills = load('skills')
credentials = load('credentials')
all_ids = [p['id'] for p in projects]
if len(set(all_ids)) != len(all_ids):
    raise ValueError('Duplicate project ID')
if any(not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', pid) for pid in all_ids):
    raise ValueError('Project IDs must use lower-case letters, numbers and hyphens.')
published = sorted((p for p in projects if p.get('published', True)), key=lambda p: p.get('displayOrder', 999))
selected = [p for p in published if p.get('featured', False)]

def contacts(extra_class=''):
    return '<div class="contact-links '+e(extra_class)+'">' + ''.join(link(n, h, 'contact-link') for n,h in profile['contacts'].items()) + '</div>'

def header(page):
    nav = [('About', 'about-me'), ('Projects','projects'), ('Experience','experience'), ('Skills','skills'), ('Education','education'), ('Contact','contact')]
    links = []
    for title, anchor in nav:
        href = '#'+anchor if page=='home' else 'index.html#'+anchor
        current = ''
        if page=='projects' and anchor=='projects':
            href = 'projects.html'
            current=' aria-current="page"'
        elif page==anchor:
            href = '#'+anchor
            current=' aria-current="page"'
        links.append(f'<a href="{e(href)}"{current}>{e(title)}</a>')
    return f'<a class="skip-link" href="#main">Skip to content</a><header class="site-header"><div class="nav-inner"><a class="brand" href="index.html">{e(profile["name"])}</a><nav aria-label="Main navigation">{"".join(links)}</nav></div></header>'

def footer():
    return f'<footer class="site-footer" id="contact"><div class="wrap footer-inner"><div><h2>Contact</h2>{contacts()}</div><small>© 2026 {e(profile["name"])}</small></div></footer>'

def page(title, desc, path, body, tab):
    canonical = 'https://haeyeon-jeong.github.io/' + path
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)} | {e(profile['name'])}</title>
  <meta name="description" content="{e(desc)}">
  <link rel="canonical" href="{e(canonical)}">
  <meta property="og:title" content="{e(title)} | {e(profile['name'])}">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:url" content="{e(canonical)}">
  <meta property="og:type" content="website">
  <meta property="og:image" content="{url(profile['previewImage'])}">
  <link rel="stylesheet" href="css/style.css">
  <script src="js/main.js" defer></script>
</head>
<body>
  {header(tab)}
  <main id="main">
    {body}
  </main>
  {footer()}
</body>
</html>
'''

def tags(values):
    return '<ul class="tags" aria-label="Technologies">' + ''.join(f'<li>{e(v)}</li>' for v in values) + '</ul>'

LABELS = {'github':'GitHub','dashboard':'View Dashboard','demo':'Live Demo','video':'Demo Video','paper':'Paper','poster':'View Poster','slides':'View Slides','details':'Project Details','report':'Report'}

def industry(p):
    return p.get('industry') or 'Other'

def project_link_available(href):
    if not href:
        return False
    url(href)  # Validate the URL before rendering or using its path.
    parsed = urlsplit(href)
    if not parsed.scheme and parsed.path:
        target = ROOT / unquote(parsed.path.lstrip('/'))
        if not target.exists():
            print(f'Warning: local project link not found; omitted: {href}')
            return False
    return True

def card(p, show_image=True):
    cover = ''
    if show_image and p.get('image'):
        cover = f'<img class="project-image optional-image" src="{url(p["image"])}" alt="{e(p.get("imageAlt") or p["title"])}" loading="lazy" width="720" height="405">'
    award = f'<p class="award">{e(p["award"])}</p>' if p.get('award') else ''
    label = ' · '.join([industry(p)] + p['categories'])
    description = e(p["description"])
    for phrase in p.get("descriptionHighlights", []):
        if phrase:
            description = description.replace(
                e(phrase), f'<strong>{e(phrase)}</strong>'
            )
    links = ''.join(link(LABELS.get(k, k.replace('_',' ').title()), v, 'project-link') for k,v in p.get('links', {}).items() if project_link_available(v))
    links = f'<div class="project-links">{links}</div>' if links else ''
    return f'''<article class="project-card" id="{e(p["id"])}" data-categories="{e(json.dumps(p["categories"]))}" data-industry="{e(industry(p))}">
    {cover}<div class="card-body"><p class="category">{e(label)}</p><h3>{e(p["title"])}</h3>{award}
    <p class="project-description">{description}</p>{tags(p['technologies'])}{links}</div>
</article>'''

def project_grid(items, show_image=True):
    return '<div class="project-grid" id="project-grid">' + ''.join(card(p, show_image=show_image) for p in items) + '</div>'

def bullets_list(bullets):
    if not bullets:
        return ''
    return '<ul>' + ''.join(f'<li>{e(b)}</li>' for b in bullets) + '</ul>'

def experience_section():
    out = ['<section id="experience" class="section">', '<div class="section-heading"><h2>Professional Experience</h2></div>', '<div class="timeline">']
    for company in experience:
        company_name = link(company['company'], company['website']) if company.get('website') else e(company['company'])
        out.append(f'<article class="company"><div class="company-label"><h3>{company_name}</h3><p>{e(company["period"])}<br>{e(company["location"])}</p></div><div class="company-roles">')
        for role in company['roles']:
            unit = f'<span class="role-unit">{e(role["unit"])}</span>' if role.get('unit') else ''
            period = f'<p class="role-period">{e(role["period"])}</p>' if role.get('period') and role['period'] != company['period'] else ''
            summary = f'<p class="role-summary">{e(role["summary"])}</p>' if role.get('summary') else ''
            highlights = bullets_list(role.get('bullets', []))
            for group in role.get('groups', []):
                if group.get('bullets'):
                    highlights += f'<div class="role-group"><h5>{e(group["heading"])}</h5>{bullets_list(group["bullets"])}</div>'
            details = f'<details class="role-details"><summary>Role Highlights</summary><div class="role-highlights">{highlights}</div></details>' if highlights else ''
            out.append(f'<div class="role"><h4>{e(role["title"])}</h4>{unit}{period}{summary}{details}</div>')
        out.append('</div></article>')
    out.append('</div></section>')
    return ''.join(out)

def skills_section():
    out=['<section class="section" id="skills"><div class="section-heading"><h2>Tools &amp; Technologies</h2></div><div class="skills-grid">']
    for group in skills:
        items = ''.join(f'<li>{e(skill)}</li>' for skill in group['skills'])
        out.append(f'<div class="skill-group"><h3>{e(group["group"])}</h3><ul class="skill-list">{items}</ul></div>')
    out.append('</div></section>')
    return ''.join(out)

def education_section():
    out=['<section class="section" id="education"><div class="section-heading"><h2>Education &amp; Awards</h2></div><div class="education-grid">']
    for school in profile['education']:
        logo = f'<img class="school-logo optional-image" src="{url(school["logo"])}" alt="" width="64" height="64" loading="lazy">' if school.get('logo') else ''
        details = ''.join(f'<p>{e(s)}</p>' for s in school.get('details',[]))
        award = ''
        if school.get('award'):
            award = '<p class="award">' + (link(school['award'],school['awardUrl']) if school.get('awardUrl') else e(school['award'])) + '</p>'
        courses = f'<details><summary>Relevant coursework</summary><p>{e(school["coursework"])}</p></details>' if school.get('coursework') else ''
        out.append(f'<article class="education-card">{logo}<div><h3>{e(school["school"])}</h3><p class="degree">{e(school["degree"])}</p><p class="muted">{e(school["date"])} · {e(school["location"])}</p>{details}{award}{courses}</div></article>')
    out.append('</div></section>')
    return ''.join(out)

def credential_section():
    out=['<section class="section" id="credentials"><div class="section-heading"><h2>Certifications &amp; Professional Development</h2></div><div class="credentials-grid">']
    for cred in credentials:
        img = f'<img class="credential-image optional-image" src="{url(cred["image"])}" alt="" width="56" height="56" loading="lazy">' if cred.get('image') else ''
        date = ('Issued ' if cred['type']!='Course' else 'Completed ') + cred['issued'] if cred.get('issued') else ''
        expiry = (' · ' if date else '') + f'Expires {cred["expires"]}' if cred.get('expires') else ''
        dates = f'<p class="muted">{e(date + expiry)}</p>' if date or expiry else ''
        label = 'Course Completion' if cred['type'] == 'Course' else cred['type']
        credential_link = link('View Details', cred['url'], 'text-link') if cred.get('url') else ''
        out.append(f'<article class="credential">{img}<div><p class="category">{e(label)}</p><h3>{e(cred["name"])}</h3><p>{e(cred["issuer"])}</p>{dates}{credential_link}</div></article>')
    out.append('</div></section>')
    return ''.join(out)

def home():
    pic = f'<img class="profile-photo optional-image" src="{url(profile["photo"])}" alt="{e(profile["name"])}" width="240" height="240">' if profile.get('photo') else ''
    about = ''.join(f'<p>{e(p)}</p>' for p in profile['about'])
    return f'''
    <section class="hero"><div class="wrap hero-inner"><div class="hero-copy">
      <p class="location">{e(profile["location"])}</p>
      <h1>{e(profile["name"])}</h1><p class="headline">{e(profile["headline"])}</p>
      <div class="hero-actions"><a class="button primary" href="#projects">View Projects</a>{contacts()}</div>
    </div>{pic}</div></section>
    <div class="wrap">
      <section id="about-me" class="section about"><div class="section-heading"><h2>About Me</h2></div><div id="career-background" class="about-copy">{about}</div></section>
      <section id="projects" class="section"><div class="section-heading"><h2>Selected Projects</h2></div>{project_grid(selected)}<div class="section-end"><a href="projects.html" class="button">View All Projects</a></div></section>
      {experience_section()}{skills_section()}{credential_section()}{education_section()}
    </div>'''

def all_projects():
    preferred = ['Data Analytics','BI & Visualization','Forecasting','Machine Learning','NLP','Cloud & Data Engineering']
    existing = {c for p in published for c in p['categories']}
    categories = [c for c in preferred if c in existing] + sorted(existing.difference(preferred))
    filters = ['<button type="button" class="filter-btn active" data-filter="all" aria-pressed="true">All</button>']
    filters.extend(f'<button type="button" class="filter-btn" data-filter="{e(c)}" aria-pressed="false">{e(c)}</button>' for c in categories)
    industries = sorted({industry(p) for p in published})
    industry_options = '<option value="all">All Industries</option>' + ''.join(f'<option value="{e(name)}">{e(name)}</option>' for name in industries)
    return f'''<div class="wrap projects-page"><div class="page-heading"><a class="back-link" href="index.html">← Home</a><h1>All Projects</h1><p>Projects in data analytics, business intelligence, machine learning, and cloud computing.</p></div>
    <div class="project-controls" hidden><div class="filter-container" role="group" aria-label="Filter projects">{''.join(filters)}</div><div class="project-filter-row"><div class="industry-control"><label for="industry-filter">Industry</label><select id="industry-filter">{industry_options}</select></div><label class="search-label" for="project-search">Search projects</label><input id="project-search" type="search" placeholder="Search projects" autocomplete="off"></div></div>
    <p id="project-count" class="muted project-count" role="status">{len(published)} projects</p>
   {project_grid(published, show_image=False)}
    <p id="empty-results" hidden>No projects match your search. Try another category or keyword.</p>
    </div>'''

def write(name, content):
    (ROOT/name).write_text(content, encoding='utf-8')
    print(f'Generated {name}')

write('index.html', page('Portfolio','Data analytics, business intelligence, data engineering, and applied data science.', '', home(),'home'))
write('projects.html', page('All Projects','Data analytics, forecasting, machine learning, cloud and visualization projects.', 'projects.html', all_projects(),'projects'))
write('experience.html', page('Professional Experience','Professional experience in enterprise systems, technology research, and business analytics.', 'experience.html', '<div class="wrap legacy-page"><a class="back-link" href="index.html#experience">← Home</a>'+experience_section().replace('<h2>Professional Experience</h2>', '<h1>Professional Experience</h1>', 1)+'</div>','experience'))
write('skills.html', page('Skills & Credentials','Technical skills, certifications, and professional development.', 'skills.html', '<div class="wrap legacy-page"><a class="back-link" href="index.html#skills">← Home</a>'+skills_section().replace('<h2>Tools &amp; Technologies</h2>', '<h1>Tools &amp; Technologies</h1>', 1)+credential_section()+'</div>','skills'))
print(f'{len(published)} published projects, {len(selected)} selected, {len(projects)-len(published)} drafts.')
