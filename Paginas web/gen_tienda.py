import json
from collections import defaultdict

prods = json.load(open('C:/Paginas web/productos.json', encoding='utf-8'))

# Agrupar productos unicos (distintas presentaciones del mismo producto)
seen = {}
unique = []
for p in prods:
    key = p['base'].upper().strip() + '|' + p['grupo']
    if key not in seen:
        seen[key] = len(unique)
        unique.append({**p, 'presentaciones': [p['nombre']]})
    else:
        unique[seen[key]]['presentaciones'].append(p['nombre'])
        for c in p['cultivos']:
            if c not in unique[seen[key]]['cultivos']:
                unique[seen[key]]['cultivos'].append(c)
        if p['ia'] and not unique[seen[key]]['ia']:
            unique[seen[key]]['ia'] = p['ia']
        if p['subgrupo'] and not unique[seen[key]]['subgrupo']:
            unique[seen[key]]['subgrupo'] = p['subgrupo']

CATS = {
    'NUTRICION':   {'label':'Nutricion',    'color':'#2d6e1e','bg':'#d8f0c8','icon':'N'},
    'FUNGICIDA':   {'label':'Fungicidas',   'color':'#7c3d0a','bg':'#fde8cc','icon':'F'},
    'HERBICIDA':   {'label':'Herbicidas',   'color':'#4d7a0a','bg':'#e8f5c0','icon':'H'},
    'INSECTICIDA': {'label':'Insecticidas', 'color':'#c2410c','bg':'#fdddd5','icon':'I'},
    'BACTERICIDA': {'label':'Bactericidas', 'color':'#5b21b6','bg':'#ede9fe','icon':'B'},
    'COADYUVANTE': {'label':'Coadyuvantes', 'color':'#0369a1','bg':'#d0ecfc','icon':'C'},
    'GAS ETILENO': {'label':'Gas Etileno',  'color':'#0f766e','bg':'#c4f7f0','icon':'G'},
    'EQUIPO':      {'label':'Equipo',       'color':'#374151','bg':'#e5e7eb','icon':'E'},
}

CULTIVOS_LABEL = {
    'PINA':'Pina','MAIZ':'Maiz','CITRICOS':'Citricos',
    'CANA':'Cana','SANDIA':'Sandia','PICANTE':'Picante',
    'FRIJOL':'Frijol','SORGO':'Sorgo'
}

subgrupos = defaultdict(set)
for p in unique:
    if p['subgrupo']:
        subgrupos[p['grupo']].add(p['subgrupo'])

def clean(s):
    if not s: return ''
    return s.replace('"', '&quot;').replace("'", "&#39;")

# Generar JS array de productos
js_prods = []
for i, p in enumerate(unique):
    cultivos_str = ','.join(p['cultivos'])
    nombre_limpio = p['base'].title()
    pres_json = json.dumps(p['presentaciones'], ensure_ascii=False).replace('</', '<\\/')
    entry = (
        '{"id":' + str(i) +
        ',"nombre":"' + clean(nombre_limpio) + '"' +
        ',"nombreFull":"' + clean(p['base']) + '"' +
        ',"grupo":"' + clean(p['grupo']) + '"' +
        ',"sub":"' + clean(p['subgrupo']) + '"' +
        ',"ia":"' + clean(p['ia']) + '"' +
        ',"cultivos":"' + cultivos_str + '"' +
        ',"pres":' + pres_json + '}'
    )
    js_prods.append(entry)

js_data = '[\n' + ',\n'.join(js_prods) + '\n]'

# Sidebar HTML
sidebar_items = ''
for g, cat in CATS.items():
    count = sum(1 for p in unique if p['grupo'] == g)
    sidebar_items += (
        '\n<button class="cat-btn" data-grupo="' + g + '" onclick="setGrupo(\'' + g + '\')">'
        '<span class="cat-badge" style="background:' + cat['color'] + '">' + cat['icon'] + '</span>'
        '<span class="cat-label">' + cat['label'] + '</span>'
        '<span class="cat-count">' + str(count) + '</span>'
        '</button>'
    )

# Subgrupo chips
sub_chips_html = ''
for g, subs in subgrupos.items():
    chips = ''.join(
        '<button class="sub-chip" data-sub="' + s + '" onclick="setSub(\'' + s + '\')">' + s.title() + '</button>'
        for s in sorted(subs)
    )
    sub_chips_html += '<div class="sub-chips-group" data-grupo="' + g + '" style="display:none">' + chips + '</div>'

# Cultivo buttons
cultivo_btns = ''.join(
    '<button class="cult-btn" data-cult="' + k + '" onclick="toggleCult(\'' + k + '\')">' + v + '</button>'
    for k, v in CULTIVOS_LABEL.items()
)

SVG_ICONS = {
    'NUTRICION':   '<svg width="52" height="52" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3"><path d="M12 22V12"/><path d="M12 12C12 7 8 4 4 4s4 4 8 8"/><path d="M12 12c0-5 4-8 8-8s-4 4-8 8"/></svg>',
    'FUNGICIDA':   '<svg width="52" height="52" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3"><path d="M12 2C8 2 4 5.5 4 9.5c0 2.5 1.5 4.5 3 6h10c1.5-1.5 3-3.5 3-6C20 5.5 16 2 12 2z"/><path d="M9 21h6M10.5 15v6M13.5 15v6"/></svg>',
    'HERBICIDA':   '<svg width="52" height="52" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3"><path d="M6 3v18"/><path d="M6 7c3-2 8-2 10 2s-3 5-6 4-6-1-4 4"/></svg>',
    'INSECTICIDA': '<svg width="52" height="52" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3"><ellipse cx="12" cy="13" rx="4" ry="5"/><circle cx="12" cy="6" r="2"/><path d="M8 9L4 6M16 9l4-6M8 13H3M21 13h-5M8 17l-4 3M16 17l4 3"/></svg>',
    'BACTERICIDA': '<svg width="52" height="52" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3"><circle cx="12" cy="12" r="5"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M5.6 18.4l2.1-2.1M16.3 7.7l2.1-2.1"/></svg>',
    'COADYUVANTE': '<svg width="52" height="52" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3"><path d="M12 2l2.5 7.5H20l-5 3.5 2 7L12 16l-5 4 2-7-5-3.5h5.5L12 2z"/></svg>',
    'GAS ETILENO': '<svg width="52" height="52" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3"><rect x="7" y="4" width="10" height="16" rx="3"/><path d="M10 4V2h4v2M10 20v2h4v-2"/><circle cx="12" cy="12" r="2"/></svg>',
    'EQUIPO':      '<svg width="52" height="52" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3"><path d="M14.7 6.3a1 1 0 000 1.4l1.6 1.6a1 1 0 001.4 0l3-3a8 8 0 01-10 10l-6.2 6.2a2.83 2.83 0 01-4-4L8 13.7A8 8 0 0114.7 6.3z"/></svg>',
}

total = len(unique)
cats_json = json.dumps(CATS, ensure_ascii=False)
svg_json = json.dumps(SVG_ICONS, ensure_ascii=False)
cult_json = json.dumps(CULTIVOS_LABEL, ensure_ascii=False)

parts = []
parts.append("""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Catalogo — AgroDemeneghi · Isla, Veracruz</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Fraunces:ital,opsz,wght@0,9..144,300;0,9..144,700;1,9..144,300&display=swap" rel="stylesheet">
<style>
:root{--verde:#2d6e1e;--verde-vivo:#3d8a26;--lima:#7fc01e;--bg:#f5f7f3;--borde:rgba(0,0,0,0.09);--texto:#192218;--gris-texto:#5c6b54;}
*{margin:0;padding:0;box-sizing:border-box;}html{scroll-behavior:smooth;}
body{font-family:'Inter',sans-serif;background:var(--bg);color:var(--texto);overflow-x:hidden;}
nav{position:fixed;top:0;width:100%;z-index:500;height:70px;padding:0 3.5rem;background:rgba(255,255,255,0.97);backdrop-filter:blur(20px);border-bottom:1px solid var(--borde);}
.nav-inner{max-width:1400px;margin:0 auto;display:flex;align-items:center;justify-content:space-between;height:100%;}
.nav-logo{display:flex;align-items:center;text-decoration:none;}
.nav-logo img{height:44px;max-width:200px;object-fit:contain;}
nav ul{list-style:none;display:flex;align-items:center;gap:0.25rem;}
nav ul li a{font-size:0.8rem;font-weight:500;color:rgba(25,34,24,0.65);text-decoration:none;padding:0.5rem 0.9rem;border-radius:6px;transition:all .2s;}
nav ul li a:hover,nav ul li a.active{color:var(--texto);background:rgba(0,0,0,0.05);}
.nav-btn{background:var(--verde)!important;color:white!important;font-weight:600!important;padding:0.5rem 1.2rem!important;border-radius:6px!important;}
.nav-btn:hover{background:var(--verde-vivo)!important;}
.hero{padding-top:70px;background:linear-gradient(135deg,#1a3d10 0%,#2d6e1e 50%,#4a9e2e 100%);color:white;padding-bottom:3rem;}
.hero-inner{max-width:1400px;margin:0 auto;padding:4rem 3.5rem 2rem;}
.hero-eyebrow{font-size:0.68rem;font-weight:600;letter-spacing:0.22em;text-transform:uppercase;color:var(--lima);display:flex;align-items:center;gap:0.6rem;margin-bottom:1rem;}
.hero-eyebrow::before{content:'';width:24px;height:1.5px;background:var(--lima);}
.hero-title{font-family:'Fraunces',serif;font-size:clamp(2rem,4vw,3.5rem);font-weight:700;line-height:1.1;margin-bottom:0.75rem;}
.hero-title em{font-style:italic;font-weight:300;color:var(--lima);}
.hero-sub{font-size:0.95rem;opacity:0.8;line-height:1.7;max-width:520px;margin-bottom:2rem;}
.hero-search{position:relative;max-width:560px;}
.hero-search input{width:100%;padding:1rem 1rem 1rem 3rem;border-radius:12px;font-size:0.95rem;background:rgba(255,255,255,0.15);backdrop-filter:blur(10px);color:white;outline:none;border:1px solid rgba(255,255,255,0.25);transition:all .2s;}
.hero-search input::placeholder{color:rgba(255,255,255,0.6);}
.hero-search input:focus{background:rgba(255,255,255,0.25);border-color:var(--lima);}
.search-ico{position:absolute;left:1rem;top:50%;transform:translateY(-50%);opacity:0.7;pointer-events:none;}
.hero-stats{display:flex;gap:2.5rem;margin-top:2rem;flex-wrap:wrap;}
.hero-stat span{font-size:1.6rem;font-weight:700;display:block;color:var(--lima);}
.hero-stat small{font-size:0.75rem;opacity:0.7;text-transform:uppercase;letter-spacing:0.1em;}
.main-wrap{max-width:1400px;margin:0 auto;padding:2rem 3.5rem;display:grid;grid-template-columns:240px 1fr;gap:2rem;align-items:start;}
.sidebar{position:sticky;top:90px;}
.sidebar-title{font-size:0.65rem;font-weight:700;letter-spacing:0.18em;text-transform:uppercase;color:var(--gris-texto);margin-bottom:0.75rem;padding:0 0.5rem;}
.cat-btn{width:100%;display:flex;align-items:center;gap:0.75rem;padding:0.6rem 0.75rem;border:none;background:transparent;border-radius:8px;cursor:pointer;transition:all .2s;text-align:left;margin-bottom:2px;}
.cat-btn:hover{background:rgba(0,0,0,0.05);}
.cat-btn.active{background:white;box-shadow:0 1px 4px rgba(0,0,0,0.1);}
.cat-badge{width:26px;height:26px;border-radius:6px;display:flex;align-items:center;justify-content:center;font-size:0.65rem;font-weight:800;color:white;flex-shrink:0;}
.cat-label{font-size:0.82rem;font-weight:500;color:var(--texto);flex:1;}
.cat-count{font-size:0.7rem;font-weight:600;color:var(--gris-texto);background:rgba(0,0,0,0.06);padding:2px 6px;border-radius:10px;}
.cat-btn.active .cat-count{background:var(--lima);color:white;}
.sidebar-divider{height:1px;background:var(--borde);margin:1rem 0;}
.cult-title{font-size:0.65rem;font-weight:700;letter-spacing:0.18em;text-transform:uppercase;color:var(--gris-texto);margin-bottom:0.75rem;padding:0 0.5rem;}
.cult-btns{display:flex;flex-wrap:wrap;gap:0.4rem;padding:0 0.25rem;}
.cult-btn{font-size:0.72rem;font-weight:500;padding:4px 10px;border-radius:20px;border:1px solid var(--borde);background:white;cursor:pointer;transition:all .2s;color:var(--gris-texto);}
.cult-btn.active{background:var(--verde);color:white;border-color:var(--verde);}
.cult-btn:hover:not(.active){border-color:var(--verde);color:var(--verde);}
.products-area{min-width:0;}
.area-header{display:flex;align-items:center;justify-content:space-between;margin-bottom:1rem;flex-wrap:wrap;gap:0.5rem;}
.area-title{font-family:'Fraunces',serif;font-size:1.4rem;font-weight:700;}
.results-count{font-size:0.8rem;color:var(--gris-texto);}
.sub-chips{display:flex;flex-wrap:wrap;gap:0.4rem;margin-bottom:1.25rem;}
.sub-chip{font-size:0.72rem;font-weight:500;padding:5px 12px;border-radius:20px;border:1px solid var(--borde);background:white;cursor:pointer;transition:all .2s;color:var(--gris-texto);}
.sub-chip.active{background:var(--verde);color:white;border-color:var(--verde);}
.sub-chip:hover:not(.active){border-color:var(--verde);color:var(--verde);}
.chip-todos{font-weight:600;}
.prod-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:1.25rem;}
.prod-card{background:white;border-radius:14px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,0.08);transition:all .25s;border:1px solid var(--borde);}
.prod-card:hover{transform:translateY(-3px);box-shadow:0 8px 24px rgba(0,0,0,0.13);}
.prod-img{height:130px;display:flex;align-items:center;justify-content:center;position:relative;overflow:hidden;}
.prod-img-icon{display:flex;align-items:center;justify-content:center;width:100%;height:100%;}
.prod-img-letter{font-size:3rem;font-weight:900;opacity:0.1;position:absolute;right:10px;bottom:2px;line-height:1;}
.prod-body{padding:0.9rem;}
.prod-grupo-tag{font-size:0.62rem;font-weight:700;letter-spacing:0.12em;text-transform:uppercase;margin-bottom:0.35rem;display:block;}
.prod-nombre{font-size:0.875rem;font-weight:600;line-height:1.35;color:var(--texto);margin-bottom:0.3rem;}
.prod-ia{font-size:0.71rem;color:var(--gris-texto);margin-bottom:0.55rem;font-style:italic;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-height:1em;}
.prod-pres{font-size:0.62rem;color:#aaa;margin-bottom:0.45rem;}
.prod-cultivos{display:flex;flex-wrap:wrap;gap:3px;margin-bottom:0.75rem;min-height:18px;}
.cult-tag{font-size:0.6rem;font-weight:600;padding:2px 7px;border-radius:10px;background:rgba(0,0,0,0.06);color:var(--gris-texto);}
.prod-btn{display:block;text-align:center;background:var(--verde);color:white;font-size:0.75rem;font-weight:600;padding:0.5rem;border-radius:8px;text-decoration:none;transition:background .2s;}
.prod-btn:hover{background:var(--verde-vivo);}
.no-results{grid-column:1/-1;text-align:center;padding:4rem 2rem;color:var(--gris-texto);}
.no-results h3{font-family:'Fraunces',serif;font-size:1.5rem;margin-bottom:0.5rem;}
footer{background:#f0f2ed;border-top:1px solid var(--borde);padding:2rem 3.5rem;margin-top:4rem;}
.foot-inner{max-width:1400px;margin:0 auto;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:1rem;}
.foot-logo-img{height:40px;object-fit:contain;}
.foot-copy{font-size:0.78rem;color:var(--gris-texto);}
.foot-back{font-size:0.78rem;color:var(--verde);font-weight:600;text-decoration:none;}
@media(max-width:900px){
  .main-wrap{grid-template-columns:1fr;padding:1.5rem;}
  .sidebar{position:static;display:flex;flex-wrap:wrap;gap:0.4rem;}
  .sidebar-title,.sidebar-divider,.cult-title,.cult-btns{display:none;}
  .cat-btn{width:auto;padding:0.4rem 0.75rem;background:white;border:1px solid var(--borde);border-radius:20px;}
  .cat-btn.active{background:var(--verde);}
  .cat-btn.active .cat-label{color:white;}
  .cat-btn.active .cat-count{background:rgba(255,255,255,0.25);}
  .cat-badge{display:none;}
  .hero-inner{padding:3rem 1.5rem 1.5rem;}
  nav{padding:0 1.5rem;}
  footer{padding:1.5rem;}
}
@media(max-width:600px){.prod-grid{grid-template-columns:repeat(auto-fill,minmax(155px,1fr));}.hero-stats{gap:1.5rem;}}
</style>
</head>
<body>
<nav id="nav">
  <div class="nav-inner">
    <a href="index.html" class="nav-logo"><img src="logo_agro.png" alt="AgroDemeneghi"></a>
    <ul>
      <li><a href="index.html">Inicio</a></li>
      <li><a href="tienda.html" class="active">Catalogo</a></li>
      <li><a href="nosotros.html">Nosotros</a></li>
      <li><a href="index.html#contacto">Contacto</a></li>
      <li><a href="https://wa.me/522831055810" class="nav-btn">Cotizar</a></li>
    </ul>
  </div>
</nav>
<section class="hero">
  <div class="hero-inner">
    <div class="hero-eyebrow">Catalogo completo</div>
    <h1 class="hero-title">Todo lo que tu campo <em>necesita.</em></h1>
    <p class="hero-sub">Explora mas de """)

parts.append(str(total))
parts.append(""" productos. Filtra por categoria, cultivo o ingrediente activo y cotiza directo por WhatsApp.</p>
    <div class="hero-search">
      <svg class="search-ico" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/></svg>
      <input type="text" id="search-input" placeholder="Buscar producto o ingrediente activo..." oninput="filtrar()">
    </div>
    <div class="hero-stats">
      <div class="hero-stat"><span>""")
parts.append(str(total))
parts.append("""</span><small>Productos</small></div>
      <div class="hero-stat"><span>8</span><small>Categorias</small></div>
      <div class="hero-stat"><span>8</span><small>Cultivos</small></div>
    </div>
  </div>
</section>
<div class="main-wrap">
  <aside class="sidebar">
    <div class="sidebar-title">Categorias</div>
    <button class="cat-btn active" data-grupo="TODOS" onclick="setGrupo('TODOS')">
      <span class="cat-badge" style="background:#374151">T</span>
      <span class="cat-label">Todos</span>
      <span class="cat-count">""")
parts.append(str(total))
parts.append("""</span>
    </button>""")
parts.append(sidebar_items)
parts.append("""
    <div class="sidebar-divider"></div>
    <div class="cult-title">Filtrar por cultivo</div>
    <div class="cult-btns">""")
parts.append(cultivo_btns)
parts.append("""</div>
  </aside>
  <div class="products-area">
    <div class="area-header">
      <h2 class="area-title" id="area-title">Todos los productos</h2>
      <span class="results-count" id="results-count">""")
parts.append(str(total))
parts.append(""" productos</span>
    </div>
    <div class="sub-chips" id="sub-chips">
      <button class="sub-chip chip-todos active" onclick="setSub('TODOS')">Todos</button>""")
parts.append(sub_chips_html)
parts.append("""
    </div>
    <div class="prod-grid" id="prod-grid"></div>
  </div>
</div>
<footer>
  <div class="foot-inner">
    <img src="logo_agro.png" alt="AgroDemeneghi" class="foot-logo-img">
    <span class="foot-copy">&copy; 2025 AgroDemeneghi &mdash; Isla, Veracruz.</span>
    <a href="index.html" class="foot-back">Volver al inicio</a>
  </div>
</footer>
<script>
const PRODUCTOS = """)
parts.append(js_data)
parts.append(""";
const CATS = """)
parts.append(cats_json)
parts.append(""";
const SVG_ICONS = """)
parts.append(svg_json)
parts.append(""";
const CULT_LBL = """)
parts.append(cult_json)
parts.append(""";
let grupoActivo='TODOS', subActivo='TODOS', cultActivos=new Set();

function setGrupo(g){
  grupoActivo=g; subActivo='TODOS';
  document.querySelectorAll('.cat-btn').forEach(b=>b.classList.toggle('active',b.dataset.grupo===g));
  document.querySelectorAll('.sub-chips-group').forEach(el=>el.style.display=el.dataset.grupo===g?'contents':'none');
  document.querySelectorAll('.sub-chip').forEach(b=>b.classList.toggle('active',b.classList.contains('chip-todos')));
  const cat=CATS[g];
  document.getElementById('area-title').textContent=cat?cat.label:'Todos los productos';
  filtrar();
}

function setSub(s){
  subActivo=s;
  document.querySelectorAll('.sub-chip').forEach(b=>b.classList.toggle('active',s==='TODOS'?b.classList.contains('chip-todos'):b.dataset.sub===s));
  filtrar();
}

function toggleCult(c){
  cultActivos.has(c)?cultActivos.delete(c):cultActivos.add(c);
  document.querySelectorAll('.cult-btn').forEach(b=>b.classList.toggle('active',cultActivos.has(b.dataset.cult)));
  filtrar();
}

function filtrar(){
  const q=document.getElementById('search-input').value.toLowerCase().trim();
  const grid=document.getElementById('prod-grid');
  const f=PRODUCTOS.filter(p=>{
    if(grupoActivo!=='TODOS'&&p.grupo!==grupoActivo)return false;
    if(subActivo!=='TODOS'&&p.sub!==subActivo)return false;
    if(cultActivos.size>0){const cs=p.cultivos?p.cultivos.split(','):[];for(const c of cultActivos)if(!cs.includes(c))return false;}
    if(q){const h=(p.nombre+' '+p.ia+' '+p.sub).toLowerCase();if(!h.includes(q))return false;}
    return true;
  });
  document.getElementById('results-count').textContent=f.length+' productos';
  if(!f.length){
    grid.innerHTML='<div class="no-results"><h3>Sin resultados</h3><p>Intenta con otro termino o categoria.</p></div>';
    return;
  }
  grid.innerHTML=f.map(p=>renderCard(p)).join('');
}

function renderCard(p){
  const cat=CATS[p.grupo]||{color:'#374151',bg:'#f3f4f6',label:p.grupo,icon:'.'};
  const icon=SVG_ICONS[p.grupo]||'';
  const cultivos=p.cultivos?p.cultivos.split(',').filter(Boolean).map(c=>'<span class="cult-tag">'+(CULT_LBL[c]||c)+'</span>').join(''):'';
  const waMsg=encodeURIComponent('Hola AgroDemeneghi, me interesa cotizar: '+(p.nombreFull||p.nombre));
  const pres=p.pres&&p.pres.length>1?'<div class="prod-pres">'+p.pres.length+' presentaciones disponibles</div>':'';
  return '<div class="prod-card">'
    +'<div class="prod-img" style="background:linear-gradient(135deg,'+cat.bg+' 0%,'+cat.color+'33 100%)">'
    +'<div class="prod-img-icon" style="color:'+cat.color+'">'+icon+'</div>'
    +'<div class="prod-img-letter" style="color:'+cat.color+'">'+cat.icon+'</div>'
    +'</div>'
    +'<div class="prod-body">'
    +'<span class="prod-grupo-tag" style="color:'+cat.color+'">'+cat.label+'</span>'
    +'<div class="prod-nombre">'+p.nombre+'</div>'
    +(p.ia?'<div class="prod-ia">'+p.ia+'</div>':'<div class="prod-ia"></div>')
    +pres
    +'<div class="prod-cultivos">'+cultivos+'</div>'
    +'<a href="https://wa.me/522831055810?text='+waMsg+'" class="prod-btn" target="_blank">Cotizar por WhatsApp</a>'
    +'</div></div>';
}

filtrar();
</script>
</body>
</html>""")

html = ''.join(parts)

with open('C:/Paginas web/tienda.html', 'w', encoding='utf-8') as f:
    f.write(html)

print('OK: ' + str(total) + ' productos generados')
