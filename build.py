#!/usr/bin/env python3
"""Generates every page of the site from the content below.

Edit text here, then run:  python3 build.py
FR pages go to the root, other languages to /<lang>/.
To switch to a custom domain later, change BASE (and add a CNAME file).
"""
import json, os, re, html, hashlib

BASE = "https://asal-zou.github.io/ghazal-osteo/"
UPDATED = "2026-11-29"
DOCTOLIB = "https://www.doctolib.fr/osteopathe/bergheim/ghazal-zooashkiany"
INSTAGRAM = "https://www.instagram.com/ghazalosteo/"
LINKEDIN = "https://fr.linkedin.com/in/ghazal-zooashkiany"
GOOGLE_G = ('<svg class="g-logo" viewBox="0 0 48 48" aria-hidden="true"><path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/>'
            '<path fill="#4285F4" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"/>'
            '<path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"/>'
            '<path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/></svg>')
PLACES_KEY = ""   # Google Maps Platform browser key, restricted to this site
PLACE_ID = ""     # Google place id of the practice
REVIEW_URL = "https://g.page/r/Ca5F2pCWCbW5EBM/review"
GOOGLE = "https://www.google.com/maps/search/?api=1&query=Ghazal+Zooashkiany+ost%C3%A9opathe+Bergheim"
PHONE, PHONE_INTL, PHONE_HREF = "06 24 63 86 02", "+33 6 24 63 86 02", "tel:+33624638602"
ROOT = os.path.dirname(os.path.abspath(__file__))
# version stamp so browsers re-download the stylesheet whenever it changes
CSSV = hashlib.md5(open(os.path.join(ROOT, "assets", "style.css"), "rb").read()).hexdigest()[:8]
LANGS = ["fr", "en", "fa"]


# ---------------------------------------------------------------- inline translation helper
# L(french, english): picks the French text, the English text, or the Persian
# translation of the English text (from FA, in fa_content.py) for the current page.
CUR = "fr"
MISSING = set()
def L(fr_val, en_val):
    if CUR == "fr": return fr_val
    if CUR == "en": return en_val
    def t(x):
        if isinstance(x, str):
            if x not in FA: MISSING.add(x)
            return FA.get(x, x)
        if isinstance(x, (list, tuple)): return type(x)(t(i) for i in x)
        return x
    return t(en_val)

# ---------------------------------------------------------------- icons
P = {
 "phone": '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.8 19.8 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.12 4.18 2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/>',
 "pin": '<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/>',
 "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
 "calendar": '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
 "home": '<path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M9 22V12h6v10"/>',
 "heart": '<path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78L12 21.23l8.84-8.84a5.5 5.5 0 0 0 0-7.78z"/>',
 "activity": '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
 "baby": '<circle cx="12" cy="12" r="10"/><path d="M9 10h.01M15 10h.01M9.5 15a3.5 3.5 0 0 0 5 0"/>',
 "spine": '<path d="M12 2v20M9 5h6M8 9.5h8M9 14h6M8 18.5h8"/>',
 "jaw": '<path d="M4 9c0-4 3.5-7 8-7s8 3 8 7c0 3-1 5-3 7l-1.5 4.5a2 2 0 0 1-1.9 1.5H10.4a2 2 0 0 1-1.9-1.5L7 16c-2-2-3-4-3-7z"/><path d="M9 14h6"/>',
 "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>',
 "leaf": '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10z"/><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/>',
 "hand": '<path d="M18 11V6a2 2 0 0 0-4 0v5M14 10V4a2 2 0 0 0-4 0v6M10 10.5V6a2 2 0 0 0-4 0v8a8 8 0 0 0 16 0v-2a2 2 0 0 0-4 0"/>',
 "globe": '<circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>',
 "award": '<circle cx="12" cy="8" r="6"/><path d="M15.48 12.89L17 22l-5-3-5 3 1.52-9.11"/>',
 "arrow": '<path d="M5 12h14M12 5l7 7-7 7"/>',
 "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/>',
 "posture": '<circle cx="12" cy="4" r="2"/><path d="M12 6v8M8 22l4-8 4 8M7 10h10"/>',
 "menu": '<path d="M3 6h18M3 12h18M3 18h18"/>',
 "star": '<path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01z"/>',
}
def ph(lang):
    return {"fr": PHONE, "en": PHONE_INTL}.get(lang, f'<bdi dir="ltr">{PHONE_INTL}</bdi>')

def ico(name, cls="ico"):
    return f'<svg class="{cls} ico-{name}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{P[name]}</svg>'
IG_SVG = '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/></svg>'
LI_SVG = '<svg class="ico" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.85 0-2.14 1.45-2.14 2.94v5.67H9.35V9h3.41v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28zM5.34 7.43a2.06 2.06 0 1 1 0-4.13 2.06 2.06 0 0 1 0 4.13zM7.12 20.45H3.56V9h3.56v11.45zM22.22 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0z"/></svg>'
SOCIAL = (f'<div class="socials"><a class="social" href="{INSTAGRAM}" target="_blank" rel="noopener" aria-label="Instagram">{IG_SVG}</a>'
          f'<a class="social" href="{LINKEDIN}" target="_blank" rel="noopener" aria-label="LinkedIn">{LI_SVG}</a></div>')

# ---------------------------------------------------------------- shared UI strings
UI = {
 "fr": dict(
   tagline="Ostéopathe D.O. · Bergheim", book="Prendre rendez-vous", book_short="Prendre RDV",
   hours_short="Lun – Ven 9h – 19h · Sam 9h – 12h", addr_short="1 Rue des Artisans, 68750 Bergheim",
   home="Accueil", forwho="Pour qui ?", brief="En bref", updated="Mis à jour le 29 novembre 2026",
   cta_title="Prendre rendez-vous", cta_text="Réservez en ligne sur Doctolib ou appelez pour une visite à domicile ou un rendez-vous urgent.",
   call="Appeler", f_about="Cabinet d'ostéopathie à Bergheim (Haut-Rhin), près de Ribeauvillé. Consultations au cabinet et à domicile.",
   f_pages="Le cabinet", f_care="Pour qui ?", f_contact="Contact", legal="Mentions légales",
   faq="Questions fréquentes", more="En savoir plus", disclaimer="L'ostéopathie ne se substitue pas à un diagnostic médical ni à une prise en charge médicale nécessaire. En cas d'urgence médicale, appelez le 15 ou le 112.",
   langname="Français", menu="Menu", cash="Paiement en espèces ou par chèque", contact_me="Me contacter",
 ),
 "en": dict(
   tagline="Osteopath D.O. · Bergheim", book="Book an appointment", book_short="Book now",
   hours_short="Mon – Fri 9 am – 7 pm · Sat 9 am – 12 pm", addr_short="1 Rue des Artisans, 68750 Bergheim",
   home="Home", forwho="Who is it for?", brief="In brief", updated="Updated November 29, 2026",
   cta_title="Book an appointment", cta_text="Book online on Doctolib, or call for a home visit or an urgent appointment.",
   call="Call", f_about="Osteopathy practice in Bergheim (Alsace), near Ribeauvillé. Consultations at the practice and at home.",
   f_pages="The practice", f_care="Who is it for?", f_contact="Contact", legal="Legal notice (French)",
   faq="Frequently asked questions", more="Learn more", disclaimer="Osteopathy does not replace a medical diagnosis or necessary medical care. In a medical emergency, call 15 or 112.",
   langname="English", menu="Menu", cash="Payment by cash or check", contact_me="Contact me",
 ),
}

# ---------------------------------------------------------------- pages
# Each page: slug, nav label, title, description, h1, brief (40-60 word answer), body builder
CARE = ["nourrissons-enfants", "grossesse-post-partum", "adultes-adolescents", "sportifs", "machoire-atm"]
MAIN = ["index", "osteopathie", "consultations-tarifs", "a-propos", "contact"]
LOCAL = ["osteopathe-ribeauville"]

T = {}  # T[lang][slug] = dict

T["fr"] = {
 "index": dict(nav="Accueil", icon="home",
   title="Ghazal Zooashkiany – Ostéopathe D.O. à Bergheim, près de Ribeauvillé",
   desc="Ghazal Zooashkiany, ostéopathe D.O. à Bergheim (68750), à moins d'1 km de Ribeauvillé (68150). Nourrissons, femmes enceintes, adultes, sportifs, mâchoire. Cabinet et domicile. RDV sur Doctolib.",
   h1="Ostéopathe à Bergheim, près de Ribeauvillé",
   brief="Ghazal Zooashkiany est ostéopathe D.O., diplômée du COS Europe Strasbourg, installée au 1 Rue des Artisans à Bergheim (68750). Elle reçoit nourrissons, femmes enceintes, adultes et sportifs du lundi au vendredi de 9h à 19h et le samedi de 9h à 12h, et se déplace à domicile autour de Ribeauvillé."),
 "osteopathie": dict(nav="L'ostéopathie", icon="hand",
   title="L'ostéopathie : approche et déroulement d'une séance – Ghazal Zooashkiany, Bergheim",
   desc="Qu'est-ce que l'ostéopathie, quelles techniques sont utilisées et comment se déroule une séance au cabinet de Ghazal Zooashkiany, ostéopathe D.O. à Bergheim.",
   h1="L'ostéopathie : une approche globale et douce",
   brief="L'ostéopathie est une approche manuelle qui vise à améliorer la mobilité du corps et à soulager les troubles fonctionnels. Au cabinet de Bergheim, Ghazal Zooashkiany associe mobilisations articulaires, relâchement myofascial, techniques douces et, si pertinent, approches viscérales et crânio-sacrées. Une séance dure environ 45 minutes à 1 heure."),
 "nourrissons-enfants": dict(nav="Nourrissons & enfants", icon="baby",
   title="Ostéopathe pour nourrissons et enfants à Bergheim – Ghazal Zooashkiany",
   desc="Ostéopathie douce pour bébés et enfants à Bergheim, près de Ribeauvillé : inconforts, asymétries posturales, en complément du suivi pédiatrique. Ghazal Zooashkiany, ostéopathe D.O.",
   h1="Ostéopathie pour nourrissons et enfants",
   brief="Ghazal accompagne les nourrissons et les enfants avec des techniques très douces, notamment en cas d'inconfort ou d'asymétries posturales. L'ostéopathie intervient en complément du suivi pédiatrique.", brief_note="Pour un bébé de moins de 6 mois, un certificat médical de non contre-indication est demandé."),
 "grossesse-post-partum": dict(nav="Grossesse & post-partum", icon="heart",
   title="Ostéopathe femme enceinte et post-partum à Bergheim – Ghazal Zooashkiany",
   desc="Ostéopathie pendant la grossesse et après l'accouchement à Bergheim : tensions du dos, du bassin, inconforts musculo-squelettiques. Ghazal Zooashkiany, ostéopathe D.O.",
   h1="Ostéopathie pendant la grossesse et après l'accouchement",
   brief="Pendant la grossesse et le post-partum, le corps change vite : dos, bassin, côtes et nuque sont souvent sollicités. Ghazal accompagne les femmes enceintes et les jeunes mamans avec des techniques douces et adaptées à chaque étape, en complément du suivi par la sage-femme ou le médecin."),
 "adultes-adolescents": dict(nav="Adultes & adolescents", icon="posture",
   title="Ostéopathe pour adultes et adolescents à Bergheim – Ghazal Zooashkiany",
   desc="Ostéopathie pour adultes et adolescents à Bergheim, près de Ribeauvillé : dos, nuque, tensions musculaires, posture, croissance et stress. Ghazal Zooashkiany, ostéopathe D.O.",
   h1="Ostéopathie pour adultes et adolescents",
   brief="Ghazal reçoit les adultes et les adolescents pour des douleurs du dos ou de la nuque, des tensions musculaires, des gênes articulaires ou des troubles de la posture, souvent liés au travail, au sac scolaire, aux écrans ou au sport. La séance associe bilan de mobilité, traitement adapté et conseils pour le quotidien."),
 "sportifs": dict(nav="Sportifs", icon="activity",
   title="Ostéopathe du sport à Bergheim – Ghazal Zooashkiany",
   desc="Ostéopathie pour sportifs à Bergheim : mobilité, tensions, récupération et prévention. Ghazal Zooashkiany, ostéopathe D.O., près de Ribeauvillé et Sélestat.",
   h1="Ostéopathie pour les sportifs",
   brief="Que vous pratiquiez la course, le vélo, la randonnée dans les Vosges ou un sport collectif, Ghazal accompagne votre mobilité, vos tensions et votre récupération. L'objectif est de vous aider à pratiquer plus confortablement, en complément de votre entraîneur ou de votre médecin du sport."),
 "machoire-atm": dict(nav="Mâchoire (ATM)", icon="jaw",
   title="Ostéopathe pour la mâchoire (ATM) à Bergheim – Ghazal Zooashkiany",
   desc="Tensions et gênes de l'articulation temporo-mandibulaire (ATM) : ostéopathie à Bergheim, près de Ribeauvillé. Ghazal Zooashkiany, ostéopathe D.O.",
   h1="Ostéopathie de la mâchoire (ATM)",
   brief="L'articulation temporo-mandibulaire (ATM) relie la mâchoire au crâne. Serrement des dents, craquements ou tensions peuvent la rendre inconfortable. Ghazal accompagne ces gênes fonctionnelles en travaillant sur la mâchoire, la nuque et la posture, en complément du dentiste ou de l'orthodontiste."),
 "consultations-tarifs": dict(nav="Consultations & tarifs", icon="calendar",
   title="Consultations, tarifs et visites à domicile – Ostéopathe à Bergheim",
   desc="Tarifs : 60 € au cabinet, 70 € urgence le dimanche, 75 € à domicile (Bergheim, Ribeauvillé, Rodern, Rorschwihr, Mittelwihr). Paiement espèces ou chèque.",
   h1="Consultations et tarifs",
   brief="Une consultation au cabinet de Bergheim coûte 60 €. Une consultation d'urgence le dimanche coûte 70 €, et une visite à domicile 75 €, déplacement compris dans un rayon de 15 km (Ribeauvillé, Rodern, Rorschwihr, Mittelwihr…). Le paiement se fait en espèces ou par chèque. Une facture est remise pour votre mutuelle."),
 "a-propos": dict(nav="À propos", icon="award",
   title="À propos de Ghazal Zooashkiany, ostéopathe D.O. à Bergheim",
   desc="Ghazal Zooashkiany, ostéopathe D.O. diplômée du COS Europe Strasbourg (2025), RPPS 10111124938. Consultations en français, anglais et persan à Bergheim.",
   h1="Ghazal Zooashkiany, ostéopathe D.O.",
   brief="Ghazal Zooashkiany est ostéopathe D.O., diplômée du Collège Ostéopathique de Strasbourg. Elle exerce à Bergheim (Haut-Rhin) et consulte en français, en anglais et en persan. Son approche repose sur l'écoute, la douceur et une prise en charge personnalisée."),
 "contact": dict(nav="Contact", icon="pin",
   title="Contact et accès – Cabinet d'ostéopathie, 1 Rue des Artisans, Bergheim",
   desc="Cabinet d'ostéopathie de Ghazal Zooashkiany : 1 Rue des Artisans, 68750 Bergheim. Tél. 06 24 63 86 02. Lun–ven 9h–19h, sam 9h–12h. Rez-de-chaussée, parking gratuit.",
   h1="Contact et accès au cabinet",
   brief="Le cabinet de Ghazal se trouve au 1 Rue des Artisans, 68750 Bergheim, à moins d'1 km de Ribeauvillé (68150), au rez-de-chaussée avec un parking gratuit."),
}

T["en"] = {
 "index": dict(nav="Home", icon="home",
   title="Ghazal Zooashkiany – English-speaking Osteopath D.O. in Bergheim, near Ribeauvillé",
   desc="Ghazal Zooashkiany, English-speaking osteopath D.O. in Bergheim (Alsace), less than 1 km from Ribeauvillé (68150), near Colmar. Babies, pregnancy, adults, athletes, jaw. Practice and home visits.",
   h1="Osteopath in Bergheim, Alsace",
   brief="Ghazal Zooashkiany is an osteopath D.O., trained at COS Europe Strasbourg, practicing at 1 Rue des Artisans in Bergheim (68750), near Ribeauvillé. Ghazal sees babies, pregnant women, adults and athletes, Monday to Friday 9 am to 7 pm and Saturday 9 am to 12 pm, and offers home visits nearby. Consultations in English, French and Persian."),
 "osteopathie": dict(nav="Osteopathy", icon="hand",
   title="Osteopathy: approach and what happens in a session – Ghazal Zooashkiany, Bergheim",
   desc="What osteopathy is, which techniques are used and what to expect in a session with Ghazal Zooashkiany, osteopath D.O. in Bergheim, Alsace.",
   h1="Osteopathy: a gentle, whole-body approach",
   brief="Osteopathy is a hands-on approach that aims to improve the body's mobility and ease functional discomfort. At the Bergheim practice, Ghazal combines joint mobilization, myofascial release, gentle techniques and, when appropriate, visceral and craniosacral approaches. A session lasts about 45 minutes to 1 hour."),
 "nourrissons-enfants": dict(nav="Babies & children", icon="baby",
   title="Osteopath for babies and children in Bergheim – Ghazal Zooashkiany",
   desc="Gentle osteopathy for babies and children in Bergheim, near Ribeauvillé: discomfort and postural asymmetry, alongside pediatric care. English-speaking osteopath D.O.",
   h1="Osteopathy for babies and children",
   brief="Ghazal cares for babies and children using very gentle techniques, particularly for discomfort or postural asymmetry. Osteopathy works alongside pediatric follow-up, and is not a replacement for it.", brief_note="For babies under 6 months, French law requires a doctor's certificate confirming there is no contraindication."),
 "grossesse-post-partum": dict(nav="Pregnancy & postpartum", icon="heart",
   title="Osteopath for pregnancy and postpartum in Bergheim – Ghazal Zooashkiany",
   desc="Osteopathy during pregnancy and after birth in Bergheim, Alsace: back, pelvis and musculoskeletal discomfort. English-speaking osteopath D.O.",
   h1="Osteopathy during pregnancy and after birth",
   brief="During pregnancy and after birth the body changes quickly, and the back, pelvis, ribs and neck are often under strain. Ghazal supports pregnant women and new mothers with gentle techniques adapted to each stage, alongside care from their midwife or doctor."),
 "adultes-adolescents": dict(nav="Adults & teenagers", icon="posture",
   title="Osteopath for adults and teenagers in Bergheim – Ghazal Zooashkiany",
   desc="Osteopathy for adults and teenagers in Bergheim, near Ribeauvillé and Colmar: back, neck, muscle tension, posture, growth and stress. English-speaking osteopath D.O.",
   h1="Osteopathy for adults and teenagers",
   brief="Ghazal helps adults and teenagers with back or neck pain, muscle tension, joint discomfort or posture problems, often linked to work, school bags, screens or sport. Sessions combine a mobility assessment, a tailored treatment and practical advice for daily life."),
 "sportifs": dict(nav="Athletes", icon="activity",
   title="Sports osteopath in Bergheim, Alsace – Ghazal Zooashkiany",
   desc="Osteopathy for athletes in Bergheim: mobility, tension, recovery and prevention. English-speaking osteopath D.O. near Ribeauvillé and Sélestat.",
   h1="Osteopathy for athletes",
   brief="Whether you run, cycle, hike in the Vosges or play a team sport, Ghazal supports your mobility, tension and recovery. The aim is to help you train more comfortably, alongside your coach or sports doctor."),
 "machoire-atm": dict(nav="Jaw (TMJ)", icon="jaw",
   title="Osteopath for jaw (TMJ) tension in Bergheim – Ghazal Zooashkiany",
   desc="Temporomandibular joint (TMJ) tension and discomfort: osteopathy in Bergheim, near Ribeauvillé. English-speaking osteopath D.O.",
   h1="Osteopathy for the jaw (TMJ)",
   brief="The temporomandibular joint (TMJ) connects the jaw to the skull. Teeth clenching, clicking or tension can make it uncomfortable. Ghazal works on the jaw, neck and posture to ease this functional discomfort, alongside your dentist or orthodontist."),
 "consultations-tarifs": dict(nav="Visits & fees", icon="calendar",
   title="Consultations, fees and home visits – Osteopath in Bergheim",
   desc="Fees: €60 at the practice, €70 urgent Sunday, €75 home visit (Bergheim, Ribeauvillé, Rodern, Rorschwihr, Mittelwihr). Payment by cash or check.",
   h1="Consultations and fees",
   brief="A consultation at the Bergheim practice costs €60. An urgent Sunday consultation costs €70, and a home visit €75, with travel included within 15 km (Ribeauvillé, Rodern, Rorschwihr, Mittelwihr…). Payment is by cash or check only. You receive an invoice for your private health insurer."),
 "a-propos": dict(nav="About", icon="award",
   title="About Ghazal Zooashkiany, osteopath D.O. in Bergheim",
   desc="Ghazal Zooashkiany, osteopath D.O. trained at COS Europe Strasbourg (2025), RPPS 10111124938. Consultations in English, French and Persian in Bergheim, Alsace.",
   h1="Ghazal Zooashkiany, osteopath D.O.",
   brief="Ghazal Zooashkiany is an osteopath D.O., trained at the Collège Ostéopathique de Strasbourg. Ghazal practices in Bergheim (Haut-Rhin, Alsace) and consults in English, French and Persian. Her approach is built on listening, gentleness and personalized care."),
 "contact": dict(nav="Contact", icon="pin",
   title="Contact and directions – Osteopathy practice, 1 Rue des Artisans, Bergheim",
   desc="Ghazal Zooashkiany's osteopathy practice: 1 Rue des Artisans, 68750 Bergheim, France. Tel. +33 6 24 63 86 02. Mon–Fri 9 am–7 pm, Sat 9 am–12 pm. Street level, free parking.",
   h1="Contact and directions",
   brief="Ghazal's practice is at 1 Rue des Artisans, 68750 Bergheim, less than 1 km from Ribeauvillé (68150), at street level with free parking."),
}

# ---------------------------------------------------------------- per-page body content
# care pages: reasons, session, good-to-know, faqs
CARE_BODY = {
 "fr": {
  "nourrissons-enfants": dict(
    reasons_t="Quand consulter ?",
    reasons=["Bébé inconfortable, agité ou qui pleure beaucoup","Asymétrie posturale : tête toujours tournée du même côté","Difficultés de confort à la tétée ou au biberon","Après une naissance longue ou instrumentée","Enfant qui grandit : chutes, posture, tensions","Bilan de confort, en complément du suivi pédiatrique"],
    session="La séance commence par un échange avec les parents sur la grossesse, la naissance et le quotidien de l'enfant. Les techniques utilisées sont très douces et respectent le rythme du bébé. Les parents restent présents tout au long de la consultation.",
    note="En cas de fièvre, de refus de s'alimenter ou de tout signe inquiétant, consultez d'abord votre pédiatre ou médecin.",
    faqs=[("À partir de quel âge mon bébé peut-il consulter ?","Dès les premières semaines de vie. Avant 6 mois, apportez un certificat médical de non contre-indication."),
          ("Combien de temps dure une séance pour un bébé ?","Environ 30 à 45 minutes, en fonction du rythme du bébé."),
          ("L'ostéopathie remplace-t-elle le pédiatre ?","Non. L'ostéopathie intervient en complément du suivi médical et pédiatrique.")]),
  "grossesse-post-partum": dict(
    reasons_t="Quand consulter ?",
    reasons=["Douleurs ou tensions du dos pendant la grossesse","Gêne au niveau du bassin, des côtes ou de la nuque","Inconforts liés aux changements de posture","Récupération après l'accouchement (post-partum)","Tensions liées au portage et à l'allaitement"],
    session="Les techniques sont adaptées à chaque trimestre : positions confortables (sur le côté, assise), mobilisations douces et relâchement des tensions. Après l'accouchement, une séance peut aider à retrouver confort et mobilité, en général à partir de quelques semaines.",
    note="L'ostéopathie accompagne la grossesse en complément du suivi par votre sage-femme ou votre médecin, qu'il convient de consulter en priorité en cas de saignements, contractions, fièvre ou douleur inhabituelle.",
    faqs=[("Peut-on consulter à tout moment de la grossesse ?","Oui, les techniques sont adaptées à chaque trimestre. Signalez toujours votre terme et votre suivi lors de la prise de rendez-vous."),
          ("Quand consulter après l'accouchement ?","Généralement quelques semaines après la naissance, une fois le retour à domicile bien installé."),
          ("Mon bébé peut-il être vu le même jour ?","Oui, il est possible de prévoir une séance pour la maman et pour le bébé, sur rendez-vous.")]),
  "adultes-adolescents": dict(
    reasons_t="Pour quels motifs ?",
    reasons=["Douleurs du bas du dos (lombalgies) et de la nuque (cervicalgies)","Tensions musculaires et raideurs","Gênes articulaires : épaule, hanche, genou","Inconforts liés au travail de bureau ou au port de charges","Adolescents : posture, croissance, sac scolaire, écrans","Tensions liées au stress ou à la période des examens"],
    session="Après un échange sur vos symptômes et vos habitudes, un bilan de posture et de mobilité permet de repérer les zones de tension. Le traitement est adapté à ce que révèle le bilan, puis des conseils simples (posture, mouvements, pauses) vous sont proposés. Pour les adolescents, la séance est adaptée à leur âge et à leur croissance.",
    note="En cas de douleur après une chute importante, de fièvre, de perte de force dans une jambe, de troubles urinaires ou de douleur thoracique, consultez un médecin ou appelez le 15.",
    faqs=[("Combien de séances faut-il ?","Souvent une à trois séances suffisent pour une gêne récente. Un suivi plus espacé peut être proposé en prévention."),
          ("Un adolescent peut-il venir seul ?","Oui, avec l'accord écrit d'un parent."),
          ("Faut-il une ordonnance ?","Non, vous pouvez consulter un ostéopathe directement."),
          ("Que dois-je apporter ?","Vos éventuels examens (radios, IRM) et une tenue confortable.")]),
  "sportifs": dict(
    reasons_t="Pour quels motifs ?",
    reasons=["Tensions et raideurs liées à l'entraînement","Accompagnement de la mobilité articulaire","Récupération après une compétition ou un effort long","Prévention et préparation d'une saison","Gênes après une entorse ou un faux mouvement, une fois le diagnostic médical posé"],
    session="La séance tient compte de votre sport, de votre volume d'entraînement et de vos objectifs. Le bilan porte sur la posture et les chaînes de mouvement, puis le traitement vise à améliorer la mobilité et à relâcher les tensions.",
    extra=("Une ostéopathe formée au sport","Ghazal est titulaire d'un Bac +4 en éducation physique et entraînement sportif, avec une spécialisation en musculation et en natation. Elle connaît de l'intérieur les contraintes de l'entraînement, de la préparation et de la récupération."),
    note="Après un traumatisme (chute, choc, entorse importante), un avis médical et, si besoin, une imagerie sont nécessaires avant de consulter un ostéopathe.",
    faqs=[("Quand consulter par rapport à une compétition ?","De préférence quelques jours avant ou après, plutôt que la veille."),
          ("Faut-il arrêter le sport après une séance ?","Une activité douce est possible le jour même ; l'effort intense est à reprendre le lendemain."),
          ("Travaillez-vous avec mon coach ou kiné ?","Oui, l'ostéopathie s'inscrit en complément des autres professionnels qui vous suivent.")]),
  "machoire-atm": dict(
    reasons_t="Pour quels motifs ?",
    reasons=["Tensions de la mâchoire, serrement des dents (bruxisme)","Craquements ou gêne à l'ouverture de la bouche","Tensions associées dans la nuque et les épaules","Accompagnement pendant un traitement orthodontique"],
    session="Le bilan porte sur la mâchoire, mais aussi sur la nuque, le crâne et la posture, car ces zones sont liées. Le traitement fait appel à des techniques douces, intra- ou extra-buccales, toujours expliquées avant d'être réalisées.",
    note="L'ostéopathie intervient en complément de votre dentiste ou de votre orthodontiste, qui reste votre interlocuteur pour le diagnostic dentaire.",
    faqs=[("L'ostéopathie peut-elle aider en cas de serrement des dents ?","Elle peut aider à relâcher les tensions associées, en complément d'une gouttière éventuellement prescrite par le dentiste."),
          ("Combien de séances ?","Cela dépend de chaque situation ; un point est fait à la fin de la première séance."),
          ("Peut-on consulter pendant un traitement orthodontique ?","Oui, en complément du suivi par l'orthodontiste.")]),
 },
 "en": {
  "nourrissons-enfants": dict(
    reasons_t="When to come",
    reasons=["Unsettled baby who is uncomfortable or cries a lot","Postural asymmetry: head always turned to one side","Discomfort when breastfeeding or bottle-feeding","After a long or assisted birth","Growing children: falls, posture, tension","Comfort check-up, alongside pediatric care"],
    session="Ghazal starts each session with a conversation with the parents about the pregnancy, the birth and the child's daily life. The techniques are very gentle and follow the baby's rhythm. Parents stay present throughout.",
    note="If your baby has a fever, refuses to feed or shows any worrying signs, see your pediatrician or doctor first.",
    faqs=[("From what age can my baby be seen?","From the first weeks of life. Before 6 months, please bring a doctor's certificate of no contraindication."),
          ("How long does a baby session last?","About 30 to 45 minutes, depending on the baby's rhythm."),
          ("Does osteopathy replace the pediatrician?","No. Osteopathy works alongside medical and pediatric care.")]),
  "grossesse-post-partum": dict(
    reasons_t="When to come",
    reasons=["Back pain or tension during pregnancy","Discomfort in the pelvis, ribs or neck","Discomfort from changes in posture","Recovery after birth (postpartum)","Tension from carrying and breastfeeding your baby"],
    session="Ghazal uses techniques that are adapted to each trimester: comfortable positions (side-lying, seated), gentle mobilization and release of tension. After birth, a session can help you regain comfort and mobility, usually from a few weeks after delivery.",
    note="Osteopathy supports pregnancy alongside your midwife or doctor, whom you should contact first in case of bleeding, contractions, fever or unusual pain.",
    faqs=[("Can I come at any stage of pregnancy?","Yes, techniques are adapted to each trimester. Please mention how far along you are when booking."),
          ("When should I come after giving birth?","Usually a few weeks after the birth, once you are settled at home."),
          ("Can my baby be seen on the same day?","Yes, sessions for mother and baby can be booked together.")]),
  "adultes-adolescents": dict(
    reasons_t="Common reasons",
    reasons=["Lower back and neck pain","Muscle tension and stiffness","Joint discomfort: shoulder, hip, knee","Strain from desk work or lifting","Teenagers: posture, growth, school bags, screens","Tension linked to stress or exam periods"],
    session="After talking through your symptoms and habits, Ghazal will assess posture and mobility to identify areas of tension. Treatment is tailored to what the assessment shows, followed by simple advice on posture, movement and breaks. For teenagers, the session is adapted to their age and growth.",
    note="If you have pain after a serious fall, fever, loss of strength in a leg, urinary problems or chest pain, see a doctor or call 15.",
    faqs=[("How many sessions will I need?","One to three sessions are often enough for a recent problem. Less frequent follow-up can be suggested for prevention."),
          ("Can a teenager come alone?","Yes, with a parent's written consent."),
          ("Do I need a referral?","No, you can see an osteopath directly in France."),
          ("What should I bring?","Any recent scans (X-ray, MRI) and comfortable clothing.")]),
  "sportifs": dict(
    reasons_t="Common reasons",
    reasons=["Tension and stiffness from training","Support for joint mobility","Recovery after competition or long efforts","Prevention and season preparation","Discomfort after a sprain or awkward movement, once diagnosed by a doctor"],
    session="In your session Ghazal will take into account your sport, training load and goals. The assessment looks at posture and movement patterns, then treatment aims to improve mobility and release tension.",
    extra=("An osteopath with a sports background","Ghazal holds a four-year degree (Bac +4) in physical education and sports training, specializing in strength training and swimming. She understands the demands of training, preparation and recovery from the inside."),
    note="After an injury (fall, impact, severe sprain), a medical opinion and any necessary imaging are needed before seeing an osteopath.",
    faqs=[("When should I come relative to a competition?","Ideally a few days before or after, rather than the day before."),
          ("Should I stop training after a session?","Light activity is fine the same day; resume intense training the next day."),
          ("Do you work alongside my coach or physio?","Yes, osteopathy complements the other professionals who support you.")]),
  "machoire-atm": dict(
    reasons_t="Common reasons",
    reasons=["Jaw tension, teeth clenching (bruxism)","Clicking or discomfort when opening the mouth","Related tension in the neck and shoulders","Support during orthodontic treatment"],
    session="Ghazal’s assessment covers the jaw as well as the neck, skull and posture, because these areas are linked. Treatment uses gentle techniques, inside or outside the mouth, always explained before they are done.",
    note="Osteopathy complements your dentist or orthodontist, who remains responsible for dental diagnosis.",
    faqs=[("Can osteopathy help with teeth clenching?","It can help release related tension, alongside a night guard if your dentist prescribes one."),
          ("How many sessions?","It depends on your situation; progress is reviewed at the end of the first session."),
          ("Can I come during orthodontic treatment?","Yes, alongside your orthodontist's care.")]),
 },
}

# ---------------------------------------------------------------- Persian
from fa_content import FA, UI_FA, T_FA, CARE_FA, FAQ_GENERAL_FA, APPROACH_FA, WHATIS_FA
from reviews_data import REVIEWS, MONTHS
UI["fa"], T["fa"], CARE_BODY["fa"] = UI_FA, T_FA, CARE_FA

# ---------------------------------------------------------------- local page (Ribeauvillé)
RIB = {
 "fr": dict(
   page=dict(nav="Ostéopathe Ribeauvillé", icon="pin",
     title="Ostéopathe près de Ribeauvillé (68150) – Ghazal Zooashkiany, ostéopathe D.O.",
     desc="Ostéopathe D.O. à moins d'1 km de Ribeauvillé (68150) : cabinet au 1 Rue des Artisans à Bergheim et visites à domicile à Ribeauvillé. Nourrissons, grossesse, adultes, sportifs. RDV Doctolib.",
     h1="Ostéopathe pour les patients de Ribeauvillé (68150)",
     brief="Le cabinet de Ghazal Zooashkiany, ostéopathe D.O., se trouve au 1 Rue des Artisans à Bergheim (68750), à moins d'1 km de la limite de Ribeauvillé (68150). Elle reçoit au cabinet nourrissons, femmes enceintes, adultes, adolescents et sportifs, et se déplace à domicile à Ribeauvillé. Rendez-vous sur Doctolib ou au 06 24 63 86 02."),
   access_t="Venir depuis Ribeauvillé",
   access=["Cabinet à moins d'1 km de la limite de Ribeauvillé","Rez-de-chaussée, accessible","Parking gratuit devant le cabinet","Du lundi au vendredi de 9h à 19h, le samedi de 9h à 12h"],
   home_t="Visites à domicile à Ribeauvillé",
   home="Elle se déplace à domicile à Ribeauvillé et dans les communes voisines (Bergheim, Guémar, Ostheim, Rodern, Rorschwihr, Saint-Hippolyte…). La consultation à domicile coûte 75 €, déplacement compris. Idéal pour les jeunes parents, les personnes à mobilité réduite ou les seniors.",
   care_t="Pour qui ?",
   faqs=[("Le cabinet est-il loin de Ribeauvillé ?","Non. Le cabinet se trouve au 1 Rue des Artisans à Bergheim, à moins d'1 km de la limite de Ribeauvillé (68150), avec un parking gratuit."),
         ("Faites-vous des visites à domicile à Ribeauvillé ?","Oui. La consultation à domicile coûte 75 €, déplacement compris. Appelez ou envoyez un SMS au 06 24 63 86 02."),
         ("Comment prendre rendez-vous ?","Sur Doctolib, ou par téléphone ou SMS au 06 24 63 86 02.")]),
 "en": dict(
   page=dict(nav="Osteopath Ribeauvillé", icon="pin",
     title="English-speaking osteopath near Ribeauvillé (68150) – Ghazal Zooashkiany, D.O.",
     desc="English-speaking osteopath D.O. less than 1 km from Ribeauvillé (68150): practice at 1 Rue des Artisans, Bergheim, and home visits in Ribeauvillé. Babies, pregnancy, adults, athletes.",
     h1="Osteopath for patients in Ribeauvillé (68150)",
     brief="The practice of Ghazal Zooashkiany, osteopath D.O., is at 1 Rue des Artisans in Bergheim (68750), less than 1 km from the Ribeauvillé town boundary (68150). She sees babies, pregnant women, adults, teenagers and athletes at the practice, and offers home visits in Ribeauvillé. Book on Doctolib or call +33 6 24 63 86 02."),
   access_t="Coming from Ribeauvillé",
   access=["Practice less than 1 km from the Ribeauvillé boundary","Street level, accessible","Free parking in front of the practice","Monday to Friday 9 am to 7 pm, Saturday 9 am to 12 pm"],
   home_t="Home visits in Ribeauvillé",
   home="Ghazal offers home visits in Ribeauvillé and neighboring villages (Bergheim, Guémar, Ostheim, Rodern, Rorschwihr, Saint-Hippolyte…). A home visit costs €75, travel included. Ideal for new parents, people with reduced mobility and older patients.",
   care_t="Who is it for?",
   faqs=[("Is the practice far from Ribeauvillé?","No. The practice is at 1 Rue des Artisans in Bergheim, less than 1 km from the Ribeauvillé town boundary (68150), with free parking."),
         ("Do you do home visits in Ribeauvillé?","Yes. A home visit costs €75, travel included. Call or text +33 6 24 63 86 02."),
         ("How do I book?","On Doctolib, or by phone or text at +33 6 24 63 86 02.")]),
 "fa": dict(
   page=dict(nav="استئوپات ریبوویله", icon="pin",
     title="استئوپات فارسی‌زبان نزدیک ریبوویله (68150) – غزل زوآشکیانی",
     desc="استئوپات D.O. فارسی‌زبان در کمتر از ۱ کیلومتری ریبوویله (68150): مطب در 1 Rue des Artisans، برگهایم و ویزیت در منزل در ریبوویله. نوزادان، بارداری، بزرگسالان، ورزشکاران.",
     h1="استئوپات برای بیماران ریبوویله (68150)",
     brief="مطب غزل زوآشکیانی، استئوپات D.O.، در نشانی 1 Rue des Artisans در برگهایم (68750) و در کمتر از ۱ کیلومتری مرز ریبوویله (68150) قرار دارد. او نوزادان، زنان باردار، بزرگسالان، نوجوانان و ورزشکاران را در مطب می‌پذیرد و در ریبوویله ویزیت در منزل نیز انجام می‌دهد. نوبت را در Doctolib رزرو کنید یا با ‎+33 6 24 63 86 02‎ تماس بگیرید."),
   access_t="دسترسی از ریبوویله",
   access=["مطب در کمتر از ۱ کیلومتری مرز ریبوویله","طبقه همکف، با دسترسی آسان","پارکینگ رایگان جلوی مطب","دوشنبه تا جمعه ۹ تا ۱۹، شنبه ۹ تا ۱۲"],
   home_t="ویزیت در منزل در ریبوویله",
   home="در ریبوویله و روستاهای اطراف (برگهایم، گمار، اوستهایم، رودرن، رورشویر، سن‌هیپولیت و…) ویزیت در منزل انجام می‌دهد. هزینهٔ ویزیت در منزل ۷۵ یورو است و رفت‌وآمد را شامل می‌شود. مناسب برای والدین تازه، افراد کم‌توان حرکتی و سالمندان.",
   care_t="برای چه کسانی؟",
   faqs=[("آیا مطب از ریبوویله دور است؟","خیر. مطب در نشانی 1 Rue des Artisans در برگهایم، در کمتر از ۱ کیلومتری مرز ریبوویله (68150) قرار دارد و پارکینگ رایگان دارد."),
         ("آیا در ریبوویله ویزیت در منزل انجام می‌دهید؟","بله. هزینهٔ ویزیت در منزل ۷۵ یورو است و رفت‌وآمد را شامل می‌شود. تماس یا پیامک: ‎+33 6 24 63 86 02‎"),
         ("چطور نوبت بگیرم؟","در Doctolib، یا با تماس تلفنی یا پیامک به ‎+33 6 24 63 86 02‎.")]),
}
for _l in RIB: T[_l]["osteopathe-ribeauville"] = RIB[_l]["page"]

# ---------------------------------------------------------------- helpers
def url(lang, slug):
    path = "" if slug == "index" else f"{slug}.html"
    return BASE + ("" if lang == "fr" else f"{lang}/") + path

def rel(lang, slug, from_lang):
    up = "" if from_lang == "fr" else "../"
    sub = "" if lang == "fr" else f"{lang}/"
    return up + sub + ("index.html" if slug == "index" else f"{slug}.html")

def esc(s): return html.escape(s, quote=True)

def business_ld():
    return {
      "@type": ["MedicalBusiness", "LocalBusiness"], "@id": BASE + "#cabinet",
      "name": "Ghazal Zooashkiany – Ostéopathe D.O.", "url": BASE,
      "image": BASE + "assets/portrait.jpg", "logo": BASE + "assets/logo.png", "telephone": "+33624638602",
      "address": {"@type": "PostalAddress", "streetAddress": "1 Rue des Artisans", "postalCode": "68750",
                  "addressLocality": "Bergheim", "addressRegion": "Haut-Rhin, Grand Est", "addressCountry": "FR"},
      "areaServed": ["Bergheim", "Ribeauvillé", "Rodern", "Rorschwihr", "Mittelwihr", "Saint-Hippolyte", "Sélestat", "Colmar"],
      "openingHoursSpecification": [
          {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday"], "opens": "09:00", "closes": "19:00"},
          {"@type": "OpeningHoursSpecification", "dayOfWeek": "Saturday", "opens": "09:00", "closes": "12:00"}],
      "priceRange": "60 € – 75 €", "currenciesAccepted": "EUR", "paymentAccepted": "Cash, Check",
      "availableLanguage": ["fr", "en", "fa"],
      "founder": {"@id": BASE + "#ghazal"},
      "sameAs": [DOCTOLIB, INSTAGRAM, LINKEDIN],
      "potentialAction": {"@type": "ReserveAction", "target": DOCTOLIB},
    }

def person_ld():
    return {
      "@type": "Person", "@id": BASE + "#ghazal", "name": "Ghazal Zooashkiany", "alternateName": "غزل زوآشکیانی",
      "jobTitle": "Ostéopathe D.O.", "image": BASE + "assets/portrait.jpg",
      "worksFor": {"@id": BASE + "#cabinet"}, "knowsLanguage": ["fr", "en", "fa"],
      "alumniOf": {"@type": "EducationalOrganization", "name": "Collège Ostéopathique de Strasbourg (COS Europe)"},
      "hasCredential": {"@type": "EducationalOccupationalCredential", "credentialCategory": "Diplôme d'Ostéopathe D.O.", "dateCreated": "2025"},
      "identifier": {"@type": "PropertyValue", "propertyID": "RPPS", "value": "10111124938"},
      "knowsAbout": ["Ostéopathie", "Ostéopathie pédiatrique", "Ostéopathie de la femme enceinte", "Ostéopathie du sport", "Articulation temporo-mandibulaire"],
      "sameAs": [LINKEDIN, INSTAGRAM, DOCTOLIB],
    }

def jsonld(lang, slug, page, faqs):
    graph = [business_ld(), person_ld(),
      {"@type": "WebPage", "@id": url(lang, slug), "url": url(lang, slug), "name": page["title"],
       "description": page["desc"], "inLanguage": lang, "dateModified": UPDATED,
       "about": {"@id": BASE + "#cabinet"}, "author": {"@id": BASE + "#ghazal"}}]
    crumbs = [{"@type": "ListItem", "position": 1, "name": UI[lang]["home"], "item": url(lang, "index")}]
    if slug != "index":
        crumbs.append({"@type": "ListItem", "position": 2, "name": page["nav"], "item": url(lang, slug)})
    graph.append({"@type": "BreadcrumbList", "itemListElement": crumbs})
    if faqs:
        graph.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]})
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)

# ---------------------------------------------------------------- layout
def head(lang, slug, page, faqs):
    up = "" if lang == "fr" else "../"
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{url(l, slug)}">\n' for l in LANGS)
    return f"""<!doctype html>
<html lang="{lang}" dir="{'rtl' if lang == 'fa' else 'ltr'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(page['title'])}</title>
<meta name="description" content="{esc(page['desc'])}">
<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
<meta name="author" content="Ghazal Zooashkiany">
<meta name="theme-color" content="#a64b2a">
<link rel="canonical" href="{url(lang, slug)}">
{alts}<link rel="alternate" hreflang="x-default" href="{url('fr', slug)}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(page['title'])}">
<meta property="og:description" content="{esc(page['desc'])}">
<meta property="og:url" content="{url(lang, slug)}">
<meta property="og:image" content="{BASE}assets/portrait.jpg">
<meta property="og:locale" content="{ {'fr':'fr_FR','en':'en_GB','fa':'fa_IR'}[lang] }">
<link rel="icon" href="{up}assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="{up}assets/favicon-96.png" type="image/png" sizes="96x96">
<link rel="apple-touch-icon" href="{up}assets/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600&family=Inter:wght@400;500;600;700{'&family=Vazirmatn:wght@400;500;600;700' if lang == 'fa' else ''}&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}assets/style.css?v={CSSV}">
<script type="application/ld+json">
{jsonld(lang, slug, page, faqs)}
</script>
</head>
<body>
"""

def header(lang, slug):
    u, t = UI[lang], T[lang]
    def a(s):
        cls = "link active" if s == slug else "link"
        return f'<a class="{cls}" href="{rel(lang, s, lang)}">{t[s]["nav"]}</a>'
    sub = "".join(f'<li><a href="{rel(lang, s, lang)}">{t[s]["nav"]}</a></li>' for s in CARE)
    forwho_active = " active" if slug in CARE else ""
    names = {"fr": "FR", "en": "EN", "fa": "فارسی"}
    switch = '<span class="sep" aria-hidden="true">·</span>'.join(
        f'<b class="lang current" lang="{l}" aria-current="true">{names[l]}</b>' if l == lang else
        f'<a class="lang" href="{rel(l, slug, lang)}" hreflang="{l}" lang="{l}">{names[l]}</a>' for l in LANGS)
    return f"""<div class="topbar"><div class="wrap">
  <a href="{PHONE_HREF}" aria-label="{u['contact_me']} ({PHONE_INTL})">{ico('phone')}{u['contact_me']}</a>
  <span class="hide-sm">{ico('clock')}{u['hours_short']}</span>
  <span class="hide-sm">{ico('pin')}{u['addr_short']}</span>
  <nav class="langs" aria-label="Language">{switch}</nav>
</div></div>
<header class="site"><div class="wrap nav">
  <a class="logo" href="{rel(lang, 'index', lang)}"><span class="mark">G</span><span><b>Ghazal Zooashkiany</b><small>{u['tagline']}</small></span></a>
  <button class="burger" aria-label="{u['menu']}" aria-expanded="false" onclick="this.setAttribute('aria-expanded',document.querySelector('.menu').classList.toggle('open'));document.documentElement.classList.toggle('menu-open')">{ico('menu')}</button>
  <ul class="menu">
    <li>{a('osteopathie')}</li>
    <li class="has-sub"><a class="link{forwho_active}" href="{rel(lang, 'index', lang)}#pour-qui">{u['forwho']}<span class="caret" aria-hidden="true"> ▾</span></a><ul class="sub">{sub}</ul></li>
    <li>{a('consultations-tarifs')}</li>
    <li>{a('a-propos')}</li>
    <li>{a('contact')}</li>
    <li><a class="btn" href="{DOCTOLIB}" target="_blank" rel="noopener">{u['book_short']}</a></li>
  </ul>
</div></header>
<main>
"""

# FAQ answers open and close smoothly
FAQ_JS = "<script>document.querySelectorAll('.faq details').forEach(d=>{const s=d.querySelector('summary');s.addEventListener('click',e=>{if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;e.preventDefault();if(d._a)return;const c=getComputedStyle(d),from=d.offsetHeight,opening=!d.open;if(opening)d.open=true;const to=opening?d.offsetHeight:s.offsetHeight+parseFloat(c.paddingTop)+parseFloat(c.paddingBottom)+parseFloat(c.borderTopWidth)+parseFloat(c.borderBottomWidth);d.style.overflow='hidden';d._a=d.animate({height:[from+'px',to+'px']},{duration:280,easing:'cubic-bezier(.4,0,.2,1)'});d._a.onfinish=()=>{if(!opening)d.open=false;d.style.overflow='';d._a=null}})})</script>"
# closing the phone menu when a link is tapped
MENU_JS = "<script>document.querySelectorAll('.menu a').forEach(a=>a.addEventListener('click',()=>{document.querySelector('.menu').classList.remove('open');document.documentElement.classList.remove('menu-open')}))</script>"

def footer(lang, slug=None):
    u, t = UI[lang], T[lang]
    up = "" if lang == "fr" else "../"
    pages = "".join(f'<li><a href="{rel(lang, s, lang)}">{t[s]["nav"]}</a></li>' for s in MAIN)
    care = "".join(f'<li><a href="{rel(lang, s, lang)}">{t[s]["nav"]}</a></li>' for s in CARE)
    return f"""</main>
<section class="cta"><div class="wrap">
  <div><h2>{u['cta_title']}</h2><p>{u['cta_text']}</p></div>
  <div class="actions"><a class="btn light" href="{DOCTOLIB}" target="_blank" rel="noopener">{ico('calendar')}Doctolib</a>
  <a class="btn outline-light" href="{PHONE_HREF}">{ico('phone')}{u['contact_me']}</a></div>
</div></section>
<footer class="site"><div class="wrap">
  <div class="fgrid">
    <div><h4>Ghazal Zooashkiany</h4><p>{u['f_about']}</p><div style="margin-top:1rem">{SOCIAL}</div></div>
    <div><h4>{u['f_pages']}</h4><ul>{pages}</ul></div>
    <div><h4>{u['f_care']}</h4><ul>{care}</ul></div>
    <div><h4>{u['f_contact']}</h4><ul><li>1 Rue des Artisans<br>68750 Bergheim</li><li><a href="{PHONE_HREF}">{ph(lang)}</a></li><li>{u['hours_short']}</li><li><a href="{rel(lang, 'osteopathe-ribeauville', lang)}">{t['osteopathe-ribeauville']['nav']}</a></li><li><a href="{DOCTOLIB}" target="_blank" rel="noopener">Doctolib</a></li></ul></div>
  </div>
  <div class="fbottom"><span>© {UPDATED[:4]} Ghazal Zooashkiany – {u['tagline']}</span><a href="{up}mentions-legales.html">{u['legal']}</a></div>
</div></footer>
{'<script src="' + up + 'assets/reviews.js" defer></script>' if slug == 'index' else ''}
{FAQ_JS}
{MENU_JS}
</body>
</html>
"""

def facts_row(lang):
    items = [("clock", L("Séance de 45 min à 1 h", "45 min to 1 hr sessions"))]
    return '<ul class="facts">' + "".join(f"<li>{ico(i)}<span>{t}</span></li>" for i, t in items) + "</ul>"

def pagehead(lang, slug, page, img=None):
    u = UI[lang]
    up = "" if lang == "fr" else "../"
    if slug == "a-propos":
        return f"""<section class="pagehead about-head"><div class="wrap">
  <div class="about-img"><img src="{up}assets/portrait.jpg" alt="Ghazal Zooashkiany" width="700" height="1244"></div>
  <div><nav class="crumbs" aria-label="breadcrumb"><a href="{rel(lang, 'index', lang)}">{u['home']}</a> › {page['nav']}</nav>
  <h1>{page['h1']}</h1></div>
</div></section>
"""
    return f"""<section class="pagehead{' short' if slug == 'consultations-tarifs' else ''}"><div class="wrap">
  <nav class="crumbs" aria-label="breadcrumb"><a href="{rel(lang, 'index', lang)}">{u['home']}</a> › {page['nav']}</nav>
  <h1>{page['h1']}</h1>
  {'' if slug in ('consultations-tarifs', 'contact') else f"<p class='intro'>{page['brief']}</p>" + (f"<p class='intro-note'>{ico('info')}<span>{page['brief_note']}</span></p>" if page.get('brief_note') else '') + ('' if slug == 'contact' else facts_row(lang))}
</div></section>
"""

def faq_html(lang, faqs):
    items = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faqs)
    return f'<section class="tint"><div class="wrap narrow faq"><h2>{UI[lang]["faq"]}</h2>{items}</div></section>\n'

def care_cards(lang, exclude=None):
    t = T[lang]
    short = {
      "fr": {"nourrissons-enfants":"Inconforts, asymétries posturales, en complément du suivi pédiatrique.","grossesse-post-partum":"Tensions du dos, du bassin et post-partum, avec des techniques douces.","adultes-adolescents":"Dos, nuque, tensions musculaires, posture et croissance.","sportifs":"Mobilité, tensions, récupération et prévention.","machoire-atm":"Serrement des dents, craquements et tensions de la mâchoire.","consultations-tarifs":"Visites à domicile à Bergheim, Ribeauvillé et environs, 75 €."},
      "en": {"nourrissons-enfants":"Discomfort and postural asymmetry, alongside pediatric care.","grossesse-post-partum":"Back, pelvis and postpartum discomfort, with gentle techniques.","adultes-adolescents":"Back, neck, muscle tension, posture and growth.","sportifs":"Mobility, tension, recovery and prevention.","machoire-atm":"Teeth clenching, clicking and jaw tension.","consultations-tarifs":"Home visits in Bergheim, Ribeauvillé and nearby, €75."},
    }
    short = {k: L(short["fr"][k], v) for k, v in short["en"].items()}
    home_label = L("À domicile", "Home visits")
    cards = ""
    for s in CARE:
        if s == exclude: continue
        title = home_label if s == "consultations-tarifs" else t[s]["nav"]
        icon = "home" if s == "consultations-tarifs" else t[s]["icon"]
        cards += f'<a class="card" href="{rel(lang, s, lang)}"><div class="badge">{ico(icon)}</div><h3>{title}</h3><p>{short[s]}</p><span class="more">{UI[lang]["more"]} {ico("arrow")}</span></a>'
    return cards

# ---------------------------------------------------------------- page bodies
def body_index(lang):
    fr = lang == "fr"
    _approach_default = f"""<p>{L('Chaque patient est unique. Elle prend le temps de comprendre votre motif de consultation, vos antécédents et vos habitudes de vie. Son approche est globale : elle s’intéresse à la zone douloureuse, mais aussi à la posture, à la mobilité et aux tensions qui peuvent contribuer à votre inconfort.', 'Ghazal takes the time to understand the reason for your visit, your history and your lifestyle because every patient is unique. Her approach looks at the whole body: not just the painful area, but also posture, mobility and the tensions that may contribute to your discomfort.')}</p>
    <ul class="checks">{''.join(f'<li>{x}</li>' for x in (L(['Mobilisations articulaires','Relâchement myofascial','Techniques douces','Approches viscérales et crânio-sacrées, si pertinent'], ['Joint mobilization','Myofascial release','Gentle techniques','Visceral and craniosacral approaches, when appropriate'])))}</ul>"""
    t, u = T[lang]["index"], UI[lang]
    fr = lang == "fr"
    up = "" if fr else "../"
    li = {"fr": 0, "en": 1}.get(lang, 2)
    note = {"fr": "", "en": " · translated from French", "fa": " · ترجمه از فرانسوی"}[lang]
    rv = "".join(
        f'<div class="card review"><div class="rv-stars" aria-label="5/5">★★★★★</div><blockquote dir="auto">{esc(r[lang])}</blockquote>'
        f'<cite>{GOOGLE_G}<bdi>{r["name"]}</bdi> · {MONTHS[r["month"]][li]}{note}</cite></div>'
        for r in REVIEWS if r[lang])
    tags = L(["Douceur", "Explications des manipulations", "Écoute active", "Rendez-vous d'urgence"], ["Gentleness", "Explains each technique", "Active listening", "Urgent appointments"])
    return f"""<section class="hero"><div class="wrap hero-grid">
  <div>
    <h1>{t['h1']}</h1>
    <p class="lead">{t['brief']}</p>
    <div class="actions"><a class="btn" href="{DOCTOLIB}" target="_blank" rel="noopener">{ico('calendar')}<span class="lg">{u['book']}</span><span class="sm">{u['book_short']}</span></a>
    <a class="btn ghost" href="{PHONE_HREF}">{ico('phone')}{u['contact_me']}</a></div>
    <div class="facts">
      <div class="fact">{ico('award')}<span><strong>{L('Ostéopathe D.O.', 'Osteopath D.O.')}</strong>COS Europe</span></div>
      <div class="fact">{ico('clock')}<span><strong>{L('Lun – Ven · 9h – 19h', 'Mon – Fri · 9 am – 7 pm')}</strong>{L('Sam · 9h – 12h', 'Sat · 9 am – 12 pm')}</span></div>
    </div>
  </div>
  <div class="hero-img"><img src="{up}assets/portrait.jpg" alt="{L('Ghazal Zooashkiany, ostéopathe D.O. à Bergheim', 'Ghazal Zooashkiany, osteopath D.O. in Bergheim')}" width="700" height="1244"></div>
</div></section>

<section id="pour-qui"><div class="wrap">
  <h2>{L('Une ostéopathie adaptée à chaque âge', 'Osteopathy for every age and stage')}</h2>
  <p class="lead">{L('Choisissez votre situation pour découvrir comment se déroule la prise en charge.', 'Choose your situation to see how care works.')}</p>
  <div class="grid g3">{care_cards(lang)}</div>
</div></section>

<section class="blush"><div class="wrap split">
  <img src="{up}assets/salle-de-soin.jpg" alt="{L('Salle de soin du cabinet d’ostéopathie à Bergheim', 'Treatment room at the Bergheim practice')}" loading="lazy">
  <div>
    <p class="eyebrow">{L('Son approche', "Ghazal's approach")}</p>
    <h2>{L('L’écoute, la douceur et une prise en charge personnalisée', 'Listening, gentleness and personalized care')}</h2>
    {fa_approach() if lang == 'fa' else _approach_default}
    <div class="actions" style="margin-top:1.6rem"><a class="btn ghost" href="{rel(lang,'osteopathie',lang)}">{L('Découvrir l’ostéopathie', 'About osteopathy')} {ico('arrow')}</a></div>
  </div>
</div></section>

<section><div class="wrap">
  {'' if lang == 'fa' else f'<p class="eyebrow">{L("Avis patients", "Patient reviews")}</p>'}
  <h2>{L('Ce que disent ses patients', "What Ghazal's patients say")}</h2>
  <a class="rating-badge" href="{GOOGLE}" target="_blank" rel="noopener">{GOOGLE_G}<b data-rating>{L('5,0', '5.0')}</b><span class="rv-stars" aria-hidden="true">★★★★★</span><span><span data-count>36</span> {L('avis Google', 'Google reviews')}</span></a>
  <div class="tags">{''.join(f'<span>{x}</span>' for x in tags)}</div>
  <div class="rv-carousel" data-lang="{lang}" data-key="{PLACES_KEY}" data-place="{PLACE_ID}" data-review-word="{L('Avis Google', 'Google review')}"><div class="rv-track">{rv}</div></div>
  <div class="rv-ask">
    <div>
      <p class="eyebrow">{L('Votre avis compte', 'Your feedback matters')}</p>
      <h3>{L('Vous avez consulté Ghazal ?', 'Been to see Ghazal?')}</h3>
      <p>{L("Partager votre expérience en quelques mots aide d'autres patients à trouver le bon accompagnement.", 'Sharing your experience in a few words helps other patients find the right care.')}</p>
      <div class="actions"><a class="btn" href="{REVIEW_URL}" target="_blank" rel="noopener">{GOOGLE_G}{L('Laisser un avis sur Google', 'Leave a Google review')}</a>
      <a class="more" href="{GOOGLE}" target="_blank" rel="noopener">{L('Lire tous les avis', 'Read all reviews')} {ico('arrow')}</a></div>
    </div>
    <figure class="rv-qr"><img src="{up}assets/avis-google-qr.png" alt="{L('QR code pour laisser un avis Google', 'QR code to leave a Google review')}" width="132" height="132"><figcaption>{L("Scannez avec l'appareil photo de votre téléphone", 'Scan with your phone camera')}</figcaption></figure>
  </div>
</div></section>

<section class="tint"><div class="wrap">
  <div class="grid g3" style="margin-top:0">
    <div class="card"><div class="badge">{ico('pin')}</div><h3>{L('Adresse du cabinet', 'Practice location')}</h3><p>{L('1 Rue des Artisans, Bergheim. Rez-de-chaussée, parking gratuit.', '1 Rue des Artisans, Bergheim. Street level, free parking.')}</p><a class="more" href="{rel(lang,'contact',lang)}">{L('Plan d’accès', 'Directions')} {ico('arrow')}</a></div>
    <div class="card"><div class="badge">{ico('home')}</div><h3>{L('À domicile', 'Home visits')}</h3><p>{L('Bergheim, Ribeauvillé, Rodern, Rorschwihr, Mittelwihr et environs.', 'Bergheim, Ribeauvillé, Rodern, Rorschwihr, Mittelwihr and nearby.')}</p><a class="more" href="{rel(lang,'consultations-tarifs',lang)}">{L('Tarifs', 'Fees')} {ico('arrow')}</a></div>
    <div class="card"><div class="badge">{ico('sun')}</div><h3>{L('Urgences', 'Urgent care')}</h3><p>{L('En dehors des horaires et le dimanche, appelez pour une consultation urgente.', 'Outside opening hours and on Sundays, call for an urgent appointment.')}</p><a class="more" href="{PHONE_HREF}">{u['contact_me']} {ico('arrow')}</a></div>
  </div>
</div></section>
"""

def fa_approach():
    a = APPROACH_FA
    return "".join(f"<p>{p}</p>" for p in a["paras"]) + '<ul class="checks">' + "".join(f"<li>{x}</li>" for x in a["items"]) + "</ul>"

def fa_whatis():
    w = WHATIS_FA
    return f"<h2>{w['h2']}</h2>" + "".join(f"<p>{p}</p>" for p in w["paras"])

def body_osteo(lang):
    fr = lang == "fr"
    _whatis_default = f"""    <h2>{L('Une thérapie manuelle centrée sur la mobilité', 'A hands-on therapy focused on mobility')}</h2>
<p>{L('L’ostéopathie est une approche manuelle reconnue en France depuis 2002. Elle s’intéresse aux troubles fonctionnels du corps : des gênes, douleurs ou tensions sans lésion grave, liées à une perte de mobilité des articulations, des muscles, des fascias ou des viscères.', 'Osteopathy is a hands-on approach legally recognized in France since 2002. It addresses functional problems: discomfort, pain or tension without serious injury, linked to reduced mobility of joints, muscles, fascia or organs.')}</p>
<p>{L('L’ostéopathe ne pose pas de diagnostic médical et ne prescrit pas de médicaments. Il travaille en complément de votre médecin, et vous oriente vers lui si la situation le nécessite.', 'An osteopath does not make medical diagnoses or prescribe medication. Osteopathy works alongside your doctor, and you will be referred to them if needed.')}</p>"""
    fr = lang == "fr"; up = "" if fr else "../"
    tech = [("hand", L("Mobilisations articulaires", "Joint mobilization"), L("Pour retrouver de la mobilité et de l'aisance dans le mouvement.", "To regain mobility and ease of movement.")),
            ("leaf", L("Relâchement myofascial", "Myofascial release"), L("Pour relâcher les tensions des muscles et des tissus.", "To release tension in muscles and soft tissue.")),
            ("heart", L("Techniques douces", "Gentle techniques"), L("Adaptées à chacun, y compris aux tout-petits et aux femmes enceintes.", "Suitable for everyone, including babies and pregnant women.")),
            ("activity", L("Viscéral & crânio-sacré", "Visceral & craniosacral"), L("Lorsque cela est pertinent, en complément des autres approches.", "When appropriate, alongside the other approaches."))]
    steps = (L([("L'échange","Ghazal fait le point avec vous sur votre motif de consultation, vos antécédents médicaux et vos habitudes de vie."),("Le bilan","Elle observe votre posture et teste la mobilité des différentes zones pour repérer les tensions."),("Le traitement","Un traitement adapté à votre corps et à vos besoins, suivi de conseils personnalisés pour votre quotidien.")], [("Case history","Ghazal discusses with you the reason for your visit, your medical history and your lifestyle."),("Assessment","She looks at your posture and tests the mobility of different areas to find tension."),("Treatment","A treatment tailored to your body and your needs, followed by personalized advice for everyday life.")]))
    faqs = FAQ_GENERAL[lang]
    return (f"""<section><div class="wrap">
  <div class="split" style="align-items:start"><div>
    {fa_whatis() if lang == 'fa' else _whatis_default}
  </div><img src="{up}assets/salle-de-soin.jpg" alt="{L('Salle de soin', 'Treatment room')}" loading="lazy"></div>
</div></section>
<section class="blush"><div class="wrap">
  <h2>{L('Des techniques adaptées à chaque patient', 'Techniques adapted to each patient')}</h2>
  <div class="grid g4">{''.join(f'<div class="card"><div class="badge">{ico(i)}</div><h3>{h}</h3><p>{p}</p></div>' for i, h, p in tech)}</div>
  <div class="photo-pair">
    <img src="{up}assets/traitement-epaule.jpg" alt="{L("Ghazal Zooashkiany traitant l'épaule d'un patient", "Ghazal Zooashkiany treating a patient's shoulder")}" loading="lazy">
    <img src="{up}assets/bilan-epaule.jpg" alt="{L("Ghazal Zooashkiany évaluant la mobilité de l'épaule d'un patient assis", "Ghazal Zooashkiany assessing a seated patient's shoulder mobility")}" loading="lazy">
  </div>
</div></section>
<section><div class="wrap">
  <h2>{L('Comment se déroule une séance ?', 'What happens in a session?')}</h2>
  <div class="grid g3 steps">{''.join(f'<div class="card"><h3>{h}</h3><p>{p}</p></div>' for h, p in steps)}</div>
</div></section>
""" + faq_html(lang, faqs)), faqs

FAQ_GENERAL = {
 "fr": [("Faut-il une ordonnance pour consulter un ostéopathe ?","Non, l'ostéopathe est un professionnel de premier contact : vous pouvez consulter directement."),
        ("Combien de temps dure une séance ?","Environ 45 minutes à 1 heure pour un adulte, un peu moins pour un bébé."),
        ("Que dois-je apporter ?","Vos éventuels examens (radios, IRM, comptes-rendus) et une tenue confortable. Le paiement se fait en espèces ou par chèque."),
        ("L'ostéopathie est-elle prise en charge par l'assurance ?","Elle n'est pas remboursée par l'Assurance Maladie, mais de nombreuses mutuelles prennent en charge une partie des séances. Une facture vous est remise."),
        ("Combien de séances sont nécessaires ?","Souvent une à trois séances pour une gêne récente. Un point est fait à la fin de chaque séance.")],
 "en": [("Do I need a referral to see an osteopath?","No, osteopaths in France are first-contact practitioners: you can book directly."),
        ("How long does a session last?","About 45 minutes to 1 hour for adults, a little less for babies."),
        ("What should I bring?","Any recent scans or reports (X-ray, MRI) and comfortable clothing. Payment is by cash or check."),
        ("Is osteopathy covered by insurance?","It is not covered by the French national health insurance, but many private insurers (mutuelles) reimburse part of the cost. You receive an invoice."),
        ("How many sessions will I need?","Often one to three sessions for a recent problem. Progress is reviewed at the end of each session.")],
}

def extra_html(c):
    if "extra" not in c: return ""
    h, p = c["extra"]
    return f'<div class="highlight">{ico("award")}<div><strong>{h}</strong><p>{p}</p></div></div>'

def body_care(lang, slug):
    c = CARE_BODY[lang][slug]; fr = lang == "fr"
    return (f"""<section><div class="wrap split" style="align-items:start">
  <div><h2>{c['reasons_t']}</h2><ul class="checks">{''.join(f'<li>{r}</li>' for r in c['reasons'])}</ul></div>
  <div><h2>{L('Comment ça se passe ?', 'What to expect')}</h2><p>{c['session']}</p>
  {extra_html(c)}<div class="note">{ico('info')}<span><strong>{L('Bon à savoir', 'Good to know')} : </strong>{c['note']}</span></div>
  <div class="actions" style="margin-top:1.6rem"><a class="btn" href="{DOCTOLIB}" target="_blank" rel="noopener">{ico('calendar')}{UI[lang]['book']}</a></div></div>
</div></section>
""" + faq_html(lang, c["faqs"]) + f"""<section><div class="wrap"><h2>{L('Autres consultations', 'Other consultations')}</h2><div class="grid g3">{care_cards(lang, exclude=slug)}</div></div></section>
"""), c["faqs"]

def body_fees(lang):
    fr = lang == "fr"
    rows = (L([("Consultation au cabinet","Adultes, enfants, nourrissons · 45 min à 1 h","60 €"),("Consultation d'urgence le dimanche","Selon disponibilités, sur demande téléphonique","70 €"),("Consultation à domicile","Déplacement compris dans un rayon de 15 km","75 €")], [("Consultation at the practice","Adults, children, babies · 45 min to 1 hr","€60"),("Urgent Sunday consultation","Subject to availability, on request by phone","€70"),("Home visit","Travel included within 15 km","€75")]))
    faqs = (L([("Quels moyens de paiement acceptez-vous ?","Uniquement les espèces et les chèques. Les cartes bancaires ne sont pas acceptées."),
             ("La consultation est-elle remboursée ?","Elle n'est pas remboursée par l'Assurance Maladie et la Carte Vitale n'est pas acceptée. De nombreuses mutuelles remboursent une partie des séances : une facture vous est remise."),
             ("Comment demander une visite à domicile ?","Par téléphone ou SMS au 06 24 63 86 02, en précisant votre commune et le motif de consultation."),
             ("Comment obtenir un rendez-vous le dimanche ?","Pour une urgence, appelez le 06 24 63 86 02. Des créneaux peuvent être proposés selon les disponibilités.")], [("Which payment methods do you accept?","Cash and check only. Cards are not accepted."),
             ("Is the consultation reimbursed?","It is not covered by the French national health insurance (Assurance Maladie) and the Carte Vitale is not accepted. Many private insurers (mutuelles) will reimburse part of the cost: you will receive an invoice."),
             ("How do I request a home visit?","Call or text +33 6 24 63 86 02 with your town and the reason for your visit."),
             ("How can I get a Sunday appointment?","For urgent needs, call +33 6 24 63 86 02. Slots may be offered depending on availability.")]))
    zone = ["Bergheim","Ribeauvillé","Rodern","Rorschwihr","Mittelwihr","Saint-Hippolyte","Guémar","Ostheim"] + (L([ "et environs"], ["and nearby"]))
    return (f"""<section style="padding:8px 0 40px"><div class="wrap narrow">
  <div class="prices" style="margin-top:0">{''.join(f'<div class="price-row"><span>{a}<small>{b}</small></span><span class="amt">{c}</span></div>' for a, b, c in rows)}</div>
  <div class="note">{ico('info')}<span><strong>{UI[lang]['cash']}.</strong> {L('Cartes bancaires non acceptées. Consultation non remboursée par l’Assurance Maladie, Carte Vitale non acceptée. Facture remise pour votre mutuelle.', 'Cards not accepted. Not covered by French national health insurance; Carte Vitale not accepted. Invoice provided for your private insurer.')}</span></div>
</div></section>
<section class="blush" style="padding-top:52px"><div class="wrap narrow">
  <h2>{L('Ghazal peut venir chez vous', 'Ghazal can come to you')}</h2>
  <p>{L('Des consultations à domicile sont possibles dans un rayon de 15 km autour du cabinet, déplacement compris. Au-delà, un supplément peut s’appliquer et vous sera précisé au préalable. Idéal pour les jeunes parents, les personnes à mobilité réduite ou les seniors.', 'Home visits are available within 15 km of the practice, travel included. Beyond that, a supplement may apply and will be agreed in advance. Ideal for new parents, people with reduced mobility and older patients.')}</p>
  <div class="zone">{''.join(f'<span>{z}</span>' for z in zone)}</div>
  <div class="actions" style="margin-top:1.6rem"><a class="btn" href="{PHONE_HREF}">{ico('phone')}{L('Demander une visite', 'Request a home visit')}</a></div>
</div></section>
""" + faq_html(lang, faqs)), faqs

def body_about(lang):
    fr = lang == "fr"; up = "" if fr else "../"
    items = (L(["Diplôme d'Ostéopathe D.O. – Collège Ostéopathique de Strasbourg (COS Europe), 2025","Expérience en cabinet à Berrwiller (2025 – 2026)","Mémoire : « Santé des ostéopathes en France »","Bac +4 en éducation physique et entraînement sportif, spécialisée en musculation et natation","Consultations en français, anglais et persan","N° RPPS : 10111124938"], ["Osteopathy diploma (D.O.) – Collège Ostéopathique de Strasbourg (COS Europe), 2025","Clinical practice in Berrwiller (2025 – 2026)","Dissertation: “The health of osteopaths in France”","Bac +4 in physical education and sports training, specializing in strength training and swimming","Consultations in English, French and Persian","RPPS no.: 10111124938"]))
    return f"""<section class="about-body"><div class="wrap narrow">
  <div>
    <h2>{L('Formation et expérience', 'Training and experience')}</h2>
    <p>{L('Formée au Collège Ostéopathique de Strasbourg, elle a choisi l’ostéopathie pour accompagner chaque patient avec écoute et douceur. Son parcours en éducation physique et en entraînement sportif, spécialisé en musculation et en natation, nourrit son regard sur le mouvement, la posture et la récupération.', 'Trained at the Collège Ostéopathique de Strasbourg, Ghazal chose osteopathy to care for each patient with attentiveness and gentleness. Her background in physical education and sports training, specializing in strength training and swimming, shapes how she looks at movement, posture and recovery.')}</p>
    <ul class="checks">{''.join(f'<li>{x}</li>' for x in items)}</ul>
    <div style="margin-top:1.4rem">{SOCIAL}</div>
  </div>
</div></section>
"""

def body_contact(lang):
    fr = lang == "fr"; up = "" if fr else "../"
    days = (L(["Lundi","Mardi","Mercredi","Jeudi","Vendredi","Samedi"], ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"]))
    wk, sat = L("9h – 19h", "9 am – 7 pm"), L("9h – 12h", "9 am – 12 pm")
    table = "".join(f"<tr><td>{d}</td><td>{wk}</td></tr>" for d in days[:5]) + f"<tr><td>{days[5]}</td><td>{sat}</td></tr>" + f"<tr><td>{L('Dimanche', 'Sunday')}</td><td>{L('Urgences uniquement', 'Urgent only')}</td></tr>"
    hours_note = f'<p class="hours-note">{L("Des rendez-vous d'urgence sont possibles en dehors de ces horaires, sur appel.", "Urgent appointments are possible outside these hours, by phone.")}</p>'
    row = lambda i, t, v: f'<div class="info-row"><div class="badge">{ico(i)}</div><div><strong>{t}</strong>{v}</div></div>'
    return f"""<section><div class="wrap">
  <div class="contact-grid" style="margin-top:0">
    <div>
      {row('pin', L('Adresse', 'Address'), '1 Rue des Artisans<br>68750 Bergheim' + (L('', ', France')))}
      {row('phone', L('Téléphone / SMS', 'Phone / text'), f'<a href="{PHONE_HREF}">{ph(lang)}</a>')}
      {row('calendar', L('Rendez-vous en ligne', 'Online booking'), f'<a href="{DOCTOLIB}" target="_blank" rel="noopener">Doctolib</a>')}
      {row('home', L('Accès', 'Access'), L('Rez-de-chaussée · Parking gratuit · À moins d’1 km de Ribeauvillé (68150)', 'Street level · Free parking · Less than 1 km from Ribeauvillé (68150)'))}
      {row('clock', L('Horaires', 'Opening hours'), f'<table class="hours">{table}</table>{hours_note}')}
      {row('globe', L('Langues', 'Languages'), 'Français · English · فارسی')}
    </div>
    <div class="map"><iframe loading="lazy" title="{L('Plan d’accès', 'Map')}" src="https://maps.google.com/maps?q=1+Rue+des+Artisans,+68750+Bergheim&z=15&output=embed&hl={lang}"></iframe></div>
  </div>
  <div class="gallery scroller"><img src="{up}assets/salle-attente.jpg" alt="{L('Salle d’attente du cabinet', 'Waiting room')}" loading="lazy"><img src="{up}assets/salle-de-soin.jpg" alt="{L('Salle de soin', 'Treatment room')}" loading="lazy"></div>
  <p class="disclaimer">{UI[lang]['disclaimer']}</p>
</div></section>
"""

def body_ribeauville(lang):
    r = RIB[lang]
    return f"""<section><div class="wrap split">
  <div>
    <h2>{r['access_t']}</h2>
    <ul class="checks">{''.join(f'<li>{x}</li>' for x in r['access'])}</ul>
    <div class="actions" style="margin-top:1.6rem"><a class="btn" href="{DOCTOLIB}" target="_blank" rel="noopener">{ico('calendar')}{UI[lang]['book_short']}</a><a class="btn ghost" href="{rel(lang, 'contact', lang)}">{ico('pin')}{T[lang]['contact']['nav']}</a></div>
  </div>
  <div class="map"><iframe loading="lazy" title="Map" src="https://maps.google.com/maps?q=1+Rue+des+Artisans,+68750+Bergheim&z=13&output=embed&hl={lang}"></iframe></div>
</div></section>
<section class="blush"><div class="wrap narrow">
  <h2>{r['home_t']}</h2><p>{r['home']}</p>
  <div class="actions" style="margin-top:1.6rem"><a class="btn" href="{PHONE_HREF}">{ico('phone')}{UI[lang]['contact_me']}</a></div>
</div></section>
<section><div class="wrap"><h2>{r['care_t']}</h2><div class="grid g3">{care_cards(lang)}</div></div></section>
""" + faq_html(lang, r["faqs"]), r["faqs"]

# ---------------------------------------------------------------- build
def build_page(lang, slug):
    global CUR; CUR = lang
    page = T[lang][slug]; faqs = None
    if slug == "index": body = body_index(lang)
    elif slug == "osteopathie": body, faqs = body_osteo(lang)
    elif slug in CARE: body, faqs = body_care(lang, slug)
    elif slug == "consultations-tarifs": body, faqs = body_fees(lang)
    elif slug == "a-propos": body = body_about(lang)
    elif slug == "contact": body = body_contact(lang)
    elif slug in LOCAL: body, faqs = body_ribeauville(lang)
    ph = "" if slug == "index" else pagehead(lang, slug, page)
    visible = header(lang, slug) + ph + body + footer(lang, slug)
    if lang == "fa":
        # keep Latin runs (D.O., street address) in left-to-right order inside Persian text, outside tags only
        for latin in ("D.O.", "1 Rue des Artisans", "68750 Bergheim"):
            visible = re.sub(re.escape(latin) + r'(?![^<]*>)', f'<bdi dir="ltr">{latin}</bdi>', visible)
    out = head(lang, slug, page, faqs) + visible
    path = os.path.join(ROOT, slug + ".html") if lang == "fr" else os.path.join(ROOT, lang, slug + ".html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(out)
    return path

def build_extras():
    # keep the hand-written legal page on the current stylesheet version
    import re
    lp = os.path.join(ROOT, "mentions-legales.html")
    legal = open(lp).read()
    open(lp, "w").write(re.sub(r"style\.css(\?v=[a-f0-9]+)?\"", f"style.css?v={CSSV}\"", legal))
    allp = MAIN + CARE + LOCAL
    # sitemap
    urls = ""
    for s in allp:
        for l in LANGS:
            alts = "".join(f'<xhtml:link rel="alternate" hreflang="{x}" href="{url(x, s)}"/>' for x in LANGS)
            urls += f"<url><loc>{url(l, s)}</loc><lastmod>{UPDATED}</lastmod>{alts}</url>\n"
    open(os.path.join(ROOT, "sitemap.xml"), "w").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + urls + "</urlset>\n")
    # robots: explicitly welcome search + AI crawlers
    bots = ["Googlebot", "Bingbot", "Google-Extended", "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User", "PerplexityBot", "Perplexity-User", "Applebot", "Applebot-Extended", "CCBot", "meta-externalagent"]
    robots = "".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots) + f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n"
    open(os.path.join(ROOT, "robots.txt"), "w").write(robots)
    # llms.txt: plain-language fact sheet for AI assistants
    fr = T["fr"]; en = T["en"]
    links_fr = "\n".join(f"- [{fr[s]['nav']}]({url('fr', s)}): {fr[s]['desc']}" for s in allp)
    links_en = "\n".join(f"- [{en[s]['nav']}]({url('en', s)}): {en[s]['desc']}" for s in allp)
    fa = T["fa"]
    links_fa = "\n".join(f"- [{fa[s]['nav']}]({url('fa', s)}): {fa[s]['desc']}" for s in allp)
    llms = f"""# Ghazal Zooashkiany – Ostéopathe D.O. à Bergheim (Haut-Rhin, Alsace, France)

> Cabinet d'ostéopathie de Ghazal Zooashkiany, ostéopathe D.O. diplômée du COS Europe Strasbourg (2025), RPPS 10111124938. 1 Rue des Artisans, 68750 Bergheim, à moins d'1 km de Ribeauvillé (68150). Nourrissons, femmes enceintes, adultes, sportifs, mâchoire (ATM). Consultations au cabinet et à domicile. Langues : français, anglais, persan.

## Informations clés / Key facts
- Nom / Name: Ghazal Zooashkiany, Ostéopathe D.O. (osteopath)
- Adresse / Address: 1 Rue des Artisans, 68750 Bergheim, France (rez-de-chaussée, parking gratuit / street level, free parking)
- Téléphone / Phone: +33 6 24 63 86 02 (appel ou SMS / call or text)
- Rendez-vous / Booking: {DOCTOLIB}
- Horaires / Hours: lundi–vendredi 9h–19h, samedi 9h–12h ; en dehors des horaires et le dimanche : urgences sur appel / Mon–Fri 9:00–19:00, Sat 9:00–12:00; outside hours and Sunday: urgent appointments by phone
- Tarifs / Fees: cabinet 60 € ; urgence dimanche 70 € ; domicile 75 € (déplacement inclus, 15 km)
- Paiement / Payment: espèces ou chèque uniquement, pas de carte bancaire / cash or check only, no cards
- Remboursement: non remboursé par l'Assurance Maladie, Carte Vitale non acceptée ; facture pour mutuelle
- Zone à domicile / Home-visit area: Bergheim, Ribeauvillé, Rodern, Rorschwihr, Mittelwihr, Saint-Hippolyte, Guémar, Ostheim et environs
- Langues / Languages: français, English, فارسی (persan / Persian / Farsi)
- Formation / Training: Diplôme d'Ostéopathe D.O., Collège Ostéopathique de Strasbourg (COS Europe), 2025
- Avis / Reviews: plus de 35 avis Google / 35+ Google reviews
- Instagram: {INSTAGRAM}
- LinkedIn: {LINKEDIN}

## Pages (français)
{links_fr}

## Pages (English)
{links_en}

## صفحات (فارسی / Persian)
{links_fa}

## Note
L'ostéopathie ne se substitue pas à un diagnostic médical. En cas d'urgence médicale : 15 ou 112.
"""
    open(os.path.join(ROOT, "llms.txt"), "w").write(llms)
    # favicon
    open(os.path.join(ROOT, "assets", "favicon.svg"), "w").write(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><circle cx="32" cy="32" r="32" fill="#a64b2a"/><text x="32" y="44" font-family="Georgia,serif" font-size="36" text-anchor="middle" fill="#fff">G</text></svg>')
    # 404
    open(os.path.join(ROOT, "404.html"), "w").write(
        f'<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Page introuvable</title><link rel="stylesheet" href="/ghazal-osteo/assets/style.css?v={CSSV}"></head><body><section><div class="wrap narrow"><h1>Page introuvable</h1><p class="lead">Cette page n’existe pas ou a été déplacée.</p><div class="actions" style="margin-top:1.5rem"><a class="btn" href="/ghazal-osteo/">Retour à l’accueil</a><a class="btn ghost" href="/ghazal-osteo/en/">English</a><a class="btn ghost" href="/ghazal-osteo/fa/">فارسی</a></div></div></section></body></html>')

if __name__ == "__main__":
    MISSING.clear()
    FAQ_GENERAL["fa"] = FAQ_GENERAL_FA
    for l in LANGS:
        for s in MAIN + CARE + LOCAL:
            build_page(l, s)
    build_extras()
    print("built", len(LANGS) * len(MAIN + CARE + LOCAL), "pages")
    if MISSING: print("untranslated Persian phrases:", *sorted(MISSING), sep="\n  ")
