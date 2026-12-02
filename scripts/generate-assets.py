"""Rebuild the original profile artwork with local OFL font files."""
import argparse
from pathlib import Path
from html import escape
from random import Random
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
orbits = f'''<g fill="none" stroke="{GREY}" opacity=".65"><circle r="133" stroke-dasharray="1 6"/><circle r="142" opacity=".48"/><ellipse rx="273" ry="70" transform="rotate(-13)"/><ellipse rx="273" ry="70" transform="rotate(13)" opacity=".32"/><path d="M-166 0H-117M117 0H166M0-157V-139M0 139V157"/></g>'''
hero = f'''<ellipse cx="450" cy="177" rx="345" ry="185" fill="url(#halo)"/>{stars}
<g class="motion" fill="{ICE}"><animateTransform attributeName="transform" type="translate" values="0 0;9 -8;0 0" dur="24s" repeatCount="indefinite"/><circle cx="172" cy="99" r="2"/><circle cx="733" cy="144" r="1.4"/><circle cx="682" cy="298" r="1.7"/></g>
<g transform="translate(450 165)">{orbits}<g class="motion"><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="44s" repeatCount="indefinite"/><circle r="133" fill="none" stroke="{ICE}" stroke-dasharray="39 797"/><circle cx="-133" r="3" fill="{ICE}"/></g></g>
{txt("NEXUS ARCHIVE  /  ACCESS OPEN",45,52)}{txt("JAPAN  /  MYH-01",855,52,12,GREY,"end")}
{emblem(450,137,1.24)}
<rect x="75" y="228" width="750" height="136" fill="{DARK}" opacity=".89"/>
{lettering("THE NEXUS ARCHIVE",450,274,51)}
{lettering("MIN YE HTUT",450,315,27)}
{txt("GUARDIAN OF SYSTEMS",450,344,15,ICE,"middle")}
{lettering("Architect of Tomorrow.",450,376,25,cormorant)}
<path d="M46 401H282M618 401H854" stroke="{GREY}" opacity=".55"/>
{txt("MYH-01 // SYSTEM OPERATIONAL",450,406,14,ICE,"middle")}'''
write("nexus-header",429,hero,"The Nexus Archive — Min Ye Htut","Guardian of Systems. Architect of Tomorrow. MYH-01, system operational. An orbital emblem over a starfield.")

def strip(name,title,left,right,h=130):
    body=f'<ellipse cx="450" cy="{h/2}" rx="290" ry="90" fill="url(#halo)"/>{emblem(82,h/2,.68)}{emblem(818,h/2,.68)}'
    body+=lettering(title,450,65,34)+txt(left+"  /  "+right,450,95,13,ICE,"middle")
    write(name,h,body,title,left+" / "+right)

strip("identity-archive","Identity Archive","MYH-01","SOFTWARE ENGINEER · JAPAN")
strip("mission-header","Mission Records","PUBLIC REPOSITORIES","GITHUB")
strip("transmission-footer","The Archive Endures.","DESIGNED AND ENGINEERED BY MIN YE HTUT","END OF TRANSMISSION.")
strip("defense-launch","Launch Defense Protocol","GITHUB PAGES","OPEN GAME")

groups = [
    ("Frontend",["React","JavaScript","TypeScript","HTML","CSS"]),
    ("Backend",["Laravel","PHP",".NET","VB.NET"]),
    ("Database",["Oracle Database"]),
    ("Cloud",["AWS","AWS Lambda","AWS Amplify"]),
    ("Artificial Intelligence",["OpenAI API"]),
    ("Business Platforms",["Microsoft Power Platform","WordPress","Salesforce"]),
    ("Development Tools",["Git","GitHub"]),
]
for side in (0,1):
    subset = groups[:4] if side == 0 else groups[4:]
    body = f'<ellipse cx="340" cy="210" rx="270" ry="190" fill="url(#halo)"/>{lettering("Technology Constellation",340,60,34)}'
    body+=f'<g transform="translate(340 184) scale(.46)">{orbits}</g>{emblem(340,177,.8)}'
    body+=f'<g class="motion"><animateTransform attributeName="transform" type="rotate" from="0 340 184" to="360 340 184" dur="28s" repeatCount="indefinite"/><circle cx="407" cy="184" r="3" fill="{ICE}"/></g>'
    body+=txt("MYH-01 TECHNOLOGY CORE",340,258,17,ICE,"middle")
    height=600 if side==0 else 520
    for i,(group,nodes) in enumerate(subset):
        x=56+(i%2)*312
        y=323+(i//2)*142
        body+=f'<path d="M340 269Q{x+102} {y-46} {x} {y-3}" fill="none" stroke="{GREY}" opacity=".55"/>'
        body+=txt(group.upper(),x,y,15,ICE)
        for j,node in enumerate(nodes):
            ny=y+25+j*20
            body+=f'<path d="M{x} {ny-5}l4-4 4 4-4 4Z" fill="{GREY}"/>'+txt(node,x+16,ny,16,ICE)
    write("technology-constellation"+("-systems" if side else ""),height,body,"Technology Constellation","; ".join(k+": "+", ".join(v) for k,v in subset),680)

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
