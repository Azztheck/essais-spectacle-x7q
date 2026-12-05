"""Publie TOUS les essais vidéo sur une page web (GitHub Pages) : compresse chaque rendu pour le web, génère index.html, push.
python publier.py [--sans-push]"""
import os, sys, glob, json, subprocess, html, datetime

S = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(S, 'v'); os.makedirs(V, exist_ok=True)
T = os.path.join(S, '..', '..', 'tests_code')
DESC = json.load(open(os.path.join(S, 'descriptions.json'), encoding='utf-8'))
# numéro fixe par essai (Noé s'en sert pour dire lequel il veut) : jamais renuméroter, les nouveaux prennent le suivant
NUM_F = os.path.join(S, 'numeros.json'); NUM = json.load(open(NUM_F, encoding='utf-8')) if os.path.exists(NUM_F) else {}

# ordre d'affichage : sections → motifs de fichiers
# Sélection feu + encre (27/11) : en haut, dans cet ordre ; les autres V14M_/MIX_ restent hors ligne
SEL = ["MIX_q4_01_jet", "MIX_q4_02_libre", "MIX_q4_03_cj", "MIX_q4_04_pan", "MIX_q4_05_lave1", "MIX_q4_06_feu_encre", "MIX_q4_07_lave2", "MIX_q4_08_rouge", "MIX_q4_09_yanf", "MIX_q4_10_lave_feu", "MIX_q4_11_avale", "MIX_q4_12_aura", "MIX_q4_13_fin", "MIX_q4_14_derive", "MIX_q4_15_toxique", "MIX_q4_16_synth", "MIX_scene1min_v10", "MIX_scene1min_v9", "MIX_jet_feu_v9b_clair", "MIX_incandescente_lave_v9", "MIX_scene1min_v8", "MIX_coul_scene1min_v8_derive", "MIX_coul_scene1min_v8_toxique", "MIX_coul_scene1min_v8_synthwave", "MIX_scene1min_v7", "MIX_encre_de_lave_v4", "MIX_fin_lave_v1", "MIX_scene1min_v6", "MIX_couleurs_demo", "V14M_aura_rouges_v36", "MIX_v6_yan", "MIX_v6_lave", "MIX_v6_cj",
       "MIX_coul_yan_toxique", "MIX_coul_yan_magenta", "MIX_coul_aura_cyan_elec", "MIX_coul_aura_vert_acide",
       "MIX_coul_lave_vert_acide", "MIX_coul_lave_synthwave", "MIX_encre_de_lave_v3", "MIX_feu_derriere_encre_v7",
       "MIX_incandescente_mangee_encre_v7", "MIX_yan_de_feu_v1", "MIX_contrejour_yan_feu_v2", "V14M_jet_sansbord_a6", "MIX_scene1min_v5"]
SELF = [os.path.join(T, 'gpu', 'rendus', *([] if n.startswith('V14M_') else ['mix']), n + '_effets_seuls.mp4') for n in SEL]
DESC_NON = set(json.load(open(os.path.join(S, 'v15_non.json'), encoding='utf-8'))) if os.path.exists(os.path.join(S, 'v15_non.json')) else set()
# Vague V15 (29/11) : seuls les clips listés dans tests_code/v15/*/LIVRE.json (validés par les agents, vus par le chef) sont publiés
LIVF = []; THEME = {}  # fichier → onglet
NOMS_TH = {'entier18': 'Vidéo 18 en entier', 'test18': 'Particules vidéo 18', 'encre': 'Encre', 'detourage': 'Détourage', 'fenetre': 'Yan fenêtre', 'fumees': 'Fumées', 'ombre': 'Ombre',
           'particules': 'Particules orbitales', 'croise': 'Croisements', 'main': 'Particules main'}
FINIS = json.load(open(os.path.join(S, 'v15_finis.json'), encoding='utf-8')) if os.path.exists(os.path.join(S, 'v15_finis.json')) else []  # thèmes vus par le chef
for th in FINIS:
    lv = os.path.join(T, 'v15', th, 'LIVRE.json')
    for e in json.load(open(lv, encoding='utf-8')):
        f = os.path.join(T, 'gpu', 'rendus', e['fichier'] + '.mp4')
        if os.path.exists(f) and e['fichier'] not in DESC_NON:
            LIVF.append(f); THEME[f] = NOMS_TH.get(th, th); DESC.setdefault(e['fichier'], {'titre': e['titre'], 'texte': e.get('texte', '')})
# Artifices seuls (05/12) : 50 formes, une seule couleur, dans l'ordre des numéros, tout en haut
ART_D = r'Z:/claude projects/video-oncle/4_final_couleurs/seuls'
ARTF = []
for lv in sorted(glob.glob(os.path.join(ART_D, 'LIVRE_*.json'))):
    for e in json.load(open(lv, encoding='utf-8')):
        f = os.path.join(ART_D, 'rendus', e['fichier'] + '.mp4')
        if os.path.exists(f): ARTF.append(f); DESC.setdefault(e['fichier'], {'titre': e['titre'], 'texte': e.get('texte', '')})
ARTF.sort(key=os.path.basename)
# Round 2 (05/12 midi) : les 9 gardés par Noé, chacun suivi de ses dérivés (plages de N° de fichier)
GARDES_ART = {2: (51, 55), 9: (56, 59), 10: (60, 63), 11: (64, 68), 14: (69, 73), 17: (74, 77), 20: (78, 82), 31: (83, 87), 37: (88, 91)}
def _num(f): return int(os.path.basename(f)[:2])
def _rang(f):
    n = _num(f)
    for g, (a, b) in GARDES_ART.items():
        if n == g: return (g, 0)
        if a <= n <= b: return (g, n)
    return None
ART2 = sorted([f for f in ARTF if _rang(f)], key=_rang)
ARTF = [f for f in ARTF if f not in ART2] + ART2   # ART2 reste dans ARTF pour l'exemption du filtre
ART1 = [f for f in ARTF if f not in ART2]
# Round 3 (05/12 après-midi) : les formes en « fumée 2D » (style de la vidéo envoyée à Yan), fichiers F01-F50, livraisons FUMEE_*.json
FUMF = []
for lv in sorted(glob.glob(os.path.join(ART_D, 'FUMEE_*.json'))):
    for e in json.load(open(lv, encoding='utf-8')):
        f = os.path.join(ART_D, 'rendus', e['fichier'] + '.mp4')
        if os.path.exists(f): FUMF.append(f); DESC.setdefault(e['fichier'], {'titre': e['titre'], 'texte': e.get('texte', '')})
FUMF.sort(key=os.path.basename)
SECTIONS = [
    ("Artifices en fumée 2D : 50 formes (05/12)", FUMF),
    ("Artifices round 2 : tes 9 + leurs dérivés (05/12)", ART2),
    ("Feu d'artifice : UN seul artifice, les autres formes (05/12)", ART1),
    ('Ombre → fumée : la scène enchaînée (03/12)', [os.path.join(T, '..', 'a_voir', 'SCENE1_sequence.mp4')]),
    ('Particules : où on en est (03/12)', [os.path.join(T, '..', 'a_voir', 'V17_video18_complete.mp4')]),
    ('Vague V15 (29/11)', LIVF),
    ('Feu + encre (27/11)', SELF),
    ('À voir en premier', [os.path.join(T, 'gpu', 'rendus', n) for n in ('best_of_pour_Yan.mp4', 'mini_scene_enchainee.mp4')]),
    ('Version qualité (nouveaux essais)', sorted(glob.glob(os.path.join(T, 'gpu', 'rendus', '[HV]*.mp4')))),
    ('Version 2 : carte graphique', sorted(glob.glob(os.path.join(T, 'gpu', 'rendus', 'G*.mp4')), key=lambda p: os.path.basename(p))),
    ('Version 1 : premiers essais', sorted(glob.glob(os.path.join(T, 'rendus', '[A-E]*.mp4')))),
]
EXCLURE = ('GPU_', 'tests_', 'best_of_tg', 'V14M_', 'MIX_')
MASQUES = set(json.load(open(os.path.join(S, 'masques.json'), encoding='utf-8'))) if os.path.exists(os.path.join(S, 'masques.json')) else set()


def web(src):
    nom = os.path.splitext(os.path.basename(src))[0]
    dst, pos = os.path.join(V, nom + '.mp4'), os.path.join(V, nom + '.jpg')
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', 'scale=960:-2', '-c:v', 'libx264', '-crf', '27', '-preset', 'slow',
                        '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an', dst], check=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '1.5', '-i', dst, '-frames:v', '1', '-vf', 'scale=480:-2', pos], check=True)
    return nom


AVIS_LE = datetime.datetime(2026, 11, 29, 13, 0).timestamp()  # date des avis de priorites.json : tout rendu plus récent passe en tête
PRIO = {k: v for k, v in json.load(open(os.path.join(S, 'priorites.json'), encoding='utf-8')).items() if not k.startswith('_')}


def duree(nom):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', os.path.join(V, nom + '.mp4')], capture_output=True, text=True)
    try: return float(r.stdout)
    except ValueError: return 0


FUMN = {os.path.splitext(os.path.basename(f))[0]: k for k, f in enumerate(FUMF)}
ARTN = {os.path.splitext(os.path.basename(f))[0]: k for k, f in enumerate(ART2 + ART1)}


def cle(nom, mt, date):
    """Ordre : nouveaux rendus (après AVIS_LE) tout en haut, puis essais avec avis de Noé (meilleur score en haut), puis courts sans avis (récent en haut), puis compils >= 14 s (non pour l'instant, 29/11)."""
    if nom in FUMN: return (-3, FUMN[nom], 0)   # fumée 2D : tout en haut
    if nom in ARTN: return (-2, ARTN[nom], 0)   # artifices seuls : en tête, ordre des numéros
    if nom in PRIO: return (0, -PRIO[nom], -date)
    if mt > AVIS_LE: return (-1, 0, -date)  # nouvel essai (après les avis) : tout en haut
    return (2 if duree(nom) >= 14 else 1, 0, -date)


def page():
    cartes, titres = [], {}
    for titre, fichiers in SECTIONS:
        for f in fichiers:
            if not os.path.exists(f) or (f not in SELF and f not in LIVF and f not in ARTF and f not in FUMF and (os.path.basename(f).startswith(EXCLURE) or not os.path.exists(os.path.join(V, os.path.basename(f))))) or os.path.splitext(os.path.basename(f))[0] in MASQUES: continue
            nom = web(f)
            d = DESC.get(nom, {})
            t, txt = d.get('titre', nom.replace('_', ' ')), d.get('texte', '')
            if nom not in NUM: NUM[nom] = max(NUM.values(), default=0) + 1
            t = f'N° {NUM[nom]} · {t}'
            titres[nom] = t
            cartes.append((cle(nom, os.path.getmtime(f), 1e12 - SELF.index(f) if f in SELF else os.path.getmtime(f)), f'''<figure data-id="{nom}" data-n="{NUM[nom]}"><div class="poignee" aria-label="Déplacer">⠿</div>
<video src="v/{nom}.mp4" poster="v/{nom}.jpg" controls loop muted playsinline preload="none"></video>
<textarea class="avis" rows="2" placeholder="Ce qui me va ou pas…"></textarea>
<figcaption><b>{html.escape(t)}</b>{('<br>' + html.escape(txt)) if txt else ''}<span class="sec">{html.escape(THEME.get(f, titre))}</span></figcaption></figure>'''))
    vus = set(); vus_id = set(); commentes, a_repondre = [], []
    for k, c in sorted(cartes, key=lambda x: x[0]):
        i = c.split('"')[1]
        if i in vus_id: continue
        vus_id.add(i); (a_repondre if k[0] in (-1, 1) else commentes).append(c)
    json.dump(NUM, open(NUM_F, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    maj = datetime.datetime.now().strftime('%d/%m/%Y %H:%M')
    tpl = open(os.path.join(S, 'gabarit.html'), encoding='utf-8').read()
    def ecrire(fich, titre, entete, liste, lien, cle_ordre, mode):
        doc = tpl
        for a, b in (('__TITRE__', titre), ('__ENTETE__', entete), ('__CARTES__', '\n'.join(liste)), ('__LIEN__', lien), ('__CLE__', cle_ordre),
                     ('__MODE__', mode), ('__TITRES__', json.dumps(titres, ensure_ascii=False)), ('__SUJET__', open(os.path.join(S, 'sujet.json'), encoding='utf-8').read().strip()), ('__GARDES__', json.dumps(GM, ensure_ascii=False))):
            doc = doc.replace(a, b)
        open(os.path.join(S, fich), 'w', encoding='utf-8').write(doc)
    # page des essais gardés par Noé (gardes.json : id + à quoi il sert), dans l'ordre du fichier
    # + en direct : tout essai coché dans le téléphone (localStorage coches-*) apparaît aussi, sans republier (JS du gabarit, MODE 'gardes')
    G = json.load(open(os.path.join(S, 'gardes.json'), encoding='utf-8'))
    GM = {g['id']: g['pour'] for g in G}
    par_id = {c.split('"')[1]: c for c in commentes + a_repondre}
    gardes = [par_id[g['id']] for g in G if g['id'] in par_id] + [c for i, c in par_id.items() if i not in GM]
    LG = ' <a class="lien" id="lg" href="gardes.html">Gardés</a>'
    ecrire('index.html', 'Essais vidéo du spectacle', f"""<h1>Essais vidéo du spectacle</h1>
<p>Les essais déjà commentés, du mieux au moins bien. Les compilations longues sont tout en bas (pas de compils pour l'instant). Mis à jour le {maj}.</p>
<p>Pour changer l'ordre : appuyer sur ⠿ et glisser. Les avis s'enregistrent tout seuls et sont partagés avec la page « À répondre ».</p>""",
           commentes, f'<a class="lien" href="a-repondre.html" data-ids="{",".join(c.split(chr(34))[1] for c in a_repondre)}">À répondre</a>' + LG, 'ordre-essais', 'tri')
    ecrire('gardes.html', 'Essais gardés', f"""<h1>Gardés</h1>
<p>Les essais gardés, avec à quoi ils servent. Ce que tu coches sur les autres pages arrive ici tout de suite (sur ce téléphone). Décocher ici = l'enlever. Mis à jour le {maj}.</p>""",
           gardes, '<a class="lien" href="./">← Essais commentés</a> <a class="lien" href="a-repondre.html">À répondre</a>', 'ordre-gardes', 'gardes')
    ecrire('a-repondre.html', 'Essais à commenter', f"""<h1>À répondre</h1>
<p>Les essais pas encore commentés : les quiz et les nouveaux en premier. Écrire ce qui va ou pas, ou « Pas besoin » si ça ne vaut pas le coup. Ce qui est fait passe en bas, grisé. Mis à jour le {maj}.</p>
<p>À la fin : « Envoyer mes avis » (envoie aussi les avis de l'autre page).</p>""",
           a_repondre, '<a class="lien" href="./">← Essais commentés</a>' + LG, 'ordre-repondre', 'repondre')


def push():
    g = ['git', '-C', S]
    subprocess.run(g + ['add', '-A'], check=True)
    if subprocess.run(g + ['diff', '--cached', '--quiet']).returncode:
        subprocess.run(g + ['commit', '-q', '-m', 'Mise à jour des essais\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>'], check=True)
        subprocess.run(g + ['push', '-q', 'origin', 'main'], check=True)
        print('poussé')
    else:
        print('rien de neuf')


if __name__ == '__main__':
    page()
    if '--sans-push' not in sys.argv: push()
