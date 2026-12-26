#!/usr/bin/env python3
"""Builds campus.id from data.py. Run: python3 _build/build.py"""
import json, math, sys
from html import escape as e
from pathlib import Path
HERE=Path(__file__).parent; ROOT=HERE.parent; sys.path.insert(0,str(HERE))
from data import *
V="1"; SITE="https://campus.id/"
LV=dict(B="Bachelor's",M="Master's",D="Doctoral",X="Exchange or short course",L="Indonesian language")
MAP=json.loads((HERE/"map.json").read_text()); BY={x["slug"]:x for x in U}; N=len(U)
STAR='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3h12v18l-6-5-6 5z"/></svg>'
LOGO='<svg viewBox="0 0 32 32" aria-hidden="true"><path fill="#cf2038" d="M16 1C9.4 1 4.500 6 4.500 12.300 4.500 20.500 16 31 16 31s11.500-10.500 11.500-18.700C27.500 6 22.600 1 16 1z"/><path fill="#fff" d="M16 6.500 6.800 11 16 15.500 25.200 11z"/><path fill="#fff" d="M10.500 14.200v3.600c1.500 1.500 3.500 2.200 5.500 2.200s4-.7 5.500-2.200v-3.600L16 17z"/></svg>'

def page(path,title,desc,body,cur="",ld=None):
    up="../" if "/" in path else ""
    if path=="404.html": up="/"
    nav="".join(f'<a href="{up}{h}"{" aria-current=page" if h==cur else ""}>{t}</a>' for h,t in (("index.html#directory","Directory"),("scholarships.html","Scholarships"),("guide.html","How to apply"),("about.html","About")))
    url=SITE+("" if path=="index.html" else path)
    ldj=f'<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False).replace("</","<"+chr(92)+"/")}</script>' if ld else ""
    robots='<meta name="robots" content="noindex">' if path=="404.html" else f'<link rel="canonical" href="{url}">'
    (ROOT/path).write_text(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{e(title)}</title>
<meta name="claude:search" content="{e(desc)}">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{e(desc)}">{robots}
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website"><meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}assets/og.png"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{up}assets/icon.svg" type="image/svg+xml"><link rel="preload" href="{up}assets/fonts/archivo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{up}assets/style.css?v={V}">{ldj}</head>
<body><a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap"><a class="logo" href="{up}index.html">{LOGO}campus.id</a><nav aria-label="Main">{nav}</nav></div></header>
<main id="main">{body}</main>
<footer><div class="wrap"><div><a class="logo" href="{up}index.html">{LOGO}campus.id</a><p>An independent directory. It is not run by the Indonesian government or by any university. Rules, fees and dates change, so always confirm them with the campus before you apply or pay.</p></div>
<ul><li><a href="{up}index.html#directory">Directory</a></li><li><a href="{up}scholarships.html">Scholarships</a></li><li><a href="{up}guide.html">How to apply</a></li><li><a href="{up}about.html">About and sources</a></li></ul>
<p>Information last checked on {CHECKED}.</p></div></footer>
<script src="{up}assets/site.js?v={V}"></script></body></html>''')

def svg(key,cls,label):
    m=MAP[key]; b=m["b"]; k=m["k"]; o=[f'<svg class="map {cls}" viewBox="0 0 {m["W"]} {m["H"]}" role="group" aria-label="{label}">']
    if key=="id": o.append(f'<clipPath id="c"><rect width="{m["W"]}" height="{m["H"]}"/></clipPath><g clip-path="url(#c)">')
    o+= [f'<path class="{"land" if n=="Indonesia" else "far"}" d="{d}"/>' for n,d in m["paths"].items()]
    if key=="id":
        o.append('</g>'); x,y=(105-b[0])*k,(b[3]+5.7)*k; o.append(f'<rect class="box" x="{x:.0f}" y="{y:.0f}" width="{9.8*k:.0f}" height="{3.25*k:.0f}" rx="6"/>')
    for a,(lab,reg,lon,lat,anc,dx,dy) in AREAS.items():
        if (reg=="Java")!=(key=="java"): continue
        n=sum(x["area"]==a for x in U); x,y=(lon-b[0])*k,(b[3]-lat)*k; r=13+5.2*math.sqrt(n) if key=="java" else 15
        o.append(f'<a href="#directory" data-area="{a}" aria-label="{lab}: {n} campus{"es" if n>1 else ""}"><circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}"/><text class="n" x="{x:.0f}" y="{y+6.5:.0f}">{n}</text><text class="c" x="{x+dx:.0f}" y="{y+dy:.0f}" text-anchor="{anc}">{lab}</text></a>')
    return "".join(o)+"</svg>"

def tags(x):
    t=[LV[l] for l in x["levels"]]; h="".join(f"<li>{i}</li>" for i in t)
    if x["eng"]: h+="<li>Classes in English</li>"
    if x["own"]: h+='<li class="own">Own scholarship</li>'
    return h+"".join(f"<li>{g}</li>" for g in x["gov"])

# Home
def row(x):
    lab,reg=AREAS[x["area"]][:2]
    text=" ".join([x["abbr"],x["name"],x["en"],x["city"],lab,reg,x["type"]]+[F[f] for f in x["fields"]]+x["gov"])
    return f'''<li data-id="{x["slug"]}" data-area="{x["area"]}" data-region="{reg}" data-level="{x["levels"]}" data-field="{" ".join(x["fields"])}" data-type="{x["type"]}" data-eng="{x["eng"]}" data-own="{int(bool(x["own"]))}" data-gov="{" ".join(x["gov"])}" data-text="{e(text)}"><div><h3><a href="campus/{x["slug"]}.html">{e(x["name"])}</a></h3><p class="where">{e(x["city"])} · {x["type"]}</p></div><div class="abt">{e(x["about"])}<ul class="tags">{tags(x)}</ul></div><button class="save" type="button" data-id="{x["slug"]}" aria-pressed="false" aria-label="Save {e(x["abbr"])}">{STAR}</button></li>'''
regs=list(dict.fromkeys(["Java"]+[a[1] for a in AREAS.values()]))
opts="".join(f'<optgroup label="{r}">'+(f'<option value="{r}">All of {r}</option>' if sum(a[1]==r for a in AREAS.values())>1 else "")+"".join(f'<option value="{k}">{a[0]}</option>' for k,a in sorted(AREAS.items(),key=lambda i:i[1][0]) if a[1]==r)+"</optgroup>" for r in regs)
jn=sum(AREAS[x["area"]][1]=="Java" for x in U)
types=list(dict.fromkeys(x["type"] for x in U))
dates="".join(f'<li data-end="{d}"><b>{s}</b><span><a href="campus/{c}.html">{e(BY[c]["name"])}</a><br>{e(t)}</span></li>' for d,s,c,t in DATES)
home=f'''<section class="hero"><div class="wrap"><div><h1>Find a campus in Indonesia that admits foreign students</h1>
<p>{N} universities from Aceh to Manado, with entry rules, fees, scholarships and links to their own admission pages.</p>
<form class="find" id="find" role="search"><input type="search" id="hq" aria-label="Search by campus, city or field" placeholder="Campus, city or field"><button>Search</button></form></div>
<div>{svg("id","id","Map of campuses outside Java")}</div>
<div class="java"><p>Java, enlarged: {jn} of the {N} campuses are here. Choose a city to filter the list.</p><div class="scroller" tabindex="0" role="region" aria-label="Map of Java">{svg("java","jv","Map of campuses in Java")}</div></div></div></section>
<section class="band" id="directory"><div class="wrap"><h2>Campus directory</h2>
<div class="filters"><label>Search<input type="search" id="q" placeholder="Campus, city or field"></label>
<label>Place<select id="area"><option value="">Anywhere</option>{opts}</select></label>
<label>Level<select id="level"><option value="">Any level</option>{"".join(f'<option value="{k}">{v}</option>' for k,v in LV.items())}</select></label>
<label>Field<select id="field"><option value="">Any field</option>{"".join(f'<option value="{k}">{v}</option>' for k,v in F.items())}</select></label>
<label>Type<select id="type"><option value="">Any type</option>{"".join(f"<option>{t}</option>" for t in types)}</select></label></div>
<div class="f2"><label><input type="checkbox" id="eng">Classes in English</label><label><input type="checkbox" id="own">Own scholarship</label><label><input type="checkbox" id="knb">Hosts KNB</label><label><input type="checkbox" id="saved">Saved only</label><button class="link" id="reset" type="button" hidden>Clear filters</button><output id="count">{N} campuses</output></div>
<ul class="list">{"".join(map(row,sorted(U,key=lambda x:x["name"].lower())))}</ul>
<div class="none" hidden><p>No campus matches these filters.</p><button type="button" id="reset2">Clear filters</button></div></div></section>
<section class="band dates"><div class="wrap"><h2>Dates coming up</h2><ol>{dates}</ol><p>Applications for the government's KNB scholarship opened in February in 2026. The 2027 dates are not out yet.</p></div></section>
<section class="band"><div class="wrap"><h2>From application to arrival</h2><ol class="steps">
<li><h3>Apply to the campus</h3><p>Use the university's international admission page. Start at least five months before classes.</p></li>
<li><h3>Get your acceptance letter</h3><p>You need it for both the study permit and the visa.</p></li>
<li><h3>Study permit and E30B visa</h3><p>The campus normally applies for the study permit and acts as your guarantor.</p></li>
<li><h3>Arrive and register your stay</h3><p>Your visa becomes a limited stay permit (ITAS). The international office guides you.</p></li></ol>
<p style="margin-top:30px"><a class="btn" href="guide.html">Read the full guide</a></p></div></section>'''
page("index.html","campus.id: Indonesian universities for foreign students",f"A directory of {N} Indonesian universities that admit foreign students. Filter by city, level, field, English-taught classes and scholarships, with links to official admission pages.",home,"",
 {"@context":"https://schema.org","@type":"WebSite","name":"campus.id","url":SITE,"inLanguage":"en"})

# Campus pages
for x in U:
    lab,reg=AREAS[x["area"]][:2]
    facts=[("How you get in",x["routes"]),("Entry requirements",x["entry"]),("Fees",x["fee"]),("Timing",x["timing"]),("Its own scholarship",x["own"])]
    g={"KNB":"KNB (degree scholarship for students from developing countries)","Darmasiswa":"Darmasiswa (one year of language, arts and culture, no degree)","TIAS":"TIAS (Indonesian AID Scholarship, for nominated applicants)"}
    dl="".join(f"<div><dt>{a}</dt><dd>{e(b)}</dd></div>" for a,b in facts if b)
    missing=[a.lower() for a,b in facts[1:4] if not b]
    if missing: dl+=f'<div><dt>Not confirmed</dt><dd>We found no current figures for {" or ".join([", ".join(missing[:-1]),missing[-1]] if len(missing)>1 else missing)}. Ask the campus.</dd></div>'
    if x["gov"]: dl+='<div><dt>Government scholarships</dt><dd>'+"<br>".join(g[i] for i in x["gov"])+'<br><a href="../scholarships.html">How these work</a></dd></div>'
    dl+=f'<div><dt>Levels</dt><dd>{", ".join(LV[l] for l in x["levels"])}</dd></div><div><dt>Fields</dt><dd>{", ".join(F[f] for f in x["fields"])}. Some programmes may be closed to foreign students.</dd></div>'
    if x["rank"]: dl+=f'<div><dt>World ranking</dt><dd>{x["rank"]} in the QS World University Rankings 2027</dd></div>'
    near=[y for y in U if y["area"]==x["area"] and y is not x]; where=lab
    if not near: near=[y for y in U if AREAS[y["area"]][1]==reg and y is not x][:8]; where=reg
    nb=f'<h2>Other campuses in {where}</h2><ul class="near">'+"".join(f'<li><a href="{y["slug"]}.html">{e(y["name"])}</a></li>' for y in near)+"</ul>" if near else '<h2>Other islands</h2><p><a href="../index.html#directory">See the whole directory</a></p>'
    en="" if x["en"]==x["name"] else f'<p class="en">{e(x["en"])}</p>'
    warn='<p class="warn">Some of the official pages we read for this campus are several years old or undated. Write to the international office before you plan around these details.</p>' if x["old"] else ""
    mail=f'<p>Email: <a href="mailto:{x["email"]}">{x["email"]}</a></p>' if x["email"] else ""
    body=f'''<section class="page"><div class="wrap"><p class="crumb"><a href="../index.html#directory">All campuses</a></p><h1>{e(x["name"])}</h1>{en}<p>{e(x["about"])}</p><p><strong>{e(x["city"])}</strong> · {x["type"]} · {e(x["abbr"])}</p></div></section>
<section class="band"><div class="wrap"><div class="two"><div>{warn}<dl class="facts">{dl}</dl></div>
<aside class="side"><h2>Official pages</h2><ul>{"".join(f'<li><a href="{e(u_)}" rel="noopener">{e(t)}</a></li>' for t,u_ in x["links"])}</ul>{mail}<p><button class="save" style="width:auto;padding:0 16px;gap:10px" type="button" data-id="{x["slug"]}" aria-pressed="false">{STAR}<span>Save this campus</span></button></p><p>Checked on {CHECKED}.</p></aside></div>
<div style="margin-top:56px">{nb}</div></div></section>'''
    page(f'campus/{x["slug"]}.html',f'{x["name"]} ({x["abbr"]}) for foreign students',f'How foreign students get into {x["name"]} in {x["city"]}: entry requirements, fees, dates, scholarships and official admission links.',body,"",
     {"@context":"https://schema.org","@type":"CollegeOrUniversity","name":x["name"],"alternateName":[x["en"],x["abbr"]],"address":{"@type":"PostalAddress","addressLocality":x["city"],"addressCountry":"ID"}})

# Scholarships
own="".join(f'<tr><td><a href="campus/{x["slug"]}.html">{e(x["name"])}</a></td><td>{e(x["own"])}</td></tr>' for x in sorted(U,key=lambda x:x["name"].lower()) if x["own"])
hosts=lambda g:", ".join(f'<a href="campus/{x["slug"]}.html">{e(x["abbr"])}</a>' for x in U if g in x["gov"])
page("scholarships.html","Scholarships for foreign students in Indonesia","KNB, Darmasiswa, TIAS and the scholarships that Indonesian universities offer to foreign students, with last known dates and host campuses.",f'''
<section class="page"><div class="wrap"><h1>Scholarships for foreign students</h1><p>Three government programmes and {sum(bool(x["own"]) for x in U)} campuses with money of their own.</p></div></section>
<section class="band"><div class="wrap prose">
<h2>KNB: a full degree</h2><p>For students from developing countries who want a bachelor's, master's or doctoral degree. The 2026 guidelines count 47 host universities and 1,173 study programmes. Awards cover tuition, a monthly living allowance, health insurance and airfare. Most students spend the first year learning Indonesian.</p>
<p><strong>Last round:</strong> 2 February to 31 March 2026. <strong>Apply at</strong> <a href="https://knb.kemdiktisaintek.go.id">knb.kemdiktisaintek.go.id</a>. You will usually need a letter from the Indonesian embassy.</p><p><strong>Hosts in this directory:</strong> {hosts("KNB")}</p>
<h2>Darmasiswa: a year of language and culture</h2><p>A non-degree programme in Indonesian language, arts, music and crafts, open to people from countries with diplomatic relations with Indonesia. Applicants must be at least 18 and have finished secondary school. It pays a monthly allowance but not the international flight. The upper age limit has changed between rounds, so check the current call.</p>
<p><strong>Last round:</strong> 15 May to 15 June 2026. <strong>Apply at</strong> <a href="https://darmasiswa.kemendikdasmen.go.id">darmasiswa.kemendikdasmen.go.id</a>.</p><p><strong>Hosts in this directory:</strong> {hosts("Darmasiswa")}</p>
<h2>TIAS: for nominated applicants</h2><p>The Indonesian AID Scholarship funds degrees for officials and other applicants nominated by priority partner countries. You cannot apply without a nomination.</p><p><strong>Last round:</strong> 17 February to 17 April 2026.</p><p><strong>Hosts in this directory:</strong> {hosts("TIAS")}</p>
<h2>Scholarships from the campuses</h2><p>These are the latest terms we found. Amounts and conditions are set again each year.</p><div class="tbl"><table class="stack"><thead><tr><th scope="col">Campus</th><th scope="col">What it offers</th></tr></thead><tbody>{own}</tbody></table></div></div></section>''',"scholarships.html")

# Guide
page("guide.html","How to apply to a university in Indonesia","Steps, documents, language rules, study permit and the E30B student visa for foreign students applying to Indonesian universities.",'''
<section class="page"><div class="wrap"><h1>How to apply as a foreign student</h1><p>Start five to eight months ahead. The study permit and visa alone can take two to three months after you are accepted.</p></div></section>
<section class="band"><div class="wrap two"><div class="prose">
<h2>Choose the kind of study</h2><ul><li><strong>International class.</strong> Taught in English, often with a semester abroad or a double degree. Fees are higher.</li><li><strong>Regular class.</strong> Taught in Indonesian. Many campuses ask for up to a year of language study (BIPA) first.</li><li><strong>Exchange or visiting semester.</strong> Usually arranged through your home university.</li><li><strong>Language and culture.</strong> BIPA courses and the Darmasiswa programme. No degree.</li></ul>
<h2>Prepare your documents</h2><ul><li>Passport. Immigration asks for at least 6 months of validity, and several campuses ask for 18.</li><li>Diploma and transcripts with an English translation. Some campuses want an apostille or a letter from the Indonesian embassy.</li><li>English certificate. TOEFL ITP 450 to 500 or IELTS 5.0 to 6.0 is common for bachelor's degrees.</li><li>Health certificate, photo, motivation letter and CV.</li><li>Bank statement for the last three months showing at least USD 2,000.</li></ul>
<h2>Study permit</h2><p>Every foreign student needs a study permit (<em>izin belajar</em>) from the higher education ministry. The international office normally starts the application after you accept your place, so send your documents quickly.</p>
<h2>E30B student visa</h2><p>E30B is the visa for higher education, including exchange. E30A is only for school pupils.</p>
<div class="tbl"><table class="stack"><thead><tr><th scope="col">Topic</th><th scope="col">What immigration and campus pages say</th></tr></thead><tbody>
<tr><td>Guarantor</td><td>Required: your university, or an individual guarantor</td></tr>
<tr><td>Length of stay</td><td>1, 2 or 4 years</td></tr>
<tr><td>Visa fee</td><td>IDR 6,000,000 for 1 year, IDR 8,500,000 for 2 years, IDR 12,000,000 for 4 years</td></tr>
<tr><td>Use it by</td><td>90 days after it is issued</td></tr>
<tr><td>Work</td><td>Not allowed on a student stay permit</td></tr></tbody></table></div>
<p style="margin-top:18px">Apply on the official site, <a href="https://evisa.imigrasi.go.id">evisa.imigrasi.go.id</a>. Check the fee there on the day you apply.</p>
<h2>After you arrive</h2><ol><li>Report to the international office in your first days.</li><li>Make sure your visa has become a limited stay permit (ITAS, also called KITAS).</li><li>Ask which local registrations you need and when to renew.</li><li>Tell the office before you travel abroad or change your address, passport or programme.</li></ol></div>
<aside class="side"><h2>Avoid problems</h2><ul><li><p>Pay only to an account named on the university's own website.</p></li><li><p>Do not enter on a tourist visa to start a degree.</p></li><li><p>Ask whether the programme is accredited and whether your home country recognises it.</p></li><li><p>Medicine is often closed to foreigners or has separate rules.</p></li></ul>
<h2 style="margin-top:26px">Official sites</h2><ul><li><a href="https://evisa.imigrasi.go.id">Immigration e-visa</a></li><li><a href="https://www.imigrasi.go.id/wna/daftar-visa-indonesia/E30B">E30B visa page</a></li><li><a href="https://knb.kemdiktisaintek.go.id">KNB scholarship</a></li><li><a href="https://darmasiswa.kemendikdasmen.go.id">Darmasiswa</a></li></ul></aside></div></section>''',"guide.html")

# About
src="".join(f'<li><strong>{e(x["abbr"])}</strong>: '+", ".join(f'<a href="{e(l)}">{e(t)}</a>' for t,l in x["links"])+"</li>" for x in U)
page("about.html","About campus.id","How campus.id chooses universities, where its information comes from and what it leaves out.",f'''
<section class="page"><div class="wrap"><h1>About campus.id</h1><p>An independent directory that helps foreign students find Indonesian universities open to them.</p></div></section>
<section class="band"><div class="wrap prose">
<h2>How a campus gets listed</h2><p>We include a university when its own website shows that it takes foreign students: a degree route, an exchange, a language course or a scholarship for non-Indonesians. A listing is not a recommendation, and no campus pays to appear. The list is not complete, because Indonesia has several thousand higher education institutions.</p>
<h2>Where the details come from</h2><p>We gathered the details on {CHECKED} from search results covering the universities' own pages, scholarship guidelines and the immigration service. We did not contact the campuses. {sum(x["old"] for x in U)} campus pages carry a warning because the pages behind them are old or undated.</p>
<h2>What we leave out</h2><p>Where a university gives no current fee, date or language score, the page says so. World rankings appear only where news reports or the universities agreed on the QS 2027 position.</p>
<h2>Sources by campus</h2><ul>{src}</ul>
<p>Map shapes: Natural Earth. Fonts: Archivo and Hanken Grotesk, SIL Open Font License.</p></div></section>''',"about.html")

page("404.html","Page not found","This page does not exist on campus.id.",'<section class="page"><div class="wrap"><h1>This page does not exist</h1><p>The campus may have moved to a new address on this site.</p><p><a class="btn" href="/index.html#directory">Open the directory</a></p></div></section>')
paths=["","scholarships.html","guide.html","about.html"]+[f'campus/{x["slug"]}.html' for x in U]
(ROOT/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+"".join(f"<url><loc>{SITE}{p}</loc></url>" for p in paths)+"</urlset>\n")
(ROOT/"robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /_build/\nSitemap: {SITE}sitemap.xml\n")
(ROOT/"assets/icon.svg").write_text(LOGO.replace("<svg ",'<svg xmlns="http://www.w3.org/2000/svg" ').replace(' aria-hidden="true"',""))
print("built",N,"campuses")
