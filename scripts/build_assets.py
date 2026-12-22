"""Genera los SVG del perfil (assets/).

Uso:  python scripts/build_assets.py
Estilo: plano técnico. Negro, línea blanca fina, rojo como único acento,
retícula de papel milimétrico, marcas de corte y dibujos isométricos.
build_langs.py reutiliza svg(), text(), icon() y write().
"""
import math
import re
from pathlib import Path
from xml.sax.saxutils import escape as esc

OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)
ICONS = Path(__file__).resolve().parent / "icons"  # Simple Icons (CC0), viewBox 24×24

BLACK = "#0a0a0a"
PANEL = "#101010"
LINE = "#242424"
LINE2 = "#3a3a3a"
WHITE = "#f5f5f5"
GRAY = "#8c8c8c"
DIM = "#5c5c5c"
RED = "#e3262e"
REDF = "#2a0b0d"

SANS = "'Segoe UI','Helvetica Neue',Helvetica,Arial,sans-serif"
MONO = "'JetBrains Mono','Cascadia Code','SF Mono',Consolas,'Liberation Mono',monospace"
_n = [0]


def uid(p):
    _n[0] += 1
    return f"{p}{_n[0]}"


def svg(w, h, body, title, rx=10, grid=True):
    """Lámina: fondo negro, retícula tenue y marcas de corte en las esquinas."""
    g = uid("g")
    defs = (
        f'<defs><pattern id="{g}" width="24" height="24" patternUnits="userSpaceOnUse">'
        f'<path d="M24 0H0V24" fill="none" stroke="#161616" stroke-width="1"/></pattern></defs>'
    )
    marks = ""
    for x, y, sx, sy in [(14, 14, 1, 1), (w - 14, 14, -1, 1), (14, h - 14, 1, -1), (w - 14, h - 14, -1, -1)]:
        marks += f'<path d="M{x},{y + sy * 12} V{y} H{x + sx * 12}" fill="none" stroke="{LINE2}" stroke-width="1"/>'
    bg = f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}" fill="url(#{g})"/>' if grid else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{esc(title)}"><title>{esc(title)}</title>{defs}'
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="{BLACK}" stroke="{LINE}"/>'
        f"{bg}{marks}{body}</svg>\n"
    )


def write(name, content):
    (OUT / name).write_text(content, encoding="utf-8")
    print(f"  assets/{name}  ({len(content) / 1024:.1f} KB)")


def text(x, y, s, size=14, fill=WHITE, mono=False, weight=400, anchor="start", spacing=0, extra=""):
    fam = MONO if mono else SANS
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    return (
        f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}"{ls}{extra}>{esc(s)}</text>'
    )


def icon(slug, x, y, size, fill):
    """Logo de Simple Icons incrustado como <path> (los SVG en <img> no cargan recursos externos)."""
    f = ICONS / f"{slug}.svg" if slug else None
    if not f or not f.exists():
        return f'<rect x="{x + size * .28:.1f}" y="{y + size * .28:.1f}" width="{size * .44:.1f}" height="{size * .44:.1f}" fill="none" stroke="{fill}"/>'
    d = re.search(r' d="([^"]+)"', f.read_text(encoding="utf-8")).group(1)
    return f'<path transform="translate({x:.1f} {y:.1f}) scale({size / 24:.4f})" d="{d}" fill="{fill}"/>'


def mover(path_id, dur, r=3, fill=RED, begin=0):
    return (
        f'<circle r="{r}" fill="{fill}"><animateMotion dur="{dur}s" begin="{begin}s" repeatCount="indefinite">'
        f'<mpath href="#{path_id}"/></animateMotion></circle>'
    )


def blink(dur=2, lo=.25):
    return f'<animate attributeName="opacity" values="1;{lo};1" dur="{dur}s" repeatCount="indefinite"/>'


def seccion(x, y, num, nombre, w=None):
    """Rótulo de lámina: número rojo, nombre y una línea que corre hasta el borde."""
    b = text(x, y, num, 12, RED, mono=True, weight=700, spacing=1.5)
    b += text(x + 30, y, nombre, 12, WHITE, mono=True, weight=600, spacing=2.5)
    if w:
        b += f'<line x1="{x + 40 + len(nombre) * 9.6:.0f}" y1="{y - 4}" x2="{w}" y2="{y - 4}" stroke="{LINE}"/>'
    return b


def chip(x, y, s, fg=WHITE, bg=PANEL, line=LINE2, dot=None):
    w = len(s) * 7.6 + (34 if dot else 22)
    b = f'<rect x="{x}" y="{y}" width="{w:.0f}" height="24" rx="3" fill="{bg}" stroke="{line}"/>'
    if dot:
        b += f'<circle cx="{x + 13}" cy="{y + 12}" r="3.5" fill="{dot}">{blink()}</circle>'
    b += text(x + (24 if dot else 11), y + 16.5, s, 11.5, fg, mono=True, spacing=.5)
    return b, w


# ── Torno en vista frontal ───────────────────────────────────────────────
CUERPO = "#121212"


def r_(x, y, w, h, stroke=WHITE, fill=CUERPO, rx=2, sw=1.2, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{extra}/>'


def ondas(x, y, n=3, color=RED):
    out = ""
    for i in range(n):
        r0 = 9 + i * 8
        out += (
            f'<path d="M{x - r0 * .7:.1f},{y - r0 * .7:.1f} A{r0},{r0} 0 0 1 {x + r0 * .7:.1f},{y - r0 * .7:.1f}" '
            f'fill="none" stroke="{color}" stroke-width="1.4" stroke-linecap="round" opacity="0">'
            f'<animate attributeName="opacity" values="0;1;0" dur="2.4s" begin="{i * .4}s" repeatCount="indefinite"/></path>'
        )
    return out


def globo(n, bx, by, ax, ay):
    """Globo numerado de plano con su línea guía."""
    return (
        f'<line x1="{bx}" y1="{by}" x2="{ax}" y2="{ay}" stroke="{GRAY}" stroke-width=".8"/>'
        f'<circle cx="{ax}" cy="{ay}" r="2" fill="{RED}"/>'
        f'<circle cx="{bx}" cy="{by}" r="9" fill="{BLACK}" stroke="{RED}" stroke-width="1.2"/>'
        + text(bx, by + 3.6, str(n), 10, WHITE, mono=True, weight=700, anchor="middle")
    )


def torno(detalle=True):
    """Torno paralelo visto de frente, coordenadas locales: piso en y=362, x de 0 a 420."""
    b = []
    # piso con achurado
    b.append(f'<line x1="-14" y1="362" x2="436" y2="362" stroke="{GRAY}" stroke-width="1"/>')
    b.append("".join(f'<line x1="{x}" y1="363" x2="{x - 7}" y2="371" stroke="{LINE2}"/>' for x in range(-6, 440, 11)))
    # gabinetes
    for x0, w in [(20, 100), (340, 80)]:
        b.append(r_(x0, 262, w, 100))
        b.append(r_(x0 + 9, 271, w - 18, 82, stroke=LINE2, fill="none", rx=1, sw=1))
        b.append(f'<circle cx="{x0 + w - 18}" cy="312" r="2" fill="{GRAY}"/>')
    # motor oculto (línea discontinua)
    b.append(f'<circle cx="62" cy="314" r="22" fill="none" stroke="{GRAY}" stroke-dasharray="4 3"/>')
    b.append(f'<circle cx="62" cy="314" r="5" fill="none" stroke="{GRAY}" stroke-dasharray="2 2"/>')
    # charola de viruta y bancada
    b.append(r_(10, 250, 420, 12, rx=1))
    b.append(r_(30, 214, 390, 36, rx=1))
    b.append(f'<line x1="30" y1="221" x2="420" y2="221" stroke="{LINE2}"/>')
    b.append(f'<line x1="120" y1="243" x2="414" y2="243" stroke="{GRAY}" stroke-width="2.2" stroke-dasharray="1.5 1.5"/>')
    # caja de avances
    b.append(r_(36, 223, 82, 24, stroke=GRAY, rx=1, sw=1))
    for x in (52, 72, 92):
        b.append(f'<circle cx="{x}" cy="235" r="4" fill="none" stroke="{GRAY}"/>')
    # cabezal
    b.append(r_(30, 120, 120, 94, rx=4))
    b.append(f'<line x1="34" y1="130" x2="146" y2="130" stroke="{LINE2}"/>')
    for x, d in ((52, -1), (78, 1)):
        b.append(f'<circle cx="{x}" cy="184" r="6" fill="{BLACK}" stroke="{GRAY}"/>'
                 f'<line x1="{x}" y1="184" x2="{x + d * 9}" y2="166" stroke="{GRAY}" stroke-width="2" stroke-linecap="round"/>'
                 f'<circle cx="{x + d * 9}" cy="165" r="2.6" fill="{GRAY}"/>')
    b.append(r_(150, 156, 6, 32, rx=1))
    # plato con mordazas
    b.append(r_(156, 138, 24, 68, rx=3))
    b.append(f'<line x1="168" y1="140" x2="168" y2="204" stroke="{LINE2}"/>')
    b.append(r_(180, 148, 8, 10, rx=1) + r_(180, 186, 8, 10, rx=1))
    # pieza: tramo sin cortar y tramo ya cilindrado
    b.append(f'<path d="M188,162 H252 V165 H322 V179 H252 V182 H188 Z" fill="#1b1b1b" stroke="{WHITE}" stroke-width="1.2" stroke-linejoin="round"/>')
    b.append(f'<line x1="140" y1="172" x2="412" y2="172" stroke="{DIM}" stroke-dasharray="12 3 2 3"/>')
    # contrapunto
    b.append(f'<path d="M340,214 V158 Q340,146 352,146 H384 Q396,146 396,158 V214" fill="{CUERPO}" stroke="{WHITE}" stroke-width="1.2"/>')
    b.append(r_(334, 204, 68, 10, rx=1))
    b.append(r_(326, 166, 14, 12, rx=1))
    b.append(f'<path d="M326,166 L318,172 L326,178" fill="{CUERPO}" stroke="{WHITE}" stroke-width="1.2" stroke-linejoin="round"/>')
    b.append(f'<line x1="396" y1="172" x2="402" y2="172" stroke="{WHITE}" stroke-width="1.2"/>' + r_(402, 150, 5, 44, rx=1))
    b.append(f'<line x1="368" y1="146" x2="376" y2="134" stroke="{GRAY}" stroke-width="2" stroke-linecap="round"/>')
    # carro: delantal, volante, carro transversal y torreta
    b.append(r_(220, 204, 80, 10, rx=1))
    b.append(r_(215, 214, 90, 54, rx=2))
    b.append(f'<circle cx="240" cy="241" r="15" fill="{BLACK}" stroke="{WHITE}" stroke-width="1.2"/>'
             f'<circle cx="240" cy="241" r="3" fill="none" stroke="{WHITE}"/>')
    for ang in (90, 210, 330):
        import math as _m
        x2, y2 = 240 + 14 * _m.cos(_m.radians(ang)), 241 - 14 * _m.sin(_m.radians(ang))
        b.append(f'<line x1="240" y1="241" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{WHITE}"/>')
    b.append(f'<circle cx="228" cy="252" r="2.4" fill="{WHITE}"/>')
    b.append(f'<line x1="284" y1="236" x2="292" y2="224" stroke="{GRAY}" stroke-width="2" stroke-linecap="round"/>')
    b.append(r_(230, 196, 60, 8, rx=1))
    b.append(r_(240, 185, 22, 11, rx=1))
    b.append(f'<path d="M247,185 V181 H254 L252.5,179.5" fill="none" stroke="{WHITE}" stroke-width="1.2"/>')
    b.append(f'<circle cx="252" cy="180" r="2.4" fill="{RED}">{blink(.5, .1)}</circle>')
    # conexión eléctrica que baja al piso
    b.append(f'<path d="M20,296 H2 V362" fill="none" stroke="{GRAY}" stroke-width="2"/>')
    # sensores (rojo)
    b.append(f'<rect x="-4" y="320" width="12" height="14" rx="3" fill="{REDF}" stroke="{RED}" stroke-width="1.2"/>')  # 2 corriente
    b.append(f'<rect x="128" y="113" width="12" height="7" rx="1" fill="{REDF}" stroke="{RED}" stroke-width="1.2"/>')  # 3 vibración
    b.append(f'<circle cx="80" cy="298" r="3.2" fill="{RED}"/>')  # 4 temperatura del motor
    # nodo en el frente del cabezal
    b.append(r_(96, 136, 46, 26, stroke=RED, fill=REDF, rx=3))
    b.append(r_(102, 142, 22, 12, stroke=RED, fill="none", rx=1, sw=1))
    b.append(f'<circle cx="133" cy="148" r="2.6" fill="{RED}">{blink(1.2)}</circle>')
    if detalle:
        b.append(ondas(119, 134))
        b.append(globo(1, 70, 98, 100, 138))
        b.append(globo(2, -20, 296, -4, 322))
        b.append(globo(3, 168, 98, 136, 114))
        b.append(globo(4, 160, 312, 82, 300))
    return "".join(b)


def lista_partes(x, y, w):
    """Cuadro de partes del plano, con el estado de la máquina arriba."""
    filas = [("Nodo ESP32", "cabezal"), ("Corriente", "SCT-013"), ("Vibración", "ADXL345"), ("Temperatura", "DS18B20")]
    h = 34 + len(filas) * 20 + 6
    b = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{BLACK}" stroke="{LINE2}"/>']
    b.append(text(x + 12, y + 21, "TORNO 03", 10.5, GRAY, mono=True, spacing=1.2))
    b.append(f'<circle cx="{x + w - 82}" cy="{y + 17}" r="3.5" fill="{RED}">{blink()}</circle>')
    b.append(text(x + w - 12, y + 21, "CORTANDO", 10.5, WHITE, mono=True, weight=700, anchor="end", spacing=1.2))
    b.append(f'<line x1="{x}" y1="{y + 32}" x2="{x + w}" y2="{y + 32}" stroke="{LINE2}"/>')
    for i, (t, s) in enumerate(filas):
        yy = y + 50 + i * 20
        b.append(text(x + 12, yy, str(i + 1), 10.5, RED, mono=True, weight=700))
        b.append(text(x + 28, yy, t, 12, WHITE))
        b.append(text(x + w - 12, yy, s, 10.5, GRAY, mono=True, anchor="end"))
    return "".join(b)


# ── Hero ─────────────────────────────────────────────────────────────────
def hero():
    W, H = 1200, 440
    b = []
    b.append(text(64, 88, "FULL STACK  ·  IOT  ·  FIRMWARE  ·  GEMELOS DIGITALES", 12.5, RED, mono=True, spacing=2))
    b.append(text(60, 166, "Juan Carlos", 68, WHITE, weight=700, spacing=-1.8))
    b.append(
        f'<text x="60" y="240" font-family="{SANS}" font-size="68" font-weight="700" letter-spacing="-1.8" fill="{WHITE}">'
        f'Govea Magaña<tspan fill="{RED}">.</tspan></text>'
    )
    b.append(text(64, 284, "Ing. en Sistemas Computacionales · TecNM campus La Piedad", 17, GRAY))
    b.append(text(64, 310, "Construyo sistemas completos: de la placa y el firmware al gemelo digital.", 15, DIM))
    c, w = chip(64, 336, "3er lugar nacional · InnovaTecNM 2026", WHITE, REDF, RED, RED)
    b.append(c)
    c, _ = chip(64 + w + 10, 336, "Nuevo: monitoreo industrial", GRAY)
    b.append(c)

    # torno en vista frontal con sus sensores
    b.append(f'<g transform="translate(752 49) scale(.86)">{torno()}</g>')
    b.append(lista_partes(978, 38, 172))

    b.append(f'<line x1="60" y1="392" x2="1140" y2="392" stroke="{LINE}"/>')
    b.append(text(64, 418, "La Piedad, Michoacán — México", 12, DIM, mono=True))
    b.append(text(1140, 418, "nexaqua.com.mx   polenshoes.com   ressly.com.mx", 12, DIM, mono=True, anchor="end"))
    write("hero.svg", svg(W, H, "".join(b), "Juan Carlos Govea Magaña — Full Stack, IoT, Firmware y gemelos digitales"))


# ── Logro ────────────────────────────────────────────────────────────────
def logro():
    W, H = 1200, 340
    b = [seccion(40, 52, "01", "LOGRO", 1160)]
    # medalla
    mx, my = 170, 190
    b.append(f'<path d="M{mx - 46},{my + 40} L{mx - 70},{my + 122} L{mx - 44},{my + 108} L{mx - 30},{my + 132} L{mx - 10},{my + 62}" fill="{REDF}" stroke="{RED}" stroke-width="1.5" stroke-linejoin="round"/>')
    b.append(f'<path d="M{mx + 46},{my + 40} L{mx + 70},{my + 122} L{mx + 44},{my + 108} L{mx + 30},{my + 132} L{mx + 10},{my + 62}" fill="{REDF}" stroke="{RED}" stroke-width="1.5" stroke-linejoin="round"/>')
    b.append(f'<circle cx="{mx}" cy="{my}" r="74" fill="{PANEL}" stroke="{WHITE}" stroke-width="1.5"/>')
    b.append(f'<circle cx="{mx}" cy="{my}" r="62" fill="none" stroke="{LINE2}" stroke-dasharray="2 5"/>')
    b.append(f'<circle cx="{mx}" cy="{my}" r="74" fill="none" stroke="{RED}" stroke-width="3" stroke-dasharray="70 395" stroke-linecap="round">'
             f'<animateTransform attributeName="transform" type="rotate" from="0 {mx} {my}" to="360 {mx} {my}" dur="9s" repeatCount="indefinite"/></circle>')
    b.append(f'<text x="{mx}" y="{my + 22}" font-family="{SANS}" font-size="64" font-weight="700" fill="{WHITE}" text-anchor="middle" letter-spacing="-2">3<tspan font-size="30" dy="-26" fill="{RED}">er</tspan></text>')
    b.append(text(mx, my + 46, "LUGAR NACIONAL", 10, GRAY, mono=True, anchor="middle", spacing=2))

    b.append(text(310, 128, "Tercer lugar nacional", 44, WHITE, weight=700, spacing=-1.2))
    b.append(f'<text x="312" y="166" font-family="{SANS}" font-size="18" fill="{GRAY}">con <tspan fill="{WHITE}" font-weight="600">NexAquA</tspan> en InnovaTecNM 2026, la cumbre de innovación del Tecnológico Nacional de México.</text>')
    b.append(text(312, 192, "Equipo de cinco estudiantes del TecNM campus La Piedad. Yo dirigí el desarrollo técnico de punta a punta.", 14, DIM))

    # recorrido del certamen
    y = 262
    etapas = [(330, "ETAPA LOCAL", "pase a regional"), (725, "ETAPA REGIONAL", "septiembre 2026"), (1120, "ETAPA NACIONAL", "3er lugar")]
    b.append(f'<line x1="330" y1="{y}" x2="1120" y2="{y}" stroke="{LINE2}" stroke-width="1.5"/>')
    b.append(f'<path id="rec" d="M330,{y} H1120" fill="none" stroke="{RED}" stroke-width="2" stroke-dasharray="790" stroke-dashoffset="790">'
             f'<animate attributeName="stroke-dashoffset" values="790;0;0" keyTimes="0;.45;1" dur="6s" repeatCount="indefinite"/></path>')
    for i, (x, t, s) in enumerate(etapas):
        fin = i == 2
        r = 9 if fin else 6
        b.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{RED if fin else BLACK}" stroke="{RED}" stroke-width="1.5"/>')
        if fin:
            b.append(f'<circle cx="{x}" cy="{y}" r="9" fill="none" stroke="{RED}"><animate attributeName="r" values="9;20" dur="2s" repeatCount="indefinite"/>'
                     f'<animate attributeName="opacity" values="1;0" dur="2s" repeatCount="indefinite"/></circle>')
        anc = "end" if fin else "middle" if i else "start"
        b.append(text(x, y + 34, t, 11.5, WHITE, mono=True, weight=600, anchor=anc, spacing=1.5))
        b.append(text(x, y + 52, s, 12, RED if fin else DIM, mono=True, anchor=anc))
    write("logro.svg", svg(W, H, "".join(b), "Tercer lugar nacional en InnovaTecNM 2026 con NexAquA"))


# ── Ahora: monitoreo industrial ──────────────────────────────────────────────
def ahora():
    W, H = 1200, 470
    b = [seccion(40, 52, "02", "AHORA", 1160)]
    c, _ = chip(1160 - 152, 34, "EN DESARROLLO", WHITE, PANEL, LINE2, RED)
    b.append(c)
    b.append(text(40, 112, "Monitoreo de tornos y fresadoras convencionales", 34, WHITE, weight=700, spacing=-.8))
    b.append(text(42, 144, "Máquinas sin cómputo que ahora dicen cuándo cortan, cuándo esperan y cuándo están paradas.", 15, GRAY))

    # máquinas
    b.append(f'<g transform="translate(46 178) scale(.58)">{torno(False)}</g>')
    b.append(text(40, 410, "nodo instalado en un torno paralelo", 11.5, DIM, mono=True))

    cajas = [
        ("nodo", 330, "Nodo ESP32", ["corriente · vibración", "temperatura · husillo"]),
        ("gw", 560, "Gateway Raspberry Pi 5", ["funciona sin internet", "InfluxDB · Redis"]),
        ("cc", 790, "Centro de control", ["gemelo digital 3D", "OEE por máquina y turno"]),
    ]
    y0, bw, bh = 210, 200, 88
    for i, (k, x, t, sub) in enumerate(cajas):
        rojo = k == "nodo"
        b.append(f'<rect x="{x}" y="{y0}" width="{bw}" height="{bh}" rx="4" fill="{REDF if rojo else PANEL}" stroke="{RED if rojo else LINE2}"/>')
        b.append(text(x + 18, y0 + 30, t, 16, WHITE, weight=600))
        for j, s in enumerate(sub):
            b.append(text(x + 18, y0 + 54 + j * 18, s, 11.5, GRAY, mono=True))
    paths = [f"M300,{y0 + bh / 2} H330", f"M530,{y0 + bh / 2} H560", f"M760,{y0 + bh / 2} H790"]
    for i, d in enumerate(paths):
        b.append(f'<path id="a{i}" d="{d}" fill="none" stroke="{LINE2}" stroke-width="1.2"/>')
        b.append(mover(f"a{i}", 1.4, r=2.6, fill=RED if i == 0 else WHITE, begin=-i * .5))
    # app de operador y trazabilidad
    for i, (t, s) in enumerate([("App para operadores", "estado de cada equipo"), ("Trazabilidad por lote", "QR y NFC en cada bandeja")]):
        x = 560 + i * 230
        b.append(f'<rect x="{x}" y="352" width="200" height="56" rx="4" fill="{PANEL}" stroke="{LINE2}"/>')
        b.append(text(x + 18, 376, t, 14, WHITE, weight=600))
        b.append(text(x + 18, 395, s, 11, GRAY, mono=True))
        b.append(f'<path d="M{660 if i == 0 else 890},{y0 + bh} V352" fill="none" stroke="{LINE2}" stroke-dasharray="3 4"/>')

    # medidor OEE
    gx, gy, R = 1094, 262, 58
    def arco(f0, f1, r):
        a0, a1 = math.pi * (1 + f0), math.pi * (1 + f1)
        return f"M{gx + r * math.cos(a0):.1f},{gy + r * math.sin(a0):.1f} A{r},{r} 0 0 1 {gx + r * math.cos(a1):.1f},{gy + r * math.sin(a1):.1f}"
    b.append(f'<path d="{arco(0, 1, R)}" fill="none" stroke="{LINE2}" stroke-width="10" stroke-linecap="butt"/>')
    b.append(f'<path d="{arco(0, .68, R)}" fill="none" stroke="{RED}" stroke-width="10" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100">'
             f'<animate attributeName="stroke-dashoffset" values="100;0;0" keyTimes="0;.3;1" dur="5s" repeatCount="indefinite"/></path>')
    m = math.pi * (1 + .65)
    b.append(f'<line x1="{gx + (R - 9) * math.cos(m):.1f}" y1="{gy + (R - 9) * math.sin(m):.1f}" x2="{gx + (R + 9) * math.cos(m):.1f}" y2="{gy + (R + 9) * math.sin(m):.1f}" stroke="{WHITE}" stroke-width="2"/>')
    b.append(text(gx, gy - 6, "68 %", 26, WHITE, weight=700, anchor="middle", spacing=-.5))
    b.append(text(gx, gy + 16, "OEE DEL TURNO", 10, GRAY, mono=True, anchor="middle", spacing=1.2))
    # estados del turno
    est = [("cortando", 3, RED), ("en vacío", 1, WHITE), ("en servicio", 1, GRAY), ("parada", 1, "#6e1418")]
    yy = 316
    for i, (n, k, col) in enumerate(est):
        b.append(f'<rect x="1040" y="{yy + i * 19}" width="8" height="8" fill="{col}"/>')
        b.append(text(1056, yy + 8 + i * 19, f"{k} {n}", 11, GRAY, mono=True))

    b.append(f'<line x1="40" y1="428" x2="1160" y2="428" stroke="{LINE}"/>')
    b.append(text(1160, 450, "Vite · Three.js · ESP32 · Raspberry Pi 5 · MQTT", 11.5, DIM, mono=True, anchor="end"))
    write("ahora.svg", svg(W, H, "".join(b), "Monitoreo de tornos y fresadoras con gemelo digital"))


# ── NexAquA ──────────────────────────────────────────────────────────────
def nexaqua():
    W, H = 1200, 520
    b = [seccion(40, 52, "03", "NEXAQUA", 1160)]
    b.append(text(40, 110, "Agua bajo control,", 34, WHITE, weight=700, spacing=-.8))
    b.append(f'<text x="40" y="150" font-family="{SANS}" font-size="34" font-weight="700" letter-spacing="-.8" fill="{WHITE}">aunque se caiga internet<tspan fill="{RED}">.</tspan></text>')
    for i, s in enumerate(["Sistema IoT de monitoreo hídrico para MiPyMEs", "agroindustriales. Si un nodo detecta una fuga, la",
                           "Defensa Activa cierra la válvula en 1 a 2 segundos", "sin esperar a la nube."]):
        b.append(text(42, 192 + i * 23, s, 15, GRAY))
    datos = [("3er", "lugar nacional"), ("8", "repositorios"), ("1–2 s", "cierre local")]
    for i, (v, s) in enumerate(datos):
        x = 42 + i * 140
        if i:
            b.append(f'<line x1="{x - 18}" y1="310" x2="{x - 18}" y2="356" stroke="{LINE}"/>')
        b.append(text(x, 338, v, 28, RED if i == 0 else WHITE, weight=700, spacing=-.5))
        b.append(text(x, 358, s, 11, GRAY, mono=True))
    c, _ = chip(42, 400, "nexaqua.com.mx · en producción", WHITE, PANEL, LINE2, RED)
    b.append(c)

    # órbita
    cx, cy, R, RX = 850, 292, 176, 262
    b.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{RX}" ry="{R}" fill="none" stroke="{LINE2}" stroke-dasharray="2 6"/>')
    b.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{RX - 96}" ry="{R - 66}" fill="none" stroke="#1d1d1d"/>')
    sats = [("Sensores", "válvulas en campo"), ("Nodos ESP32", "ESP-NOW · TFT"), ("API REST", "Node · Supabase"), ("Alertas", "push · correo"),
            ("App Android", "Java · Firebase"), ("Dashboard", "React · Recharts"), ("ARIA", "voz local"), ("HMI Raspberry Pi", "táctil")]
    pos = []
    for i, (t, s) in enumerate(sats):
        a = -math.pi / 2 - math.pi / 8 + i * math.tau / 8
        x, y = cx + RX * math.cos(a), cy + R * math.sin(a)
        pos.append((x, y))
        b.append(f'<path id="o{i}" d="M{cx},{cy} L{x:.1f},{y:.1f}" fill="none" stroke="#1f1f1f"/>')
        b.append(mover(f"o{i}", 2.2, r=2.2, fill=WHITE, begin=-i * .27))
    # defensa activa: sensores ↔ nodos por fuera de la nube
    (x0, y0), (x1, y1) = pos[0], pos[1]
    b.append(f'<path id="def" d="M{x0:.1f},{y0:.1f} A{RX},{R} 0 0 1 {x1:.1f},{y1:.1f}" fill="none" stroke="{RED}" stroke-width="2.5"/>')
    b.append(mover("def", 1.1, r=3.5))
    mx = cx
    b.append(text(mx, cy - R - 34, "DEFENSA ACTIVA · LAZO LOCAL", 10.5, RED, mono=True, anchor="middle", spacing=1.2))
    for i, ((t, s), (x, y)) in enumerate(zip(sats, pos)):
        w = max(len(t) * 8.4, len(s) * 6.8) + 26
        rojo = i in (0, 1)
        bx = x - w / 2
        b.append(f'<rect x="{bx:.1f}" y="{y - 22:.1f}" width="{w:.0f}" height="44" rx="4" fill="{REDF if rojo else PANEL}" stroke="{RED if rojo else LINE2}"/>')
        b.append(text(bx + 13, y - 3, t, 13.5, WHITE, weight=600))
        b.append(text(bx + 13, y + 13, s, 10.5, GRAY, mono=True))
    b.append(f'<circle cx="{cx}" cy="{cy}" r="52" fill="{PANEL}" stroke="{WHITE}" stroke-width="1.3"/>')
    b.append(icon("mqtt", cx - 11, cy - 30, 22, WHITE))
    b.append(text(cx, cy + 12, "Broker MQTT", 13, WHITE, weight=600, anchor="middle"))
    b.append(text(cx, cy + 28, "TLS", 10.5, GRAY, mono=True, anchor="middle"))
    write("nexaqua.svg", svg(W, H, "".join(b), "NexAquA: monitoreo hídrico con Defensa Activa, tercer lugar nacional InnovaTecNM 2026"))


# ── Tarjetas de proyectos entregados ─────────────────────────────────────
FLOWER = "".join(
    f'<ellipse cx="0" cy="-13" rx="6.5" ry="13" transform="rotate({a})" fill="none" stroke="{WHITE}" stroke-width="1.4"/>'
    for a in range(0, 360, 60)
) + f'<circle r="5" fill="{RED}"/>'

HOUSE = (
    f'<path d="M-22,0 L0,-20 L22,0" fill="none" stroke="{WHITE}" stroke-width="1.5" stroke-linejoin="round"/>'
    f'<path d="M-16,-5 V20 H16 V-5" fill="none" stroke="{WHITE}" stroke-width="1.5" stroke-linejoin="round"/>'
    f'<rect x="-5" y="6" width="10" height="14" fill="{RED}"/>'
)


def card(name, num, kicker, title, lines, specs, url, dibujo):
    W, H = 590, 468
    b = [text(32, 50, f"FICHA {num}", 11, RED, mono=True, weight=700, spacing=2), text(W - 32, 50, kicker, 11, GRAY, mono=True, anchor="end", spacing=1.5)]
    b.append(f'<line x1="32" y1="64" x2="{W - 32}" y2="64" stroke="{LINE}"/>')
    b.append(f'<rect x="{W - 118}" y="86" width="86" height="86" rx="4" fill="{PANEL}" stroke="{LINE2}"/><g transform="translate({W - 75} 129)">{dibujo}</g>')
    b.append(text(30, 122, title, 46, WHITE, weight=700, spacing=-1.2))
    y = 156
    for ln in lines:
        b.append(text(32, y, ln, 14.5, GRAY))
        y += 22
    y = max(y + 14, 238)
    for k, v in specs:
        b.append(f'<line x1="32" y1="{y}" x2="{W - 32}" y2="{y}" stroke="{LINE}"/>')
        b.append(text(32, y + 26, k, 11, DIM, mono=True, spacing=1))
        b.append(text(170, y + 26, v, 13.5, WHITE))
        y += 38
    b.append(f'<line x1="32" y1="{y}" x2="{W - 32}" y2="{y}" stroke="{LINE}"/>')
    b.append(f'<rect x="32" y="{H - 44}" width="7" height="7" fill="{GRAY}"/>')
    b.append(text(48, H - 37, "proyecto finalizado", 12, GRAY, mono=True))
    b.append(text(W - 32, H - 37, f"{url} →", 12.5, WHITE, mono=True, anchor="end"))
    write(name, svg(W, H, "".join(b), f"{title}: {kicker.lower()}"))


def cards():
    card("card-polen.svg", "01", "ECOMMERCE · GUATEMALA", "Polen",
         ["Tienda de sneakers y panel de administración", "para un cliente: catálogo, checkout con", "comprobante, envíos y devoluciones."],
         [("FACTURACIÓN", "FEL del SAT de Guatemala"), ("APLICACIONES", "tienda, administración y API"), ("CALIDAD", "CI en cada push"),
          ("STACK", "Next.js 15 · Prisma · PostgreSQL")], "polenshoes.com", FLOWER)
    card("card-ressly.svg", "02", "GESTIÓN RESIDENCIAL", "Ressly",
         ["Plataforma para condominios y fraccionamientos:", "accesos, pagos y comunicación entre", "administración, vecinos y guardias."],
         [("ALCANCE", "5 repositorios · 2 apps Android"), ("ROLES", "administración, vecinos y guardias"), ("DESPLIEGUE", "Vercel"),
          ("STACK", "React · Node.js · PostgreSQL · Java")], "ressly.com.mx", HOUSE)


# ── Stack ────────────────────────────────────────────────────────────────
def stack():
    cols = [
        ("Hardware", [("KiCad", "kicad"), ("Blender", "blender"), ("sensores", None), ("válvulas", None)]),
        ("Firmware", [("ESP32", "espressif"), ("C / C++", "cplusplus"), ("FreeRTOS", None), ("LVGL", None), ("Arduino", "arduino"), ("Raspberry Pi", "raspberrypi")]),
        ("Comunicación", [("MQTT / TLS", "mqtt"), ("Mosquitto", "eclipsemosquitto"), ("HiveMQ", "hivemq"), ("ESP-NOW", "espressif"), ("REST", None)]),
        ("Backend", [("Node.js", "nodedotjs"), ("Express", "express"), ("PostgreSQL", "postgresql"), ("Prisma", "prisma"), ("Supabase", "supabase"), ("Firebase", "firebase"), ("Zod", "zod")]),
        ("Interfaces", [("React", "react"), ("Next.js", "nextdotjs"), ("TypeScript", "typescript"), ("Three.js", "threedotjs"), ("Tailwind", "tailwindcss"), ("shadcn/ui", "shadcnui"), ("Android", "android")]),
        ("Despliegue", [("Vercel", "vercel"), ("Render", "render"), ("Turborepo", "turborepo"), ("pnpm", "pnpm"), ("Actions", "githubactions"), ("Vitest", "vitest"), ("Cloudinary", "cloudinary")]),
        ("IA y voz", [("Ollama", "ollama"), ("Whisper", "openai"), ("Llama · Groq", "meta"), ("DeepSeek", None), ("Kokoro", None), ("XTTS v2", None), ("MediaPipe", "mediapipe")]),
    ]
    W, top, RH = 1200, 104, 34
    n = max(len(c[1]) for c in cols)
    H = top + 44 + n * RH + 40
    cw = (W - 80) / len(cols)
    b = [seccion(40, 52, "05", "STACK", 1160), text(1160, 78, "del circuito a la pantalla", 12, DIM, mono=True, anchor="end")]
    yb = top + 26
    b.append(f'<path id="bus" d="M40,{yb} H1160" fill="none" stroke="{LINE2}"/>')
    b.append(mover("bus", 7, r=3))
    for i, (nombre, items) in enumerate(cols):
        x = 40 + i * cw
        b.append(f'<rect x="{x + cw / 2 - 4:.1f}" y="{yb - 4}" width="8" height="8" fill="{BLACK}" stroke="{RED if i == 0 else GRAY}"/>')
        b.append(text(x + 6, top, nombre, 14, WHITE, weight=600))
        if i:
            b.append(f'<line x1="{x:.1f}" y1="{yb + 18}" x2="{x:.1f}" y2="{H - 34}" stroke="#1b1b1b"/>')
        for j, (label, slug) in enumerate(items):
            y = yb + 30 + j * RH
            b.append(icon(slug, x + 8, y, 15, GRAY))
            b.append(text(x + 31, y + 12, label, 12.5, GRAY))
    write("stack.svg", svg(W, H, "".join(b), "Stack técnico, del circuito a la pantalla"))


if __name__ == "__main__":
    hero()
    logro()
    ahora()
    nexaqua()
    cards()
    stack()
