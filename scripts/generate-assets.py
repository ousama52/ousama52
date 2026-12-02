"""Rebuild the original profile artwork with local OFL font files."""
import argparse
from pathlib import Path
from html import escape
from random import Random
from math import cos, sin, pi
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"
DARK, METAL, GREY, ICE = "#101318", "#242930", "#858F9D", "#E4EBF5"
parser = argparse.ArgumentParser()
parser.add_argument("--font-dir", type=Path, required=True)
fonts = parser.parse_args().font_dir
cinzel = TTFont(fonts / "cinzel.ttf")
cormorant = TTFont(fonts / "cormorantgaramond.ttf")

def lettering(value, x, y, size, font=cinzel):
    glyphs = font.getGlyphSet()
    cmap = font.getBestCmap()
    names = [cmap[ord(c)] for c in value]
    scale = size / font["head"].unitsPerEm
    advance = sum(glyphs[name].width for name in names)
    result = []
    for name in names:
        pen = SVGPathPen(glyphs)
        glyphs[name].draw(pen)
        result.append(f'<path transform="translate({x:.3f} {y}) scale({scale:.5f} {-scale:.5f})" d="{pen.getCommands()}"/>')
        x += glyphs[name].width * scale
    return f'<g fill="{ICE}" transform="translate({-advance*scale/2:.3f} 0)"><title>{escape(value)}</title>{"".join(result)}</g>'

def txt(value, x, y, size=12, fill=GREY, align="start"):
    return f'<text x="{x}" y="{y}" fill="{fill}" font-family="monospace" font-size="{size}" text-anchor="{align}" letter-spacing="1">{escape(value)}</text>'

def frame(w, h, body, title, desc):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">
<title id="title">{escape(title)}</title><desc id="desc">{escape(desc)}</desc>
<style>@media (prefers-reduced-motion: reduce) {{ .motion {{ display:none }} }}</style>
<defs><radialGradient id="halo"><stop stop-color="{GREY}" stop-opacity=".24"/><stop offset="1" stop-color="{DARK}" stop-opacity="0"/></radialGradient><pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M28 0H0V28" fill="none" stroke="{GREY}" stroke-opacity=".10"/></pattern></defs>
<rect width="{w}" height="{h}" fill="{DARK}"/><rect width="{w}" height="{h}" fill="url(#grid)"/>
<path d="M34 12H{w-34}L{w-12} 34V{h-34}L{w-34} {h-12}H34L12 {h-34}V34Z" stroke="{GREY}" stroke-opacity=".55" fill="none"/>
<path d="M18 56V36L36 18H62 M{w-62} 18H{w-36}L{w-18} 36V56 M18 {h-56}V{h-36}L36 {h-18}H62 M{w-62} {h-18}H{w-36}L{w-18} {h-36}V{h-56}" stroke="{ICE}" fill="none"/>
{body}</svg>'''

def write(name, h, body, title, desc, w=900):
    (OUT / (name + ".svg")).write_text(frame(w,h,body,title,desc),encoding="utf-8")

def emblem(x,y,scale=1):
    return f'''<g transform="translate({x} {y}) scale({scale})" stroke="{ICE}" fill="{METAL}" stroke-width="1.5"><path d="M0-39 34-19 34 19 0 39-34 19-34-19Z"/><path d="M-22 15-14-17 0 5 14-17 22 15 8 15 0 26-8 15Z" fill="none"/><path d="M0-23 6-13 0-4-6-13Z" fill="{ICE}"/></g>'''

rng = Random(52)
stars = ''.join(f'<circle cx="{rng.randrange(25,875)}" cy="{rng.randrange(25,395)}" r="{rng.choice([.6,.8,1.3])}" fill="{ICE}" opacity=".36"/>' for _ in range(115))
rings = "".join(f'<circle cx="450" cy="215" r="{r}" fill="none" stroke="{GREY}" opacity=".25"/>' for r in (66,101,134,172,218,269,327))
hero = f'''<ellipse cx="450" cy="220" rx="410" ry="291" fill="url(#halo)"/>
{stars}{rings}
<g class="motion" fill="{ICE}" opacity=".5"><animateTransform attributeName="transform" type="translate" values="0 0;12 -10;0 0" dur="24s" repeatCount="indefinite"/><circle cx="120" cy="134" r="2"/><circle cx="744" cy="117" r="2"/><circle cx="775" cy="405" r="1.5"/></g>
<g class="motion" fill="none" stroke="{ICE}">
<animateTransform attributeName="transform" type="rotate" from="0 450 215" to="360 450 215" dur="58s" repeatCount="indefinite"/>
<circle cx="450" cy="215" r="172" stroke-dasharray="20 1061" opacity=".68"/>
<circle cx="450" cy="215" r="218" stroke-dasharray="2 1368" stroke-width="3"/>
</g>
<circle cx="450" cy="215" r="218" stroke="{GREY}" fill="none" stroke-dasharray="1 15" opacity=".55"/>
{emblem(450,105,1.35)}
{txt("CHAPTER I",48,56,15,GREY)}
{txt("T H E   N E X U S   A R C H I V E",450,198,21,GREY,"middle")}
<rect x="64" y="222" width="772" height="170" fill="{DARK}" opacity=".94"/>
{lettering("MIN YE HTUT",450,310,79)}
{lettering("GUARDIAN OF SYSTEMS",450,365,31)}
<path d="M270 408H630" stroke="{GREY}" opacity=".66"/>
{lettering("Architect of Tomorrow.",450,454,38,cormorant)}
{txt("DESIGNATION / MYH-01",48,516,17,GREY)}
{txt("SYSTEM OPERATIONAL",852,516,17,ICE,"end")}
<circle cx="635" cy="510" r="4" fill="{ICE}"/>
<circle class="motion" cx="635" cy="510" r="8" fill="none" stroke="{ICE}"><animate attributeName="opacity" values=".2;1;.2" dur="6s" repeatCount="indefinite"/></circle>'''
write("nexus-profile-hero",550,hero,"The Nexus Archive — Min Ye Htut","Guardian of Systems. Architect of Tomorrow. MYH-01, system operational.")

def strip(name,title,left,right,h=130):
    body=f'<ellipse cx="450" cy="{h/2}" rx="290" ry="90" fill="url(#halo)"/>{emblem(82,h/2,.68)}{emblem(818,h/2,.68)}'
    body+=lettering(title,450,65,34)+txt(left+"  /  "+right,450,95,13,ICE,"middle")
    write(name,h,body,title,left+" / "+right)

strip("identity-archive","Identity Archive","MYH-01","SOFTWARE ENGINEER · JAPAN")
strip("mission-header","Mission Records","PUBLIC REPOSITORIES","GITHUB")
strip("transmission-footer","The Archive Endures.","DESIGNED AND ENGINEERED BY MIN YE HTUT","END OF TRANSMISSION.")
strip("defense-launch","Launch Defense Protocol","GITHUB PAGES","OPEN GAME")

orbit_labels = ["React", "AWS", "Oracle", "Laravel", ".NET", "OpenAI", "Power Platform", "TypeScript"]
cx, cy = 400, 351
body = f'<ellipse cx="{cx}" cy="{cy}" rx="328" ry="274" fill="url(#halo)"/>'
body += lettering("Technology Constellation",cx,70,35)
for radius in (65,99,145,215,260):
    body += f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="none" stroke="{GREY}" stroke-dasharray="2 5" opacity=".51"/>'
for index, name in enumerate(orbit_labels):
    angle = index*pi/4-pi/2
    x, y = round(cx+215*cos(angle)), round(cy+215*sin(angle))
    body += f'<path d="M{cx} {cy}L{x} {y}" stroke="{GREY}" opacity=".55"/>'
for index, name in enumerate(orbit_labels):
    angle = index*pi/4-pi/2
    x, y = round(cx+215*cos(angle)), round(cy+215*sin(angle))
    body += f'<circle cx="{x}" cy="{y}" r="52" fill="{METAL}" stroke="{GREY}"/><circle cx="{x}" cy="{y}" r="44" fill="none" stroke="{ICE}" opacity=".42"/>'
    lines = name.split() if len(name)>10 else [name]
    for row, line in enumerate(lines):
        body += txt(line.upper(),x,y+6+20*row-10*(len(lines)-1),14 if len(line)>=9 else 18,ICE,"middle")
body += f'<g class="motion"><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="28s" repeatCount="indefinite"/><circle cx="{cx+260}" cy="{cy}" r="4" fill="{ICE}"/></g>'
body += emblem(cx,cy,.98)+txt("MYH-01 CORE",cx,cy+63,17,ICE,"middle")
body += txt("CONNECTED SYSTEMS / CORE ARCHITECTURE",cx,645,17,GREY,"middle")
write("technology-orbital-map",678,body,"Technology Constellation","MYH-01 Core with eight highlighted technology nodes. The full stack follows in the README.",800)

identity = ""
for index, (label, value) in enumerate([("DESIGNATION","MYH-01"),("CLASSIFICATION","ENGINEER"),("BASE","JAPAN")]):
    x = 38+index*280
    identity += f'<rect x="{x}" y="32" width="264" height="112" fill="{METAL}" stroke="{GREY}"/>'
    identity += txt(label,x+132,66,18,GREY,"middle")+lettering(value,x+132,114,29)
write("identity-metadata",176,identity,"Identity metadata","Designation MYH-01. Classification engineer. Base Japan.")

for number, name, language, stars in [
    ("01","TelegramBot","TYPESCRIPT",0),("02","Telegram-Memo","C#",0),
    ("03","EAMS","TYPESCRIPT",1),("04","JPath","C#",1),
]:
    card = f'<path d="M45 105H850" stroke="{GREY}" opacity=".45"/>{emblem(803,63,.62)}'
    card += txt(f"MYH-M{number} / PUBLIC REPOSITORY",55,49,16,GREY)
    card += f'<text x="55" y="85" font-size="28" font-family="monospace" fill="{ICE}">{name}</text>'
    card += txt(f"{language} / {stars} {'STAR' if stars==1 else 'STARS'}",55,137,18,ICE)
    card += txt("VIEW RECORD  ↗",845,137,17,ICE,"end")
    write(f"mission-{number}",169,card,name,f"{language}. {stars} stars in the README snapshot.")

body=f'''<ellipse cx="609" cy="221" rx="270" ry="163" fill="url(#halo)"/>
{lettering("Defense Protocol",450,74,49)}{txt("THE LAST FIREWALL",450,105,17,ICE,"middle")}
<path d="M46 132H854 M46 329H854" stroke="{GREY}" opacity=".5"/>
<g stroke="{GREY}" fill="none" opacity=".72"><path d="M74 226H829M646 151V307"/><circle cx="646" cy="226" r="69" stroke-dasharray="2 5"/><circle cx="646" cy="226" r="54"/></g>
{emblem(646,226,.84)}
<g stroke="{ICE}" stroke-width="2" fill="{METAL}">
<path d="M183 173 199 223 232 254 198 244 183 260 168 244 134 254 167 223Z"/><path d="M183 194 193 234 183 229 173 234Z" fill="{ICE}"/><path d="M175 264l8 18 8-18" fill="none"/>
<path class="threat" d="M395 160l13 14 16-10-3 20 17 8-18 8 4 19-16-10-13 14-4-19-18-2 12-12-9-15 18 1Z"/>
<g class="threat trojan"><path d="M516 258l20-14 20 14v25l-20 13-20-13Z"/><path d="M527 265l9-5 9 5v11l-9 6-9-6Z" fill="{ICE}"/></g>
<path class="threat worm" d="M277 159q25 16 20 32t22 22" fill="none" stroke-dasharray="8 5" stroke-width="8"/>
</g>
<g class="motion" stroke="{ICE}" stroke-width="3"><animateTransform attributeName="transform" type="translate" values="0 0;0 -84;0 0" keyTimes="0;.97;1" dur="2.6s" repeatCount="indefinite"/><path d="M176 209v-12m14 12v-12"/></g>
<path d="M176 206v-12m14 12v-12" stroke="{ICE}" opacity=".46"/>
{txt("MYH-01 SENTINEL",72,309,13,ICE)}{txt("TECHNOLOGY CORE",646,312,13,ICE,"middle")}
{txt("SYSTEM INTEGRITY",46,359,12,ICE)}<path d="M204 355H351" stroke="{GREY}" stroke-width="5"/><path d="M204 355H330" stroke="{GREY}" stroke-width="5"/><path class="motion" d="M204 355H330" stroke="{ICE}" stroke-width="5"><animate attributeName="opacity" values="1;.48;1" dur="3s" repeatCount="indefinite"/></path>
{''.join(f'<rect x="{374+i*80}" y="342" width="72" height="24" fill="{METAL}" stroke="{GREY}" opacity=".72"/>'+txt(name,410+i*80,358,10,ICE,"middle") for i,name in enumerate(["REACT","LARAVEL","ORACLE",".NET","AWS","OPENAI"]))}'''
write("defense-preview",385,body,"Defense Protocol — The Last Firewall","A Sentinel fires security pulses at a virus, a segmented worm, and an armored trojan near six technology modules.")
