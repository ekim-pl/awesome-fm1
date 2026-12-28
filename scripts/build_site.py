"""Build the English GitHub Pages site."""
import json
import hashlib
import shutil
from html import escape
from pathlib import Path

if __package__:
    from .pages_template.scripts.pages_theme import THEME, document, translation
else:
    from pages_template.scripts.pages_theme import THEME, document, translation

PROTECTED_NAMES = r"\b(?:SMK-37(?: Pro| Elite)?|(?:M-VAVE )?FM-1(?: Flasher)?|DX7|SOL-1|V016|OPEN V01)\b"
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '_site'
REPO = 'https://github.com/ekim-pl/awesome-fm1'
FLASHER = 'https://ekim-pl.github.io/android-fm1-flasher'
BASE = 'https://ekim-pl.github.io/awesome-fm1'
GTM = '''<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  dataLayer.push({'gtm.start': new Date().getTime(), event: 'gtm.js'});
</script>
<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-NF88KSZP"></script>'''


def link(url, label, cls=''):
    return f'<a class="{cls}" href="{escape(url, quote=True)}">{escape(label)}</a>'


def icon_link(url, label, icon, cls=''):
    return f'<a class="{cls}" href="{escape(url, quote=True)}" aria-label="{escape(label, quote=True)}" title="{escape(label, quote=True)}"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{icon}</svg></a>'


ICONS = {
    'GitHub': '<path d="M9 19c-4 1-4-2-6-2m12 4v-3c0-1 .1-1.5-.5-2 3-.3 6-1.5 6-6a4.5 4.5 0 0 0-1.2-3.1A4 4 0 0 0 19.2 3S18 2.6 15 4.5a14 14 0 0 0-6 0C6 2.6 4.8 3 4.8 3a4 4 0 0 0-.1 3.9A4.5 4.5 0 0 0 3.5 10c0 4.5 3 5.7 6 6-.5.5-.6 1-.5 2v3"/>',
    'YouTube': '<rect x="2" y="5" width="20" height="14" rx="4"/><path d="m10 9 5 3-5 3Z"/>',
    'Instagram': '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".8" fill="currentColor"/>',
    'TikTok': '<path d="M14 3h3a5 5 0 0 0 5 5v3a8 8 0 0 1-5-1.7V16a6 6 0 1 1-6-6v3a3 3 0 1 0 3 3Z"/>',
    'Discord': '<path d="M7 5a19 19 0 0 1 10 0l1-2m-11 2L6 3M7 5C4 6 2 11 2 17l5 3 2-3m8-12c3 1 5 6 5 12l-5 3-2-3M6 16a15 15 0 0 0 12 0"/><circle cx="8" cy="12" r="1"/><circle cx="16" cy="12" r="1"/>',
}


def firmware_artwork(row, prefix):
    card = row.get('card') or ''
    if not card.startswith(f'{BASE}/images/'):
        return ''
    source = prefix + card.removeprefix(f'{BASE}/')
    return (f'<img class="firmware-artwork" src="{escape(source, quote=True)}" '
            'alt="" width="96" height="96" loading="lazy" decoding="async"> ')


def build():
    t = json.loads((ROOT / 'website/content.json').read_text(encoding='utf-8'))
    feeds = [(path.name, json.loads(path.read_text(encoding='utf-8'))['firmwares'])
             for path in sorted((ROOT / 'catalogs').glob('*.json'))]
    projects_without_download = []
    for filename, rows in feeds:
        if not rows:
            project = json.loads((ROOT / 'projects' / filename).read_text(encoding='utf-8'))
            if site := project['links'].get('site'):
                projects_without_download.append((site, project['name']))
    project_list = ''.join(
        f'<li><span translate="no" class="notranslate">{link(site, name)}</span>'
        f' · {escape(t["noRecommendedDownload"])}</li>'
        for site, name in projects_without_download
    )
    OUT.mkdir(exist_ok=True)
    shutil.copyfile(ROOT / 'website/style.css', OUT / 'style.css')
    for asset in ('translate.css', 'translate.js'):
        shutil.copyfile(THEME / 'assets' / asset, OUT / asset)
    shutil.copyfile(ROOT / 'catalog.json', OUT / 'catalog.json')
    if (ROOT / 'popularity.json').is_file():
        shutil.copyfile(ROOT / 'popularity.json', OUT / 'popularity.json')
    else:
        (OUT / 'popularity.json').unlink(missing_ok=True)
    shutil.copytree(ROOT / 'catalogs', OUT / 'catalogs', dirs_exist_ok=True)
    shutil.copytree(ROOT / 'official', OUT / 'official', dirs_exist_ok=True)
    (OUT / 'tfh').mkdir(exist_ok=True)
    shutil.copyfile(ROOT / 'tfh/catalog.json', OUT / 'tfh/catalog.json')
    (OUT / 'mutant').mkdir(exist_ok=True)
    shutil.copyfile(ROOT / 'mutant/catalog.json', OUT / 'mutant/catalog.json')
    (OUT / 'third-party').mkdir(exist_ok=True)
    shutil.copyfile(ROOT / 'third-party/catalog.json', OUT / 'third-party/catalog.json')
    for asset in ('logo.svg', 'favicon.ico', 'ekim-logo.webp'):
        shutil.copyfile(ROOT / 'assets/branding' / asset, OUT / asset)
    script_version = hashlib.sha256((OUT / 'translate.js').read_bytes()).hexdigest()[:12]
    translation_style_version = hashlib.sha256((OUT / 'translate.css').read_bytes()).hexdigest()[:12]
    style_version = hashlib.sha256((OUT / 'style.css').read_bytes()).hexdigest()[:12]
    logo_version = hashlib.sha256((OUT / 'logo.svg').read_bytes()).hexdigest()[:12]
    personal_logo_version = hashlib.sha256((OUT / 'ekim-logo.webp').read_bytes()).hexdigest()[:12]
    favicon_version = hashlib.sha256((OUT / 'favicon.ico').read_bytes()).hexdigest()[:12]
    shutil.copytree(ROOT / 'website/images', OUT / 'images', dirs_exist_ok=True)
    (OUT / '.nojekyll').touch()
    # Legacy links keep their fragments and select a language in the widget.
    for preferred in ('', 'en', 'pl', 'zh-CN'):
        prefix = '../' if preferred else ''
        firmware_list = ''.join(
            f'<li>{firmware_artwork(row, prefix)}<span translate="no" class="notranslate">{link(address, row["name"]) if address else escape(row["name"])}'
            f' · {escape(row["version"])}</span>'
            f'{" (" + escape(t["beta"]) + ")" if row.get("beta") else ""}'
            f' · {link(prefix + "catalogs/" + filename, t["standaloneFeed"])}</li>'
            for filename, rows in feeds for row in rows
            for address in [row.get("install") if "sha256" not in row else row.get("site")]
        ) + project_list
        language_control = translation(
            f"{prefix}translate.js?v={script_version}", preferred=preferred, protected_pattern=PROTECTED_NAMES,
        )
        head = f'''{GTM}<title>Awesome FM-1 — {escape(t['directory'])}</title><meta name="description" content="{escape(t['intro'], quote=True)}"><link rel="canonical" href="{BASE}/"><link rel="icon" href="{prefix}favicon.ico?v={favicon_version}" sizes="any"><link rel="stylesheet" href="{prefix}style.css?v={style_version}"><link rel="stylesheet" href="{prefix}translate.css?v={translation_style_version}"><meta name="theme-color" content="#121817">'''
        body = f'''<a class="skip" href="#main">{t['skip']}</a><header><a class="brand" translate="no" href="{prefix or './'}"><img src="{prefix}logo.svg?v={logo_version}" alt="" width="48" height="48"><span class="brand-name">AWESOME <span>FM-1</span></span></a><nav class="languages" aria-label="Choose language">
{language_control}</nav>{icon_link(REPO, 'GitHub', ICONS['GitHub'], 'github')}</header>
<main id="main"><section class="hero"><div><p class="kicker">{t['eyebrow']}</p><h1>{t['title']}</h1><p class="intro">{t['intro']}</p><div class="actions">{link('#catalog', t['directory'], 'button')}{link('#contribute', t['contribute'])}</div></div><div class="synth" translate="no" aria-hidden="true"><div class="synth-top">AWESOME FM-1 <span>COMMUNITY / 001</span></div><div class="display"><span>FIND YOUR NEXT SOUND</span><svg viewBox="0 0 400 120"><path d="M0 60H25L45 12 70 108 95 12 120 108 145 12 170 108 195 12 220 108 245 12 270 108 295 12 320 108 345 12 370 60H400"/></svg><b>FM—1</b></div><div class="knobs"><i></i><i></i><i></i><span>EXPLORE<br>CREATE<br>CONTRIBUTE</span></div></div></section>
<section class="companion"><p class="kicker">01 / FM-1 FLASHER</p><h2>{t['flasherTitle']}</h2><p>{t['flasherText']}</p><div class="links">{link(FLASHER + '/', t['flasherLink'])}{link('https://github.com/ekim-pl/android-fm1-flasher', t['flasherRepo'])}</div></section>
<section id="contribute" class="contribute"><div><p class="kicker">02 / PULL REQUEST</p><h2>{t['joinTitle']}</h2><p>{t['joinText']}</p>{link(REPO + '/blob/main/README.md#contributing', t['guidelines'], 'button')}</div><div><ol>{''.join('<li>' + escape(step) + '</li>' for step in t['steps'])}</ol><p class="note">{t['rules']}</p></div></section>
<section class="catalog" id="catalog"><h2>{t['catalogTitle']}</h2><p>{t['catalogText']}</p><ul>{firmware_list}</ul><p class="note">{t['verificationText']}</p><div class="links">{link(prefix + 'catalog.json', t['catalogLink'])}{link(REPO + '/blob/main/docs/firmware-repository.md', t['repositoryGuide'])}</div></section><section class="flasher-promo" aria-labelledby="flasher-promo-title"><img src="{prefix}images/flasher-en.png" alt="" width="1024" height="500" loading="lazy"><div><p class="kicker">04 / MOBILE APP</p><h2 id="flasher-promo-title">FM-1 Flasher</h2><p>{t['flasherCtaText']}</p>{link(FLASHER + '/', t['flasherLink'], 'button')}<div class="store-badges"><a href="https://ekim-pl.github.io/android-fm1-flasher/fdroid/repo/"><img alt="Get it on F-Droid" src="https://img.shields.io/badge/Get%20it%20on-F--Droid-1976D2?style=for-the-badge&amp;logo=fdroid&amp;logoColor=white"></a></div></div></section><section class="catalog"><p class="kicker">05 / EXPERIMENTAL CHANNELS</p><h2>{t['thirdTitle']}</h2><p>{t['thirdText']}</p><div class="links">{link(prefix + 'third-party/catalog.json', t['thirdLink'])}{link(REPO + '/blob/main/third-party/inventory.jsonl', t['inventoryLink'])}</div></section>
<section class="catalog" id="sources" aria-labelledby="sources-title">
<h2 id="sources-title">{escape(t['sourcesTitle'])}</h2>
<p>{escape(t['sourcesIntro'])}</p>
<ul>
<li><strong>The Firmware Hub (TFH) · Sven (zvenson).</strong> {escape(t['sourceHub'])} {link('https://thefirmwarehub.com/', 'The Firmware Hub')} · {link(prefix + 'tfh/catalog.json', 'JSON')} · {link('https://creativecommons.org/licenses/by/4.0/', 'CC BY 4.0')}</li>
<li><strong>Mutant Cloud · David Konsumer (konsumer).</strong> {escape(t['sourceMutant'])} {link('https://mutant.cloud/', 'Mutant Cloud')} · {link(prefix + 'mutant/catalog.json', 'JSON')} · {link('https://mutant.cloud/catalog.json', t['mutantLink'])}</li>
<li><strong>M-VAVE.</strong> {escape(t['sourceMvave'])} {link('https://open.m-vave.com/', 'M-VAVE OPEN')} · {link(prefix + 'official/mvave-open.json', 'OPEN JSON')} · {link(prefix + 'official/smk37-stock.json', 'V16 JSON')}</li>
<li><strong>2bbb · aroum.</strong> {escape(t['sourceDiscovery'])} {link('https://github.com/2bbb/fm1-firmware-collection', '2bbb')} · {link('https://github.com/aroum/fm1-custom-fw', 'aroum')}</li>
<li><strong>Julius Vitkauskas (jvitkauskas).</strong> {escape(t['sourceTools'])} {link('https://github.com/jvitkauskas/m-flasher', 'M-Flasher')} · {link('https://github.com/jvitkauskas/m-bootloader', 'm-bootloader')}</li>
</ul>
<p>{escape(t['sourcesThanks'])}</p>
<p>{link(REPO + '/blob/main/docs/firmware-repository.md#licensing-and-external-sources', t['sourcesGuide'])}</p>
</section></main><footer><span class="footer-brand" translate="no"><img src="{prefix}logo.svg?v={logo_version}" alt="" width="28" height="28">Awesome FM-1</span><p>{t['footer']} {link(REPO + '/blob/main/LICENSE.md', t['licenseLink'])}</p><nav class="footer-links" aria-label="{t['socialLabel']}"><a class="personal-site" href="https://ekim-pl.github.io/" aria-label="{escape(t['home'], quote=True)}" title="{escape(t['home'], quote=True)}"><img class="personal-site-logo" src="{prefix}ekim-logo.webp?v={personal_logo_version}" alt="" width="70" height="28" loading="lazy" decoding="async"></a>{icon_link('https://github.com/ekim-pl', t['githubProfile'], ICONS['GitHub'])}{icon_link('https://www.youtube.com/@ekim-pl', 'YouTube', ICONS['YouTube'])}{icon_link('https://www.instagram.com/ekimpl/', 'Instagram', ICONS['Instagram'])}{icon_link('https://www.tiktok.com/@ekim_pl', 'TikTok', ICONS['TikTok'])}{icon_link('https://discord.com/users/1422549758785880215', 'Discord', ICONS['Discord'])}</nav></footer>'''
        html = document('en', head, body)
        target = OUT / preferred
        target.mkdir(exist_ok=True)
        (target / 'index.html').write_text(html, encoding='utf-8')
    print(f'Built English site in {OUT}')


if __name__ == '__main__':
    build()
