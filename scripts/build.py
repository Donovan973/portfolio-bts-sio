#!/usr/bin/env python3
"""Génère les pages statiques du portfolio, sans dépendance externe."""

import hashlib
from html import escape
import json
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://donovanngvd.github.io/portfolio-bts-sio/"
EMAIL = "donovan.nguyen-van-danh@efrei.net"
LINKEDIN = "https://www.linkedin.com/in/donovan-nguyen-van-danh"
GITHUB = "https://github.com/donovanngvd"
# CV public généré par scripts/cv.py (sans téléphone).
CV = "documents/CV_Donovan_Nguyen_Van-Danh.pdf"
SOCIAL_IMAGE = "assets/images/portfolio-social.jpg"
# Jeton de la balise de vérification Google Search Console (propriété « Préfixe de l’URL » sur BASE).
# La balise n’est ajoutée qu’à l’accueil. À conserver : Google revérifie la propriété régulièrement.
GOOGLE_SITE_VERIFICATION = "iy_sTgwJNc_aoGXNgrweGdMqhwcRgYDcjn1IzXRCYZw"
SOCIAL_IMAGE_ALT = "Portfolio de Donovan Nguyen Van-Danh, systèmes, réseaux et sécurité informatique. BTS SIO SISR à l’EFREI Paris."
PAGES = json.loads((ROOT / "data/project-pages.json").read_text(encoding="utf-8"))
BY_SLUG = {page["slug"]: page for page in PAGES}
# Vignettes WebP produites par scripts/vignettes.py (Pillow) ; sans elles, l’original est affiché.
THUMBS_MANIFEST = ROOT / "assets/vignettes/manifest.json"
THUMBS = json.loads(THUMBS_MANIFEST.read_text(encoding="utf-8")) if THUMBS_MANIFEST.is_file() else {}
STALE_THUMBS = set()


def e(value):
    return escape(str(value), quote=True)


def icon(name):
    paths = {
        "download": '<path d="M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4"/>',
        "menu": '<path d="M4 6h16M4 12h16M4 18h16"/>',
        "server": '<rect x="3" y="3" width="18" height="7" rx="2"/><rect x="3" y="14" width="18" height="7" rx="2"/><path d="M7 6.5h.01M7 17.5h.01M11 6.5h6M11 17.5h6"/>',
        "network": '<rect x="9" y="2" width="6" height="6" rx="1"/><rect x="2" y="16" width="6" height="6" rx="1"/><rect x="16" y="16" width="6" height="6" rx="1"/><path d="M12 8v4M5 16v-4h14v4"/>',
        "shield": '<path d="m12 2 8 4v6c0 5-8 10-8 10S4 17 4 12V6l8-4Z"/><path d="m8 12 3 3 5-6"/>',
        "support": '<path d="M4 13v-2a8 8 0 0 1 16 0v2M20 17v2a2 2 0 0 1-2 2h-4"/><rect x="2" y="11" width="4" height="7" rx="2"/><rect x="18" y="11" width="4" height="7" rx="2"/>',
        "copy": '<rect x="8" y="8" width="12" height="13" rx="2"/><path d="M15 8V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h3"/>',
        "zoom": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 4 4M10.5 8v5M8 10.5h5"/>',
    }
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + paths[name] + '</svg>'


def tags(items):
    return '<ul class="tag-list" aria-label="Technologies et outils">' + ''.join(f'<li class="tag">{e(item)}</li>' for item in items) + '</ul>'


def image_dimensions(path):
    """Lit les dimensions PNG/JPEG pour réserver l’espace avant chargement."""
    data = (ROOT / path).read_bytes()
    if data.startswith(b'\x89PNG\r\n\x1a\n'):
        return int.from_bytes(data[16:20], 'big'), int.from_bytes(data[20:24], 'big')
    if data.startswith(b'\xff\xd8'):
        offset = 2
        while offset < len(data):
            if data[offset] != 0xff:
                offset += 1
                continue
            while offset < len(data) and data[offset] == 0xff:
                offset += 1
            marker = data[offset]
            offset += 1
            if marker in (0x01, *range(0xd0, 0xda)):
                continue
            length = int.from_bytes(data[offset:offset + 2], 'big')
            if marker in (0xc0, 0xc1, 0xc2, 0xc3, 0xc5, 0xc6, 0xc7, 0xc9, 0xca, 0xcb, 0xcd, 0xce, 0xcf):
                return int.from_bytes(data[offset + 5:offset + 7], 'big'), int.from_bytes(data[offset + 3:offset + 5], 'big')
            if length < 2:
                break
            offset += length
    raise ValueError(f"Dimensions de l’image non reconnues : {path}")


def file_size(path):
    """Taille lisible d’un document local, affichée avant le téléchargement."""
    size = (ROOT / path).stat().st_size
    if size >= 1024 * 1024:
        return f"{size / (1024 * 1024):.1f} Mo".replace(".", ",")
    return f"{max(1, round(size / 1024))} Ko"


def thumbnail(src):
    """Vignette à jour d’une capture, ou l’original si elle manque ou ne correspond plus."""
    entry = THUMBS.get(src)
    if (entry and (ROOT / entry["src"]).is_file()
            and entry["source_sha256"] == hashlib.sha256((ROOT / src).read_bytes()).hexdigest()):
        return entry["src"], entry["width"], entry["height"]
    STALE_THUMBS.add(src)
    return (src, *image_dimensions(src))


def proof_image(image):
    thumb, width, height = thumbnail(image['src'])
    return f'<figure class="proof"><a href="../{e(image["src"])}" data-lightbox data-caption="{e(image["caption"])}" aria-label="Agrandir : {e(image["alt"])}"><img src="../{e(thumb)}" alt="{e(image["alt"])}" width="{width}" height="{height}" loading="lazy" decoding="async"></a><figcaption>{e(image["caption"])}</figcaption></figure>'


def header(prefix="", home=False, academic=False):
    home_url = "index.html" if not home else "#accueil"
    section_base = "" if home else prefix + "index.html"
    current = ' aria-current="page"' if academic else ''
    return f'''
    <a class="skip-link" href="#contenu">Aller au contenu</a>
    <header class="site-header">
      <div class="container header-inner">
        <a class="brand" href="{prefix + home_url if not home else home_url}">
          <span class="brand-mark" aria-hidden="true">DN</span><span class="brand-label">Donovan Nguyen</span><span class="sr-only"> Van-Danh, accueil</span>
        </a>
        <button class="menu-toggle" type="button" data-menu-toggle aria-controls="primary-nav" aria-expanded="false">{icon('menu')}<span>Menu</span></button>
        <nav class="primary-nav" id="primary-nav" aria-label="Navigation principale">
          <a href="{section_base}#projets">Réalisations</a>
          <a href="{section_base}#competences">Compétences</a>
          <a href="{section_base}#parcours">Parcours</a>
          <a href="{prefix}espace-bts.html"{current}>Espace BTS</a>
          <a href="{section_base}#contact">Contact</a>
          <a class="button button-small" href="{prefix}{CV}">{icon('download')}Mon CV <span class="sr-only">au format PDF</span></a>
        </nav>
      </div>
    </header>'''


def footer(prefix=""):
    return f'''
    <footer class="site-footer">
      <div class="container footer-inner">
        <p>© 2026 Donovan Nguyen Van-Danh · BTS SIO SISR</p>
        <nav class="footer-links" aria-label="Liens de pied de page">
          <a href="{LINKEDIN}">LinkedIn</a><a href="{GITHUB}">GitHub</a><a href="{prefix}espace-bts.html">Espace BTS</a>
        </nav>
      </div>
    </footer>'''


def viewer():
    return '''
    <dialog class="image-viewer" id="image-viewer" aria-labelledby="viewer-title">
      <div class="viewer-toolbar"><p id="viewer-title">Capture du projet</p><button class="button button-small viewer-close" data-viewer-close type="button" autofocus>Fermer</button></div>
      <figure><img data-viewer-image alt=""><figcaption id="viewer-caption" data-viewer-caption></figcaption></figure>
    </dialog>'''


def document(title, description, body, path, *, home=False, academic=False, lightbox=False):
    prefix = "../" if path.startswith("projets/") else ""
    # Une 404 peut être servie sous n’importe quel chemin : racine du dépôt explicite.
    if path == "404.html":
        prefix = "/portfolio-bts-sio/"
    canonical = BASE + ("" if path == "index.html" else path)
    robots = "noindex" if path == "404.html" else "index, follow, max-image-preview:large"
    profile_markup = ""
    verification = f'\n  <meta name="google-site-verification" content="{e(GOOGLE_SITE_VERIFICATION)}">' if home and GOOGLE_SITE_VERIFICATION else ""
    if home:
        profile = {
            "@context": "https://schema.org",
            "@type": "ProfilePage",
            "@id": BASE + "#profil",
            "url": BASE,
            "name": "Portfolio de Donovan Nguyen Van-Danh",
            "description": description,
            "inLanguage": "fr-FR",
            "mainEntity": {
                "@type": "Person",
                "@id": BASE + "#donovan",
                "name": "Donovan Nguyen Van-Danh",
                "alternateName": "donovanngvd",
                "url": BASE,
                "description": "Étudiant en BTS SIO SISR à l’EFREI, à la recherche d’une alternance ou d’un poste en systèmes, réseaux et sécurité informatique.",
                "sameAs": [LINKEDIN, GITHUB],
            },
        }
        profile_json = json.dumps(profile, ensure_ascii=False).replace("<", "\\u003c")
        profile_markup = f'<script type="application/ld+json">{profile_json}</script>'
    return f'''<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#080f1c">
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}">
  <meta name="author" content="Donovan Nguyen Van-Danh">
  <meta name="robots" content="{robots}">{verification}
  <meta property="og:type" content="website">
  <meta property="og:locale" content="fr_FR">
  <meta property="og:site_name" content="Donovan Nguyen Van-Danh · Portfolio">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(description)}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{BASE + SOCIAL_IMAGE}">
  <meta property="og:image:secure_url" content="{BASE + SOCIAL_IMAGE}">
  <meta property="og:image:type" content="image/jpeg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{e(SOCIAL_IMAGE_ALT)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{e(title)}">
  <meta name="twitter:description" content="{e(description)}">
  <meta name="twitter:image" content="{BASE + SOCIAL_IMAGE}">
  <meta name="twitter:image:alt" content="{e(SOCIAL_IMAGE_ALT)}">
  <link rel="canonical" href="{canonical}">
  <link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="{prefix}assets/site.css">
  <script src="{prefix}script.js" defer></script>
  {profile_markup}
</head>
<body>
{header(prefix, home=home, academic=academic)}
{body}
{footer(prefix)}
{viewer() if lightbox else ''}
</body>
</html>
'''


def write(path, content):
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def project_card(slug, kicker, title, description, tools, categories, visual, featured=False):
    return f'''
    <article class="project-card{' featured-project' if featured else ''}" data-project-card data-categories="{categories}">
      <div class="card-visual" aria-hidden="true">{visual}</div>
      <div class="card-content">
        <span class="card-kicker">{kicker}</span>
        <h3><a href="projets/{slug}.html">{title}</a></h3>
        <p>{description}</p>
        {tags(tools)}
        <a class="card-link" href="projets/{slug}.html">Découvrir le projet<span class="sr-only"> : {e(title)}</span></a>
      </div>
    </article>'''


def home_page():
    teleo = project_card("teleo-group", "En entreprise · Stage 2026", "Téléo Group", "Mettre en ligne le site de l’entreprise et gérer son DNS, inventorier le réseau du bureau, préparer une segmentation par VLAN et configurer la téléphonie IP d’un client.", ["Cloudflare / DNS", "Nmap", "VLAN 802.1Q", "Téléphonie IP"], "entreprise reseaux", '<img src="assets/images/teleo.webp" alt="" width="1295" height="544" loading="lazy">', True)
    ad = project_card("tp-active-directory", "Laboratoire · Systèmes", "Un domaine Windows, de A à AD", "Organiser les comptes et les accès avec Active Directory, appliquer des GPO et vérifier les services depuis les postes clients.", ["Windows Server", "Active Directory", "GPO"], "systemes", '<img src="assets/images/active-directory.webp" alt="" width="941" height="610" loading="lazy">')
    terminal = '<div class="terminal-preview"><div class="terminal-top">debian · services web</div><div class="terminal-body"><span class="prompt">$</span> systemctl is-active apache2<br>active<br><span class="prompt">$</span> systemctl is-active mariadb<br>active<br><span class="comment"># Déployer, vérifier, documenter.</span></div></div>'
    linux = project_card("filrouge-sisr", "Laboratoire · Systèmes & sécurité", "Du serveur Linux à l’application web", "Déployer une application PHP et sa base MariaDB sur Debian, puis travailler sur les accès, le chiffrement et le filtrage.", ["Debian", "Apache / MariaDB", "UFW / TLS"], "systemes securite", terminal)
    network = project_card("tp-packet-tracer", "Laboratoire · Réseaux", "Des réseaux qui communiquent", "Construire des topologies, configurer DHCP et DNS, segmenter avec des VLAN et vérifier les échanges entre les machines.", ["Cisco Packet Tracer", "VLAN", "Routage"], "reseaux", '<img src="assets/images/reseau.webp" alt="" width="1200" height="629" loading="lazy">')
    packet = '<div class="packet-preview"><div class="packet-labels"><span>HTTP · échanges en clair</span><span>TLS · échanges chiffrés</span></div><img src="assets/images/mitm.webp" alt="" width="1200" height="179" loading="lazy"></div>'
    mitm = project_card("tp-mitm", "Laboratoire · Sécurité", "Voir ce que le réseau révèle", "Observer une interception dans un environnement de TP et comparer ce qui est visible dans les échanges HTTP et HTTPS.", ["Wireshark", "ARP", "HTTP / TLS"], "securite reseaux", packet)
    # Les outils listés sont tous repris des fiches de projets et du parcours.
    skills = [
        ("server", "Administrer des systèmes", "Linux et Windows Server, machines virtuelles, comptes, droits et services. Je m’appuie sur des configurations testées et documentées.", ["Windows Server 2019", "Active Directory", "GPO", "IIS", "Debian 12", "Apache / MariaDB", "VirtualBox"], "tp-active-directory", "Voir mon laboratoire Active Directory"),
        ("network", "Faire communiquer les équipements", "Adressage IP, DNS, DHCP, routage et VLAN. J’utilise Packet Tracer pour construire les topologies et vérifier la connectivité.", ["Cisco Packet Tracer", "Routage IPv4", "DHCP", "DNS", "VLAN / 802.1Q", "WPA2-Entreprise / RADIUS"], "tp-packet-tracer", "Explorer les travaux réseau"),
        ("shield", "Protéger et vérifier", "Une approche défensive : réduire ce qui est exposé, filtrer, chiffrer, puis vérifier que la protection fonctionne vraiment. Je pratique en laboratoire isolé et sur mes propres machines, jamais sur un système sans autorisation.", ["Wireshark", "Pare-feu UFW / firewalld", "SELinux", "HTTPS / TLS", "ModSecurity"], "tp-mitm", "Lire l’analyse HTTP et HTTPS"),
        ("support", "Accompagner et documenter", "Support Windows, qualification des demandes avec GLPI et restitution des manipulations. Mes stages complètent ces acquis au contact des utilisateurs.", ["GLPI", "Support Windows N1", "Gestion des demandes", "Trello"], "c7-gestion-incidents-glpi", "Consulter les preuves GLPI"),
    ]
    skill_html = ''.join(f'<div class="skill-row"><div class="skill-icon">{icon(i)}</div><div><h3>{e(t)}</h3><p>{e(p)}</p>{tags(tools)}<a href="projets/{slug}.html">{e(link)}</a></div></div>' for i, t, p, tools, slug, link in skills)
    body = f'''
    <main id="contenu">
      <section class="hero container" id="accueil" aria-labelledby="hero-title">
        <div class="hero-grid">
          <div class="hero-copy">
            <p class="availability">Ouvert à une alternance ou à un poste en systèmes et réseaux</p>
            <h1 id="hero-title">Donovan <span>Nguyen Van-Danh.</span></h1>
            <p class="hero-role">Systèmes, réseaux &amp; sécurité informatique.</p>
            <p class="hero-description">Étudiant en deuxième année de BTS SIO SISR à l’EFREI, j’apprends en configurant, en testant et en documentant. Voici les projets et les expériences qui construisent mon parcours.</p>
            <div class="button-row"><a class="button button-primary" href="#projets">Explorer mes réalisations</a><a class="button" href="{CV}">{icon('download')}Consulter mon CV</a></div>
          </div>
          <aside class="hero-project" aria-labelledby="hero-project-title">
            <div class="hero-project-kicker"><p class="eyebrow">Projet de formation</p>{icon('server')}</div>
            <h2 id="hero-project-title">Un domaine Windows<br><span>configuré et testé.</span></h2>
            <p class="hero-project-description">Comptes utilisateurs, stratégies de groupe et DNS.</p>
            <figure class="hero-proof">
              <a class="hero-proof-link" href="captures/active-directory/ou-utilisateurs.png" data-lightbox data-caption="Organisation des comptes du domaine efrei.local dans mon environnement de TP Active Directory." aria-label="Agrandir la capture de mon TP Active Directory">
                <span class="hero-proof-viewport"><img src="assets/images/active-directory.webp" alt="Console Active Directory du domaine efrei.local, avec les unités d’organisation et les utilisateurs du TP." width="941" height="610" fetchpriority="high" decoding="async"></span>
                <span class="hero-proof-zoom">{icon('zoom')}<span>Agrandir</span></span>
              </a>
              <figcaption>Extrait de mon TP · Domaine <span>efrei.local</span></figcaption>
            </figure>
            <a class="hero-project-link" href="projets/tp-active-directory.html">Découvrir le projet<span class="sr-only"> : Construire un domaine Active Directory</span></a>
          </aside>
        </div>
        <div class="profile-strip">
          <div class="profile-fact"><strong>BTS SIO · option SISR</strong><span>EFREI · Promotion 2025–2027</span></div>
          <div class="profile-fact"><strong>En deuxième année</strong><span>Objectif : alternance ou premier poste</span></div>
          <div class="profile-fact"><strong>Orly, Île-de-France</strong><span>Permis B</span></div>
        </div>
      </section>

      <section class="section container" id="projets" aria-labelledby="projects-title">
        <div class="section-heading"><div><p class="eyebrow">Réalisations sélectionnées</p><h2 id="projects-title">De la théorie<br>à la pratique.</h2></div><p>Un stage en entreprise et des laboratoires techniques. Pour chacun : le contexte, mes actions et les preuves du travail réalisé.</p></div>
        <div class="project-filters" data-project-filters hidden role="group" aria-label="Filtrer les réalisations">
          <button type="button" class="filter-button" data-filter="all" aria-pressed="true">Tout voir</button>
          <button type="button" class="filter-button" data-filter="entreprise" aria-pressed="false">En entreprise</button>
          <button type="button" class="filter-button" data-filter="systemes" aria-pressed="false">Systèmes</button>
          <button type="button" class="filter-button" data-filter="reseaux" aria-pressed="false">Réseaux</button>
          <button type="button" class="filter-button" data-filter="securite" aria-pressed="false">Sécurité</button>
        </div>
        <p class="sr-only" data-filter-status role="status" aria-live="polite"></p>
        <div class="projects-grid">{teleo}{ad}{linux}{network}{mitm}</div>
        <p class="project-footnote">Les réalisations du BTS et leurs documents sont également regroupés dans l’<a href="espace-bts.html">espace BTS</a>.</p>
      </section>

      <section class="section section-border" id="competences" aria-labelledby="skills-title">
        <div class="container skills-layout"><div class="skills-intro"><p class="eyebrow">Compétences en pratique</p><h2 id="skills-title">Apprendre.<br>Mettre en œuvre.<br>Expliquer.</h2><p>Je développe mes compétences à travers les projets de formation et mes expériences en entreprise. Chaque domaine renvoie à une réalisation concrète.</p><div class="about-note"><strong>Mon cadre en sécurité.</strong> Tous mes tests ont lieu sur mes machines ou dans des laboratoires prévus pour l’exercice, sur un réseau isolé. Accéder sans autorisation à un système est une infraction (article 323-1 du Code pénal) : mon objectif est de comprendre les attaques pour mieux protéger.</div></div><div>{skill_html}</div></div>
      </section>

      <section class="section section-border container" id="parcours" aria-labelledby="about-title">
        <div class="about-grid"><div class="about-copy" id="a-propos"><p class="eyebrow">Mon parcours</p><h2 id="about-title">Comprendre comment<br>tout fonctionne.</h2><p>Après un bac professionnel en systèmes numériques, j’ai poursuivi en BTS SIO, option Solutions d’infrastructure, systèmes et réseaux. J’aime partir d’un besoin concret, mettre en place une solution et comprendre ce qui se passe quand elle ne fonctionne pas comme prévu.</p><p>Je souhaite rejoindre une équipe informatique, en alternance ou sur un poste, pour participer à son travail quotidien et progresser en systèmes, réseaux et sécurité.</p><div class="about-note">En parallèle de mes études, mon emploi chez McDonald’s à l’aéroport d’Orly, depuis juillet 2024, m’apprend la rigueur, le travail d’équipe et le sens du service.</div></div>
          <div class="timeline">
            <article class="timeline-item"><p class="timeline-date">2025–2027 · Formation en cours</p><h3>BTS SIO, option SISR</h3><p>EFREI Paris, campus de Villejuif. Systèmes, réseaux, virtualisation et sécurité informatique.</p></article>
            <article class="timeline-item"><p class="timeline-date">9 novembre au 11 décembre 2026</p><h3>Téléo Group · Stage</h3><p>Intégrateur B2B en télécoms et informatique. Mise en ligne du site et gestion du DNS, inventaire du réseau et plan VLAN, téléphonie IP pour un client. <a href="projets/teleo-group.html">Découvrir le stage</a>.</p></article>
            <article class="timeline-item"><p class="timeline-date">Juillet–août 2026</p><h3>NAWFEL CORPORATION · Stage</h3><p>Support informatique N1 sur Windows, installation de postes et d’applications, comptes utilisateurs et suivi des demandes, dans le respect de la confidentialité des données.</p></article>
            <article class="timeline-item"><p class="timeline-date">2021–2024</p><h3>Bac pro Systèmes numériques, option RISC</h3><p>Lycée Touchard Washington, Le Mans. Premières expériences en maintenance, diagnostic et assistance informatique.</p></article>
          </div>
        </div>
      </section>

      <section class="container" id="synthese" aria-labelledby="academic-title"><div class="academic-banner"><div><p class="eyebrow">Formation &amp; documentation</p><h2 id="academic-title">Un espace dédié au BTS SIO.</h2><p>Fiches de réalisations, captures, documents de preuve et tableau de synthèse : les éléments du parcours de formation réunis au même endroit.</p></div><a class="button" href="espace-bts.html">Accéder à l’espace BTS</a></div></section>

      <section class="section container" id="contact" aria-labelledby="contact-title">
        <div class="contact-layout"><div class="contact-copy"><p class="eyebrow">Et pour la suite ?</p><h2 id="contact-title">Échangeons sur<br>votre besoin.</h2><p>Je recherche une alternance ou un poste pour progresser en systèmes, réseaux et sécurité. Vous souhaitez en savoir plus sur mon parcours ?</p></div>
          <div class="contact-details"><a class="contact-email" href="mailto:{EMAIL}">{EMAIL}</a><p>Basé à Orly · Mobilité en Île-de-France</p><div class="button-row"><a class="button button-primary" href="mailto:{EMAIL}">M’écrire</a><button class="button" type="button" data-copy-email data-email="{EMAIL}" hidden>{icon('copy')}Copier l’adresse</button></div><span class="copy-status" data-copy-status role="status" aria-live="polite"></span><div class="contact-socials"><a href="{LINKEDIN}">LinkedIn</a><a href="{GITHUB}">GitHub</a><a href="{CV}">Mon CV en PDF</a></div></div>
        </div>
      </section>
    </main>'''
    write("index.html", document("Donovan Nguyen Van-Danh | Portfolio Systèmes & Réseaux", "Étudiant en BTS SIO SISR à l’EFREI, Donovan Nguyen Van-Danh présente ses projets systèmes, réseaux et sécurité, et recherche une alternance ou un poste.", body, "index.html", home=True, lightbox=True))


def project_page(page):
    slug = page["slug"]
    is_teleo = slug == "teleo-group"
    nav_items = [("cadre", "Le projet"), *[(s["id"], s["title"]) for s in page["sections"]], ("resultats", "Résultats & acquis"), ("preuves", "Captures & preuves")]
    if page["documents"]:
        nav_items.append(("documents", "Liens & documents"))
    nav = ''.join(f'<a href="#{e(anchor)}">{e(title)}</a>' for anchor, title in nav_items)
    sections = []
    for section in page["sections"]:
        contents = ''.join(f'<p>{e(p)}</p>' for p in section["paragraphs"])
        if section.get("bullets"):
            contents += '<ul>' + ''.join(f'<li>{e(b)}</li>' for b in section["bullets"]) + '</ul>'
        if section.get("code"):
            contents += f'<pre><code>{e(section["code"])}</code></pre>'
        sections.append(f'<section class="prose-section" id="{e(section["id"])}"><h2>{e(section["title"])}</h2>{contents}</section>')
    gallery = ''.join(proof_image(g) for g in page["gallery"])
    docs = []
    for doc in page["documents"]:
        external = urlparse(doc["href"]).scheme in ("http", "https")
        href = doc["href"] if external else "../" + doc["href"]
        suffix = f' <span class="muted">(PDF, {file_size(doc["href"])})</span>' if not external and href.lower().endswith('.pdf') else ''
        docs.append(f'<a class="button" href="{e(href)}">{e(doc["label"])}{suffix}</a>')
    documents = '<section class="prose-section" id="documents"><h2>Liens &amp; documents</h2><div class="download-list">' + ''.join(docs) + '</div></section>' if docs else ''
    related = []
    for other_slug in page["related"]:
        other = BY_SLUG[other_slug]
        label = "Réalisation BTS" if other["kind"] == "evidence" else "Projet technique"
        related.append(f'<article class="related-card"><span class="eyebrow">{label}</span><h3><a href="{other_slug}.html">{e(other["title"])}</a></h3><p>{e(other["lead"])}</p><a class="card-link" href="{other_slug}.html">Consulter la réalisation<span class="sr-only"> : {e(other["title"])}</span></a></article>')
    context_label = "Stage en entreprise" if is_teleo else "Travail de formation"
    extra_meta = '<span>Terminé · 5 semaines</span>' if is_teleo else ''
    body = f'''
    <main id="contenu">
      <div class="page-hero"><div class="container">
        <nav class="breadcrumb" aria-label="Fil d’Ariane"><a href="../index.html">Accueil</a><span aria-hidden="true">/</span><a href="{'../espace-bts.html' if page['kind'] == 'evidence' else '../index.html#projets'}">{'Espace BTS' if page['kind'] == 'evidence' else 'Réalisations'}</a><span aria-hidden="true">/</span><span aria-current="page">{e('Téléo Group' if is_teleo else page['title'])}</span></nav>
        <p class="eyebrow">{e(page['eyebrow'])}</p><h1>{e(page['title'])}</h1><p class="page-lead">{e(page['lead'])}</p>
        <div class="page-meta"><span>{e(page['date'])}</span><span>{context_label}</span>{extra_meta}</div>{tags(page['tools'])}
      </div></div>
      <div class="container project-body"><nav class="project-nav" aria-label="Sommaire du projet"><p>Dans cette réalisation</p><div>{nav}</div></nav>
        <article class="project-article" aria-label="Détail de la réalisation">
          <section class="project-facts" id="cadre"><h2>Le projet en quelques mots</h2><dl><dt>Le contexte</dt><dd>{e(page['context'])}</dd><dt>L’objectif</dt><dd>{e(page['goal'])}</dd><dt>Mon rôle</dt><dd>{e(page['role'])}</dd></dl></section>
          {''.join(sections)}
          <section class="prose-section outcome-box" id="resultats"><h2>Ce que j’ai réalisé</h2><ul>{''.join(f'<li>{e(o)}</li>' for o in page['outcomes'])}</ul><h3>Ce que j’en retiens</h3><ul>{''.join(f'<li>{e(t)}</li>' for t in page['takeaways'])}</ul></section>
          <section class="prose-section" id="preuves"><h2>Captures &amp; preuves</h2><p class="gallery-hint">Sélectionnez une capture pour l’agrandir.</p><div class="proof-grid{' proof-grid-teleo' if is_teleo else ''}">{gallery}</div></section>
          {documents}
        </article>
      </div>
      <section class="section section-border"><div class="container"><div class="section-heading"><div><p class="eyebrow">Poursuivre la visite</p><h2>D’autres réalisations.</h2></div></div><div class="related-grid">{''.join(related)}</div><div class="button-row" style="margin-top:32px"><a class="button" href="../index.html#projets">Toutes les réalisations</a><a class="button" href="../espace-bts.html">Espace BTS</a></div></div></section>
    </main>'''
    write(f"projets/{slug}.html", document(page['title'] + " | Donovan Nguyen Van-Danh", page['lead'], body, f"projets/{slug}.html", lightbox=True))


def academic_page():
    evidence_info = [
        ("c1-recensement-parc-glpi", "C1", "Recenser et identifier les ressources numériques", "Inventaire GLPI · 1 capture et 3 exports PDF"),
        ("c7-gestion-incidents-glpi", "C7", "Collecter, suivre et orienter des demandes", "GLPI · 1 capture et 1 export PDF"),
        ("c11-publication-referencement", "C11", "Référencement des services en ligne et mesure de leur visibilité", "Publication web et Analytics · 3 captures"),
        ("c14-planification-activites", "C14", "Planifier les activités", "Organisation Trello · 2 captures"),
        ("c17-deploiement-services", "C17", "Mettre à disposition des utilisateurs un service informatique", "Scénario ALTIS · 3 captures"),
    ]
    rows = []
    table_rows = []
    # Tous les PDF de preuves rattachés aux fiches, pour que « Tous les documents » soit exhaustif.
    exports = []
    for slug, code, _label, _evidence in evidence_info:
        for doc in BY_SLUG[slug]["documents"]:
            if urlparse(doc["href"]).scheme:
                continue
            name = doc["label"].removeprefix("Consulter ").removeprefix("le ").removeprefix("l’")
            exports.append(f'<li><a href="{e(doc["href"])}">{e(name[:1].upper() + name[1:])}</a><span class="muted">{code} · PDF, {file_size(doc["href"])}</span></li>')
    exports_card = f'<article class="download-card download-card-wide"><h3>Exports techniques</h3><p>Les exports GLPI conservés comme preuves des fiches C1 et C7.</p><ul class="file-list">{"".join(exports)}</ul></article>' if exports else ''
    for slug, code, label, evidence in evidence_info:
        page = BY_SLUG[slug]
        rows.append(f'<article class="evidence-row"><span class="evidence-code">{code}</span><div><h2><a href="projets/{slug}.html">{e(page["title"])}</a></h2><p>{e(page["lead"])}</p><p class="evidence-meta">{e(evidence)} · {e(page["date"])}</p></div><a class="button button-small" href="projets/{slug}.html">Voir la fiche<span class="sr-only"> {code}</span></a></article>')
        table_rows.append(f'<tr><td>{code}</td><td><a href="projets/{slug}.html">{e(label)}</a></td><td>{e(page["date"])}</td><td class="evidence-state">Documenté</td></tr>')
    body = f'''
    <main id="contenu">
      <div class="page-hero"><div class="container"><nav class="breadcrumb" aria-label="Fil d’Ariane"><a href="index.html">Accueil</a><span aria-hidden="true">/</span><span aria-current="page">Espace BTS</span></nav><p class="eyebrow">BTS SIO · Option SISR</p><h1>Les réalisations.<br>Et les preuves qui les accompagnent.</h1><p class="page-lead">Un accès direct aux travaux de formation, aux documents techniques et au tableau de synthèse de mon parcours.</p></div></div>
      <div class="container">
        <section class="academic-intro" aria-label="Présentation de l’espace BTS"><p>Chaque fiche correspond à un repère du tableau de synthèse et présente le contexte, mes actions et les preuves associées : captures d’écran et documents.</p><div class="button-row"><a class="button button-primary" href="documents/tableau-synthese-officiel.pdf">{icon('download')}Tableau de synthèse (PDF)</a><a class="button" href="#documents">Tous les documents</a><a class="button" href="index.html#projets">Projets techniques</a></div></section>
        <section class="evidence-list" aria-label="Fiches de réalisations du BTS">{''.join(rows)}</section>
        <section aria-labelledby="summary-title"><div class="section-heading"><div><p class="eyebrow">Vue d’ensemble</p><h2 id="summary-title">Les repères du dossier.</h2></div></div><div class="table-scroll" role="region" aria-label="Tableau des réalisations, défilement horizontal possible" tabindex="0"><table class="summary-table"><caption>Correspondances reprises du tableau de synthèse</caption><thead><tr><th scope="col">Repère</th><th scope="col">Compétence associée</th><th scope="col">Période</th><th scope="col">Dossier</th></tr></thead><tbody>{''.join(table_rows)}</tbody></table></div></section>
        <section class="section" id="documents" aria-labelledby="documents-title"><div class="section-heading"><div><p class="eyebrow">À consulter ou télécharger</p><h2 id="documents-title">Les documents utiles.</h2></div></div><div class="academic-downloads"><article class="download-card"><h3>Tableau de synthèse</h3><p>Le document de référence fourni pour le BTS, conservé dans son format PDF.</p><div class="button-row"><a class="button" href="documents/tableau-synthese-officiel.pdf">Ouvrir le PDF <span class="muted">({file_size("documents/tableau-synthese-officiel.pdf")})</span></a></div></article><article class="download-card"><h3>Mon CV</h3><p>Retrouvez ma formation, mes expériences et mes coordonnées dans ce document.</p><div class="button-row"><a class="button" href="{CV}">Consulter le CV <span class="muted">(PDF, {file_size(CV)})</span></a></div></article>{exports_card}</div></section>
      </div>
    </main>'''
    write("espace-bts.html", document("Espace BTS SIO SISR | Donovan Nguyen Van-Danh", "Fiches de réalisations BTS SIO SISR, preuves GLPI, publication web, planification, services informatiques et tableau de synthèse de Donovan Nguyen Van-Danh.", body, "espace-bts.html", academic=True))


def main():
    if image_dimensions(SOCIAL_IMAGE) != (1200, 630):
        raise ValueError('La couverture de partage doit mesurer 1200 × 630 pixels.')
    # Les documents proposés aux visiteurs doivent rester au format PDF.
    if Path(CV).suffix.lower() != '.pdf' or not (ROOT / CV).is_file():
        raise ValueError('Le lien du CV doit viser un PDF présent dans le dépôt.')
    for page in PAGES:
        for doc in page['documents']:
            parsed = urlparse(doc['href'])
            if not parsed.scheme and Path(parsed.path).suffix.lower() != '.pdf':
                raise ValueError(f"Document de téléchargement non PDF : {doc['href']}")
    home_page()
    for page in PAGES:
        project_page(page)
    academic_page()
    body = '<main class="container error-page" id="contenu"><p class="eyebrow">Erreur 404</p><h1>Cette page est introuvable.</h1><p>Le lien a peut-être changé. Retrouvez mes réalisations et les documents du BTS depuis l’accueil.</p><div class="button-row"><a class="button button-primary" href="/portfolio-bts-sio/">Revenir à l’accueil</a><a class="button" href="/portfolio-bts-sio/espace-bts.html">Espace BTS</a></div></main>'
    write("404.html", document("Page introuvable | Donovan Nguyen Van-Danh", "Retrouvez le portfolio de Donovan Nguyen Van-Danh et ses réalisations en systèmes et réseaux.", body, "404.html"))
    urls = [BASE, BASE + "espace-bts.html", *(BASE + "projets/" + p["slug"] + ".html" for p in PAGES)]
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{e(url)}</loc></url>\n' for url in urls) + '</urlset>\n')
    print(f"Génération terminée : {len(PAGES) + 3} pages HTML et sitemap.xml.")
    if STALE_THUMBS:
        print(f"Attention : {len(STALE_THUMBS)} capture(s) affichée(s) sans vignette à jour. Lancer python3 scripts/vignettes.py (Pillow requis), puis relancer la génération.")


if __name__ == "__main__":
    main()
