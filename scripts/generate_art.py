"""Compose the profile's scratched-steel illustrations from the original artwork."""
from argparse import ArgumentParser
from base64 import b64encode
from pathlib import Path
from random import Random

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont


ASSETS = Path(__file__).resolve().parents[1] / "assets"


class Lettering:
    def __init__(self, font):
        self.font = TTFont(font)
        self.glyphs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.units = self.font["head"].unitsPerEm

    def outline(self, text, x, baseline, size, fill, centered=False):
        names = [self.cmap[ord(char)] for char in text]
        scale = size / self.units
        width = sum(self.glyphs[name].width for name in names)
        x = x - width * scale / 2 if centered else x
        position = 0
        paths = []
        for name in names:
            glyph = self.glyphs[name]
            pen = SVGPathPen(self.glyphs)
            glyph.draw(pen)
            commands = pen.getCommands()
            if commands:
                paths.append(f'<path d="{commands}" transform="translate({position})"/>')
            position += glyph.width
        return f'<g aria-hidden="true" fill="{fill}" transform="translate({x:.2f} {baseline}) scale({scale:.6f} {-scale:.6f})">{"".join(paths)}</g>'


def embed(path, mime):
    return f'data:image/{mime};base64,{b64encode(path.read_bytes()).decode()}'


def save(name, w, h, title, content):
    image = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title">
<title id="title">{title}</title>
<defs>
  <clipPath id="cut"><path d="M1 17 17 1H{w-17}L{w-1} 17V{h-17}L{w-17} {h-1}H17L1 {h-17}Z"/></clipPath>
  <linearGradient id="plate" x2="100%" y2="100%"><stop stop-color="#1b1c1e"/><stop offset=".48" stop-color="#090a0b"/><stop offset="1" stop-color="#181818"/></linearGradient>
  <linearGradient id="metal" x2="0" y2="100%"><stop stop-color="#eee8db"/><stop offset=".49" stop-color="#d1c4aa"/><stop offset="1" stop-color="#969087"/></linearGradient>
  <linearGradient id="fade"><stop stop-color="#050506" stop-opacity=".78"/><stop offset=".5" stop-color="#060606" stop-opacity=".28"/><stop offset="1" stop-color="#050506" stop-opacity="0"/></linearGradient>
  <linearGradient id="top" x2="0" y2="100%"><stop stop-color="#111213"/><stop offset=".43" stop-color="#111213"/><stop offset="1" stop-color="#111213" stop-opacity="0"/></linearGradient>
  <radialGradient id="amber"><stop stop-color="#edc88c" stop-opacity=".64"/><stop offset=".34" stop-color="#c69e62" stop-opacity=".24"/><stop offset="1" stop-color="#c69e62" stop-opacity="0"/></radialGradient>
  <radialGradient id="fog"><stop stop-color="#a9afb5" stop-opacity=".3"/><stop offset="1" stop-color="#a9afb5" stop-opacity="0"/></radialGradient>
  <pattern id="hairline" width="37" height="31" patternUnits="userSpaceOnUse"><path d="M0 15 17 0m4 31 16-14m-11-5 11-10" stroke="#aeb1b0" opacity=".11" stroke-width=".8"/></pattern>
</defs>
<style>
  .mono{{font-family:ui-monospace,Consolas,'Liberation Mono',monospace}}
  .fog{{animation:fog 21s ease-in-out infinite alternate}}
  .second{{animation-duration:30s;animation-direction:alternate-reverse}}
  .dust{{animation:dust 7s linear infinite}}
  .flame{{animation:flame 4.1s ease-in-out infinite}}
  .patrol{{animation:patrol 13s linear infinite}}
  .facing{{animation:facing 13s step-end infinite}}
  .rear{{animation:rear 13s linear infinite}}
  .fore{{animation:fore 13s linear infinite}}
  .breath{{animation:breath 3.1s ease-in-out infinite}}
  .traverse{{animation:traverse 5s linear infinite}}
  .dial{{animation:dial 14s linear infinite}}
  .mark{{animation:flame 3.2s ease-in-out infinite}}
  @keyframes fog{{from{{transform:translateX(-82px)}}to{{transform:translateX(113px)}}}}
  @keyframes dust{{0%{{transform:translate(-12px,28px);opacity:0}}30%{{opacity:.76}}100%{{transform:translate(50px,-88px);opacity:0}}}}
  @keyframes flame{{0%,100%{{opacity:.31}}25%{{opacity:.84}}54%{{opacity:.61}}71%{{opacity:.93}}}}
  @keyframes patrol{{0%{{transform:translateX(-48px)}}32%,63%{{transform:translateX(50px)}}95%,100%{{transform:translateX(-48px)}}}}
  @keyframes facing{{0%{{transform:scaleX(1)}}63%{{transform:scaleX(-1)}}95%{{transform:scaleX(1)}}}}
  @keyframes rear{{0%,16%,32%,63%,79%,95%,100%{{transform:rotate(0)}}4%,20%,67%,83%{{transform:rotate(12deg)}}8%,24%,71%,87%{{transform:rotate(-9deg)}}12%,28%,75%,91%{{transform:rotate(5deg)}}}}
  @keyframes fore{{0%,16%,32%,63%,79%,95%,100%{{transform:rotate(0)}}4%,20%,67%,83%{{transform:rotate(-10deg)}}8%,24%,71%,87%{{transform:rotate(11deg)}}12%,28%,75%,91%{{transform:rotate(-6deg)}}}}
  @keyframes breath{{50%{{transform:translateY(1.4px)}}}}
  @keyframes traverse{{to{{stroke-dashoffset:-48}}}}
  @keyframes dial{{to{{transform:rotate(360deg)}}}}
  @media(prefers-reduced-motion:reduce){{.fog,.dust,.flame,.patrol,.facing,.rear,.fore,.breath,.traverse,.dial,.mark{{animation:none}}.dust{{display:none}}}}
</style>
<g clip-path="url(#cut)">
<rect width="{w}" height="{h}" fill="url(#plate)"/>
{content}
</g>
<path d="M1 17 17 1H{w-17}L{w-1} 17V{h-17}L{w-17} {h-1}H17L1 {h-17}Z" fill="none" stroke="#a09279"/>
<path d="M9 21 21 9H{w-21}L{w-9} 21V{h-21}L{w-21} {h-9}H21L9 {h-21}Z" fill="none" stroke="#615a50"/>
<path d="M17 42V25l8-8h19m{w-88} 0h19l8 8v17M17 {h-42}v17l8 8h19m{w-88} 0h19l8-8v-17" stroke="#c0ad89" fill="none" opacity=".66"/>
</svg>
"""
    (ASSETS / name).write_text(image, encoding="utf-8", newline="\n")


def fine_scratches(w, h):
    rng = Random(440)
    return "\n".join(
        f'<path d="M{x} {y}l{rng.randrange(6,39)} {-rng.randrange(1,6)}" stroke="#bcb9af" stroke-opacity="{rng.uniform(.04,.2):.2f}"/>'
        for x,y in ((rng.randrange(w),rng.randrange(h)) for _ in range(121))
    )


def motes(x, y):
    rng = Random(25)
    return "\n".join(
        f'<circle class="dust" cx="{x+rng.randrange(-91,137)}" cy="{y+rng.randrange(-43,21)}" r="{rng.choice((.7,1,1,1.5))}" fill="{rng.choice(("#e2cda7","#d3d2c1","#cdb791"))}" style="animation-delay:-{rng.uniform(0,7):.1f}s"/>'
        for _ in range(21)
    )


def sprite(x, y, scale, source):
    return f"""<defs>
    <image id="walker" width="93" height="168" style="image-rendering:pixelated" href="{source}"/>
    <clipPath id="back-leg"><path d="M12 125h26v43H12z"/></clipPath>
    <clipPath id="front-leg"><path d="M46 124h28v44H46z"/></clipPath>
    <clipPath id="coat"><path d="M0 0h93v138H46v-3h-9v2h-21v13H0Z"/></clipPath>
  </defs>
  <g transform="translate({x} {y})">
    <g class="patrol">
      <ellipse cx="1" cy="{168*scale}" rx="{49*scale}" ry="11" opacity=".48" fill="#030405"/>
      <g class="facing">
        <g transform="scale({scale}) translate(-46 0)">
          <g class="rear" style="transform-origin:25px 130px"><use href="#walker" clip-path="url(#back-leg)"/></g>
          <g class="fore" style="transform-origin:56px 130px"><use href="#walker" clip-path="url(#front-leg)"/></g>
          <g class="breath">
            <use href="#walker" clip-path="url(#coat)"/>
            <circle class="flame" cx="86" cy="75" r="27" fill="url(#amber)"/>
          </g>
        </g>
      </g>
    </g>
  </g>"""


def hero(bathory, caudex, scene, person, mobile):
    if mobile:
        w, h = 660, 730
        title_x, title_y, title_size = 330, 160, 116
        x, y, image_w, image_h = -572, 136, 1232, 616
        character = (334, 488, 1.11)
        caption = caudex.outline("Systems engineering & applied AI", 330, 219, 29, "#e4ded1", True)
        veil = '<rect width="660" height="305" fill="url(#top)"/>'
        rule = 'M141 183H519m-194 0 5-5 5 5-5 5Z'
        word = 'hero-mobile.svg'
    else:
        w, h = 1200, 610
        title_x, title_y, title_size = 69, 274, 137
        x, y, image_w, image_h = 0, 0, 1200, 600
        character = (866, 310, 1.36)
        caption = caudex.outline("Systems engineering & applied AI", 72, 333, 30, "#e4ded1")
        veil = '<rect width="718" height="480" fill="url(#fade)"/>'
        rule = 'M73 298h437m-434 0 5-5 5 5-5 5Z'
        word = 'hero.svg'

    body = f"""
  <image x="{x}" y="{y}" width="{image_w}" height="{image_h}" href="{scene}"/>
  {veil}
  <g class="fog">
    <ellipse cx="{w*.82:.1f}" cy="{h*.78:.1f}" rx="{w*.44:.1f}" ry="61" fill="url(#fog)" opacity=".49"/>
    <ellipse cx="{w*.61:.1f}" cy="{h*.86:.1f}" rx="{w*.41:.1f}" ry="30" fill="url(#fog)" opacity=".37"/>
  </g>
  <g class="fog second"><ellipse cx="{w*.91:.1f}" cy="{h*.69:.1f}" rx="{w*.33:.1f}" ry="49" fill="url(#fog)" opacity=".38"/></g>
  <circle class="flame" cx="{x+image_w*.486:.1f}" cy="{y+image_h*.429:.1f}" r="32" fill="url(#amber)"/>
  <circle class="flame" cx="{x+image_w*.609:.1f}" cy="{y+image_h*.506:.1f}" r="24" fill="url(#amber)" style="animation-delay:-1.28s"/>
  {sprite(*character,person)}
  {motes(character[0], character[1]+124)}
  {bathory.outline("Aryanigma",title_x,title_y,title_size,"url(#metal)",mobile)}
  <path d="{rule}" fill="none" stroke="#938567" opacity=".94"/>
  {caption}
"""
    save(word,w,h,"Aryanigma. A hooded surveyor patrols the stone gate with a lit lantern.",body)


PROJECTS = [
    ("igniscore.svg","IgnisCore","SIMULATION / RESOURCE ALLOCATION","""
      <g fill="none" stroke="#8a8579" opacity=".76">
        <path d="M-127 43Q-22-15 128 35M-127 57Q-23-8 128 47M-127 71Q-25 5 128 59M-127 86Q-21 20 128 73M-127 101Q-25 38 128 86M-127 116Q-21 53 128 101"/>
      </g>
      <path class="traverse" d="m-128 104 40-16 28 7 34-31 53 10 42-25 47 7" fill="none" stroke="#e1c28c" stroke-width="2.4" stroke-dasharray="12 6 3 3"/>
      <circle class="mark" cx="117" cy="56" r="5.5" fill="#e1c28c"/>
    """),
    ("aegis.svg","Aegis-NU","BROWSER EXTENSION / STUDENT TOOLS","""
      <path d="M-130 30h260v85h-260zM-130 51h260M-87 51v64m43-64v64m43-64v64m43-64v64m43-64v64M-130 71h260m-260 20h260" stroke="#8d887e" stroke-opacity=".65" fill="none"/>
      <g fill="#c8bda5"><rect class="mark" x="-81" y="55" width="31" height="12"/><rect class="mark" x="-38" y="74" width="30" height="12" style="animation-delay:-1.2s"/><rect class="mark" x="47" y="74" width="33" height="31" style="animation-delay:-2.5s"/><rect class="mark" x="92" y="96" width="27" height="13" style="animation-delay:-3.1s"/></g>
    """),
    ("maps.svg","Maps Lead Scraper","DATA PIPELINE / SITE AUDITING","""
      <path d="M-126 34l40 36 63-27 43 37 57-38 46 15m-251 45 38-23 50 14 31-25 48 38 84-20m-196-52-13 35 42 49m56-72 7 32m61-36-15 29 17 33" fill="none" stroke="#818078"/>
      <g transform="translate(49 73)"><g class="dial" fill="none" stroke="#b5a48a"><circle r="40" stroke-dasharray="1 6"/><path d="M-41 0h11m60 0h11M0-41v11m0 60v11"/></g><circle class="mark" r="5.5" fill="#e1c28c"/></g>
    """),
]


def project_boards(caudex):
    for name, title, label, art in PROJECTS:
        w, h = 1000, 150
        body = f"""
  <rect width="{w}" height="{h}" fill="url(#hairline)"/>
  {fine_scratches(w,h)}
  <path d="M50 40h555m-555 76h555M654 29v92" stroke="#7c7568" opacity=".71"/>
  <path class="traverse" d="M657 120h287" stroke="#aaa08d" stroke-dasharray="4 12 3 13" opacity=".55"/>
  <text x="53" y="65" class="mono" font-size="17" letter-spacing="2.3" fill="#c2b7a0">{label}</text>
  {caudex.outline(title, 50, 107, 48, "url(#metal)")}
  <g transform="translate(803)">{art}</g>
"""
        save(name,w,h,title,body)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--bathory",type=Path,required=True)
    parser.add_argument("--caudex",type=Path,required=True)
    args = parser.parse_args()
    bathory, caudex = Lettering(args.bathory), Lettering(args.caudex)
    scene = embed(ASSETS/"artwork"/"gate.jpg", "jpeg")
    person = embed(ASSETS/"artwork"/"surveyor.png", "png")
    hero(bathory,caudex,scene,person,False)
    hero(bathory,caudex,scene,person,True)
    project_boards(caudex)


if __name__ == "__main__":
    main()
