"""Page « sélection » à transmettre (05/12 : feu d'artifice pour Yan) : prend les essais cochés par Noé, génère selection-artifices.html.
python selection.py   (puis commit + push à la main ou via publier.py)
Les numéros sont ceux du site (numeros.json) pour que Yan et Noé parlent des mêmes. Yan peut cocher et copier sa sélection."""
import os, json, glob, html
S = os.path.dirname(os.path.abspath(__file__))
ART = r'Z:/claude projects/video-oncle/4_final_couleurs/seuls'
NUM = json.load(open(os.path.join(S, 'numeros.json'), encoding='utf-8'))
DESC = {}
for f in glob.glob(os.path.join(ART, 'LIVRE_*.json')) + glob.glob(os.path.join(ART, 'FUMEE_*.json')):
    for e in json.load(open(f, encoding='utf-8')): DESC[e['fichier']] = e

# sélection de Noé (localStorage du site, lue le 05/12) : sujets artifice-fumee + artifice-seul
FUMEE = ["F02_chrysantheme", "F03_chrysantheme_geant", "F05_dahlia", "F06_pistil", "F07_crossette", "F08_double_eclatement",
         "F09_pluie_scintillante", "F10_essaim", "F12_saule_geant", "F13_saule_deux_temps", "F14_kamuro", "F16_meduse", "F19_cascade",
         "F22_anneau", "F31_geyser", "F32_geyser_double", "F34_bombe_fumee", "F38_onde_choc", "F40_encre", "F44_grappe"]
BRAISES = ["02_chrysantheme", "09_pluie_scintillante", "10_essaim", "11_saule", "14_meduse", "17_fontaine", "20_geyser",
           "31_bombe_fumee", "84_bombe_fumee_sol", "86_bombe_fumee_anneau", "37_nuage_envahit"]
SECTIONS = [("Fumée", "La forme est dessinée par une fumée épaisse qui tourbillonne.", FUMEE),
            ("Étincelles et fumée", "Plus proche d'un vrai feu d'artifice : étincelles, traînées, nuages.", BRAISES)]


def carte(nom):
    d = DESC.get(nom, {}); n = NUM[nom]
    t = d.get('titre', nom).replace('Fumée : ', ''); t = t[0].upper() + t[1:]
    return f'''<figure data-n="{n}" data-t="{html.escape(t)}">
<video src="v/{nom}.mp4" poster="v/{nom}.jpg" preload="none" playsinline muted loop controls></video>
<figcaption><span class="n">N° {n}</span><b>{html.escape(t)}</b><small>{html.escape(d.get('texte', ''))}</small>
<label><input type="checkbox"> je garde</label></figcaption></figure>'''


corps = ''.join(f'<h2>{html.escape(a)} <span>{len(l)}</span></h2><p class="sous">{html.escape(b)}</p><div class="grille">{"".join(carte(x) for x in l)}</div>'
                for a, b, l in SECTIONS)
total = sum(len(l) for *_, l in SECTIONS)
page = f'''<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>Feu d'artifice : la sélection</title><style>
:root{{color-scheme:dark}}*{{box-sizing:border-box}}
body{{margin:0;background:radial-gradient(1200px 600px at 20% -10%,#123a1c 0,#050807 55%) fixed,#050807;color:rgba(255,255,255,.94);
font:15px/1.45 -apple-system,"SF Pro Text","Segoe UI Variable","Segoe UI",sans-serif}}
header{{padding:28px 18px 8px;max-width:1300px;margin:auto}}h1{{font-size:26px;margin:0 0 6px}}
header p{{margin:4px 0;color:rgba(255,255,255,.8);max-width:720px}}
main{{max-width:1300px;margin:auto;padding:0 18px 110px}}
h2{{font-size:20px;margin:30px 0 2px}}h2 span{{font-size:13px;color:#7dff9a;font-weight:600;margin-left:6px}}.sous{{margin:0 0 14px;color:rgba(255,255,255,.75)}}
.grille{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px}}
figure{{margin:0;border-radius:16px;overflow:hidden;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.1);
backdrop-filter:blur(6px);transition:border-color .2s,box-shadow .2s}}
figure.ok{{border-color:#4cff7a;box-shadow:0 0 0 1px #4cff7a,0 0 24px rgba(76,255,122,.25)}}
video{{display:block;width:100%;aspect-ratio:16/9;background:#000}}
figcaption{{padding:10px 12px 12px;display:grid;gap:2px}}.n{{font-size:12px;font-weight:700;color:#7dff9a;letter-spacing:.04em}}
small{{color:rgba(255,255,255,.75);font-size:13px}}
label{{margin-top:8px;display:flex;gap:8px;align-items:center;font-weight:600;cursor:pointer;padding:8px 10px;border-radius:10px;background:rgba(255,255,255,.06)}}
input{{width:20px;height:20px;accent-color:#2fd35a}}
.barre{{position:fixed;left:50%;bottom:16px;transform:translateX(-50%);display:flex;gap:10px;align-items:center;padding:10px 12px 10px 18px;
border-radius:999px;white-space:nowrap;background:rgba(20,30,24,.72);backdrop-filter:blur(14px) saturate(160%);border:1px solid rgba(255,255,255,.14);box-shadow:0 8px 30px rgba(0,0,0,.5)}}
.barre button{{font:inherit;font-weight:700;border:0;border-radius:999px;padding:9px 16px;background:#2fd35a;color:#04170a;cursor:pointer}}
.barre button:disabled{{opacity:.4}}
</style></head><body>
<header><h1>Feu d'artifice : la sélection</h1>
<p>{total} essais d'un seul artifice, en vert pour l'instant (la couleur se change facilement). Chacun éclate puis s'éteint, sur fond noir.</p>
<p>Coche ceux que tu gardes, puis « Copier ma sélection » et colle-la dans WhatsApp.</p></header>
<main>{corps}</main>
<div class="barre"><span id="compte">0 gardé</span><button id="copier" disabled>Copier ma sélection</button></div>
<script>
const K='selection-artifices';let g=JSON.parse(localStorage.getItem(K)||'{{}}');
const maj=()=>{{const n=Object.keys(g).length;document.getElementById('compte').textContent=n+(n>1?' gardés':' gardé');document.getElementById('copier').disabled=!n;}};
document.querySelectorAll('figure').forEach(f=>{{const c=f.querySelector('input'),n=f.dataset.n;
 c.checked=!!g[n];f.classList.toggle('ok',c.checked);
 c.onchange=()=>{{if(c.checked)g[n]=f.dataset.t;else delete g[n];localStorage.setItem(K,JSON.stringify(g));f.classList.toggle('ok',c.checked);maj();}};
 const v=f.querySelector('video');v.addEventListener('play',()=>document.querySelectorAll('video').forEach(o=>{{if(o!==v)o.pause()}}));}});
document.getElementById('copier').onclick=async()=>{{const t='Feu d\\'artifice, je garde :\\n'+Object.entries(g).sort((a,b)=>a[0]-b[0]).map(([n,t])=>'N° '+n+' '+t).join('\\n');
 try{{await navigator.clipboard.writeText(t);}}catch(e){{prompt('Copie ce texte :',t);return;}}
 const b=document.getElementById('copier');b.textContent='Copié ✓';setTimeout(()=>b.textContent='Copier ma sélection',1500);}};
maj();
</script></body></html>'''
open(os.path.join(S, 'selection-artifices.html'), 'w', encoding='utf-8').write(page)
print('selection-artifices.html', total, 'essais')
