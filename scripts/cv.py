#!/usr/bin/env python3
"""Génère le CV en PDF (une page A4) avec ReportLab.

Deux versions :
  python3 scripts/cv.py                     -> documents/CV_Donovan_Nguyen_Van-Danh.pdf (publique, sans téléphone)
  python3 scripts/cv.py --complet SORTIE    -> version avec téléphone, à envoyer directement aux recruteurs.
                                               Ne jamais l'écrire dans le dépôt.

Le numéro de la version complète est lu dans la variable d'environnement CV_TELEPHONE :
il n'est jamais écrit dans ce fichier.

Polices : Open Sans (Regular, SemiBold, Bold) en TTF statiques, dans le dossier
indiqué par CV_FONTS (par défaut scripts/fonts/, ignoré par Git). Téléchargement :
https://github.com/googlefonts/opensans/tree/main/fonts/ttf
"""

import argparse
import os
from pathlib import Path

from reportlab.lib.colors import Color
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[1]
PUBLIC_PDF = ROOT / "documents/CV_Donovan_Nguyen_Van-Danh.pdf"
LEGACY_PDFS = [ROOT / "documents" / n for n in (
    "CV_Donovan_Nguyen_Alternance.pdf",
    "CV_Donovan_Nguyen_Stage_BTS_SIO_SISR.pdf",
    "Donovan_Nguyen_Alternance_BTS_SIO_SISR.pdf",
)]
FONTS = Path(os.environ.get("CV_FONTS", ROOT / "scripts/fonts"))

NAVY = Color(0.082, 0.165, 0.263)
TEXT = Color(0.192, 0.263, 0.349)
MUTED = Color(0.345, 0.420, 0.502)
BLUE = Color(0.157, 0.369, 0.753)
RULE = Color(0.839, 0.878, 0.929)
PANEL = Color(0.937, 0.953, 0.980)

# ---------------------------------------------------------------- contenu
# Règle : chaque ligne correspond à un fait vérifiable. Rien d'inventé.

KICKER = "SYSTÈMES  •  RÉSEAUX  •  SÉCURITÉ"
NAME = ("Donovan", "Nguyen Van-Danh")
HEADLINE = "BTS SIO option SISR • 2e année • EFREI Paris"
EMAIL = "donovan.nguyen-van-danh@efrei.net"
CONTACT = ["Orly (94)", "Mobilité Île-de-France • Permis B"]
LINKS = [
    ("donovanngvd.github.io/portfolio-bts-sio/", "https://donovanngvd.github.io/portfolio-bts-sio/"),
    ("LinkedIn", "https://www.linkedin.com/in/donovan-nguyen-van-danh"),
]
PROFILE = (
    "Étudiant en deuxième année de BTS SIO SISR à l’EFREI. En entreprise : DNS, inventaire réseau, "
    "segmentation VLAN, téléphonie IP et support Windows. En parallèle, pratique de la sécurité défensive "
    "sur mes propres machines : durcissement, contrôle de l’exposition réseau et documentation."
)

FORMATION = [
    ("BTS SIO, option SISR", ["EFREI Paris • Villejuif", "2025 - 2027 • 2e année"]),
    ("Bac pro Systèmes numériques", ["Option RISC", "Lycée Touchard Washington", "Le Mans • 2021 - 2024"]),
]

SKILLS = [
    ("Systèmes", "Windows Server, Active Directory, GPO, Linux Debian et Fedora, VirtualBox."),
    ("Réseaux", "IP, DNS, DHCP, routage, VLAN 802.1Q, switch et Wi-Fi gérés, téléphonie IP Yealink, Packet Tracer, Wireshark."),
    ("Web et DNS", "Cloudflare Pages et DNS, HTML/CSS, Search Console."),
    ("Sécurité défensive", "Pare-feu (firewalld, UFW), SELinux, audit de ports (ss, Nmap), HTTPS/TLS."),
    ("Support", "Windows, diagnostic, GLPI, Microsoft 365, documentation."),
]

PROJECTS = [
    ("Durcissement de mon poste Linux", "Projet personnel • déc. 2026",
     "Fedora : inventaire des ports exposés, contrôle du pare-feu et de SELinux, désactivation de LLMNR vérifiée."),
    ("Laboratoires de formation", "BTS SIO SISR",
     "Domaine Active Directory (DNS, GPO) ; serveur Debian durci (UFW, HTTPS) ; réseaux Cisco (VLAN, routage)."),
]

LANGUAGES = "Anglais • Niveau B2"
ETHICS = "Tests de sécurité menés uniquement sur mes machines ou en laboratoire isolé et autorisé."

EXPERIENCES = [
    {
        "org": "Téléo Group", "dates": "9 nov. - 11 déc. 2026",
        "role": "Stage BTS SIO SISR • Intégrateur B2B télécoms et informatique",
        "lines": [
            "Site teleogroup.fr conçu et mis en ligne sur Cloudflare Pages ; DNS géré sur Cloudflare "
            "en conservant la messagerie IONOS (MX) ; Search Console ; documentation de déploiement et de retour arrière.",
            "Inventaire du réseau du bureau (Nmap, 30 appareils), cartographie du switch, du routeur et du Wi-Fi ; "
            "plan de segmentation VLAN 802.1Q avec sauvegarde et retour arrière.",
            "Téléphonie IP Yealink pour un client (moins de 10 postes) ; prise en main à distance.",
            "Supports commerciaux, réseaux sociaux et prospection B2B à partir de données ouvertes (Sirene).",
        ],
    },
    {
        "org": "NAWFEL CORPORATION", "dates": "Juil. - août 2026",
        "role": "Stage BTS SIO • Support informatique",
        "lines": [
            "Support utilisateurs N1 sur Windows ; diagnostic d’incidents matériels et logiciels.",
            "Installation de postes et d’applications, suivi des tickets et des comptes, Microsoft 365, "
            "documentation, dans le respect de la confidentialité des données.",
        ],
    },
    {
        "org": "LLIS Network", "dates": "Juin 2022",
        "role": "Stage systèmes et réseaux • Créteil • 5 semaines",
        "lines": ["Prise en main de Linux Ubuntu, VirtualBox et VMware ; découverte de la supervision avec Zabbix."],
    },
    {
        "org": "Media Destock, Singh Mobile", "dates": "2022 - 2024",
        "role": "Stages du bac pro • Le Mans • 16 semaines cumulées",
        "lines": ["Diagnostic et réparation de smartphones et d’équipements électroniques ; accueil client."],
    },
]

COMPLEMENT = {
    "org": "McDonald’s", "dates": "Depuis juillet 2024",
    "role": "Équipier polyvalent • Aéroport d’Orly",
    "lines": ["Travail en équipe en forte affluence, application des procédures et gestion des priorités."],
}

# ---------------------------------------------------------------- mise en page

W, H = A4
M = 32


def fonts():
    for name, file in (("OS", "OpenSans-Regular.ttf"), ("OS-Semi", "OpenSans-SemiBold.ttf"), ("OS-Bold", "OpenSans-Bold.ttf")):
        path = FONTS / file
        if not path.is_file():
            raise SystemExit(f"Police manquante : {path} (voir l’en-tête de ce script)")
        pdfmetrics.registerFont(TTFont(name, str(path)))


def para(c, text, x, y, width, font="OS", size=9.2, color=TEXT, leading=None):
    """Dessine un paragraphe dont le haut est à y ; renvoie le y du bas."""
    style = ParagraphStyle("p", fontName=font, fontSize=size, leading=leading or size * 1.38, textColor=color)
    p = Paragraph(text, style)
    _, h = p.wrap(width, 1000)
    p.drawOn(c, x, y - h)
    return y - h


def heading(c, text, x, y, width):
    c.setFont("OS-Bold", 9.6)
    c.setFillColor(BLUE)
    c.drawString(x, y - 10, text)
    c.setStrokeColor(RULE)
    c.setLineWidth(0.8)
    c.line(x, y - 16, x + width, y - 16)
    return y - 26


def build(path, phone=None):
    fonts()
    c = canvas.Canvas(str(path), pagesize=A4)
    c.setTitle("Donovan Nguyen Van-Danh | CV systèmes, réseaux et sécurité")
    c.setAuthor("Donovan Nguyen Van-Danh")
    c.setSubject("CV BTS SIO SISR")
    c.setCreator("CV Donovan Nguyen Van-Danh")

    c.setFillColor(NAVY)
    c.rect(0, H - 5, W, 5, stroke=0, fill=1)

    # En-tête
    c.setFont("OS-Bold", 9.3)
    c.setFillColor(BLUE)
    c.drawString(M, H - 36, KICKER)
    c.setFont("OS-Semi", 27)
    c.setFillColor(NAVY)
    c.drawString(M - 1, H - 70, NAME[0])
    c.drawString(M - 1, H - 100, NAME[1])
    c.setFont("OS", 9.7)
    c.setFillColor(TEXT)
    c.drawString(M, H - 122, HEADLINE)

    x, y = 351, H - 52
    if phone:
        c.setFont("OS-Semi", 10.4)
        c.setFillColor(NAVY)
        c.drawString(x, y, phone)
        y -= 16
    c.setFont("OS-Semi" if not phone else "OS", 9.4 if not phone else 9.2)
    c.setFillColor(NAVY if not phone else TEXT)
    c.drawString(x, y, EMAIL)
    c.linkURL(f"mailto:{EMAIL}", (x, y - 2, x + 170, y + 9), relative=0)
    y -= 15
    c.setFont("OS", 9.1)
    c.setFillColor(TEXT)
    for line in CONTACT:
        c.drawString(x, y, line)
        y -= 14
    c.setFillColor(BLUE)
    for label, url in LINKS:
        c.drawString(x, y, label)
        c.linkURL(url, (x, y - 2, x + c.stringWidth(label, "OS", 9.1), y + 9), relative=0)
        y -= 14

    c.setStrokeColor(NAVY)
    c.setLineWidth(1)
    c.line(M, H - 142, W - M, H - 142)
    y = para(c, PROFILE, M, H - 151, W - 2 * M, size=9.9)

    top = y - 14
    # Colonne gauche
    lx, lw = M, 160
    c.setFillColor(PANEL)
    c.roundRect(lx - 9, 30, lw + 18, top - 30 + 6, 8, stroke=0, fill=1)
    ly = heading(c, "FORMATION", lx, top, lw)
    for title, lines in FORMATION:
        ly = para(c, title, lx, ly, lw, font="OS-Bold", size=10, color=NAVY)
        for line in lines:
            ly = para(c, line, lx, ly, lw, size=8.7, color=MUTED)
        ly -= 8
    ly = heading(c, "COMPÉTENCES", lx, ly - 4, lw)
    for title, text in SKILLS:
        ly = para(c, title, lx, ly, lw, font="OS-Semi", size=9.3, color=NAVY)
        ly = para(c, text, lx, ly - 1, lw, size=8.7)
        ly -= 7
    ly = heading(c, "PROJETS", lx, ly - 4, lw)
    for title, tag, text in PROJECTS:
        ly = para(c, title, lx, ly, lw, font="OS-Semi", size=9.1, color=NAVY)
        ly = para(c, tag, lx, ly, lw, size=7.9, color=BLUE)
        ly = para(c, text, lx, ly - 1, lw, size=8.5)
        ly -= 6
    ly = para(c, f"<font name='OS-Bold'>Anglais</font> • B2 (auto-évalué)", lx, ly - 2, lw, size=9.1, color=NAVY)

    # Colonne droite
    rx, rw = 221, W - M - 221
    ry = heading(c, "EXPÉRIENCES TECHNIQUES", rx, top, rw)

    def experience(item, ry):
        c.setFont("OS-Bold", 11)
        c.setFillColor(NAVY)
        c.drawString(rx, ry - 11, item["org"])
        c.setFont("OS", 8.5)
        c.setFillColor(MUTED)
        c.drawRightString(rx + rw, ry - 10, item["dates"])
        ry = para(c, item["role"], rx, ry - 15, rw, font="OS-Semi", size=9.2, color=BLUE)
        for line in item["lines"]:
            ry = para(c, line, rx, ry - 2, rw, size=9.3)
        c.setStrokeColor(RULE)
        c.setLineWidth(0.8)
        c.line(rx, ry - 8, rx + rw, ry - 8)
        return ry - 16

    for item in EXPERIENCES:
        ry = experience(item, ry)
    ry = heading(c, "EXPÉRIENCE COMPLÉMENTAIRE", rx, ry - 4, rw)
    ry = experience(COMPLEMENT, ry)

    para(c, ETHICS, rx, max(ry - 4, 52), rw, size=8.3, color=MUTED)

    if min(ly, ry) < 34:
        print(f"Attention : contenu trop long (colonne gauche {ly:.0f}, droite {ry:.0f}).")
    c.showPage()
    c.save()
    print(f"CV écrit : {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--complet", metavar="SORTIE", help="version avec téléphone (CV_TELEPHONE), hors du dépôt")
    args = parser.parse_args()
    if args.complet:
        out = Path(args.complet).resolve()
        if ROOT in out.parents:
            raise SystemExit("La version complète ne doit pas être écrite dans le dépôt.")
        phone = os.environ.get("CV_TELEPHONE")
        if not phone:
            raise SystemExit("Indiquer le numéro dans la variable CV_TELEPHONE.")
        build(out, phone)
    else:
        build(PUBLIC_PDF)
        # Les anciennes adresses du CV servent la version à jour, pour ne casser aucun lien.
        for legacy in LEGACY_PDFS:
            legacy.write_bytes(PUBLIC_PDF.read_bytes())


if __name__ == "__main__":
    main()
