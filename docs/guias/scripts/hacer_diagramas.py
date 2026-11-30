#!/usr/bin/env python3
"""Genera los tres diagramas de arquitectura (SVG) con el estilo del skin diagram-design del proyecto."""
import pathlib, sys

OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)

PAPER, INK, MUTED, SOFT = "#ffffff", "#202b37", "#5d6b78", "#72808d"
ACCENT, TINT, LINK = "#0759a8", "#eaf3fc", "#0c7f72"
SANS = "Geist, system-ui, -apple-system, 'Segoe UI', sans-serif"
MONO = "'Geist Mono', ui-monospace, 'SF Mono', Menlo, monospace"

KINDS = {  # fill, stroke, dash
    "focal":    (TINT, ACCENT, ""),
    "backend":  (PAPER, INK, ""),
    "store":    ("rgba(32,43,55,0.05)", MUTED, ""),
    "external": ("rgba(32,43,55,0.03)", "rgba(32,43,55,0.30)", ""),
    "optional": ("rgba(32,43,55,0.02)", "rgba(32,43,55,0.20)", ' stroke-dasharray="4,3"'),
}


class Lienzo:
    def __init__(self, slug, ancho, alto, titulo, desc):
        self.slug, self.ancho, self.alto, self.titulo, self.desc = slug, ancho, alto, titulo, desc
        self.zonas, self.flechas, self.etiquetas, self.nodos, self.leyenda = [], [], [], [], []

    def zona(self, x, y, w, h, texto):
        ancho_label = int(len(texto) * 4.4 + 16)
        self.zonas.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="rgba(32,43,55,0.02)" '
            f'stroke="rgba(32,43,55,0.10)" stroke-width="0.8"/>'
            f'<rect x="{x + 12}" y="{y + 4}" width="{ancho_label}" height="12" rx="2" fill="{PAPER}"/>'
            f'<text x="{x + 12 + ancho_label / 2}" y="{y + 13}" fill="{SOFT}" font-size="7" font-family="{MONO}" '
            f'text-anchor="middle" letter-spacing="0.14em">{texto}</text>')

    def linea(self, x1, y1, x2, y2, estilo="default"):
        color, marca, extra = {
            "default": (MUTED, "arrow", ""),
            "accent": (ACCENT, "arrow-accent", ""),
            "link": (LINK, "arrow-link", ""),
            "dashed": (MUTED, "arrow", ' stroke-dasharray="4,3"'),
        }[estilo]
        self.flechas.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" '
                            f'stroke-width="1.2"{extra} marker-end="url(#{marca})"/>')

    def codo(self, x1, y1, xm, y2, x2, estilo="default"):
        s = 1 if y2 > y1 else -1
        color, marca, extra = {"default": (MUTED, "arrow", ""), "link": (LINK, "arrow-link", ""),
                               "dashed": (MUTED, "arrow", ' stroke-dasharray="4,3"')}[estilo]
        d = (f"M{x1},{y1} H{xm - 8} Q{xm},{y1} {xm},{y1 + 8 * s} V{y2 - 8 * s} "
             f"Q{xm},{y2} {xm + 8},{y2} H{x2}")
        self.flechas.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="1.2"{extra} '
                            f'marker-end="url(#{marca})"/>')

    def vertical(self, x, y1, y2, estilo="default"):
        self.linea(x, y1, x, y2, estilo)

    def etiqueta(self, cx, y_texto, texto):
        w = int(len(texto) * 5.2 + 10)
        self.etiquetas.append(
            f'<rect x="{cx - w / 2}" y="{y_texto - 9}" width="{w}" height="12" rx="2" fill="{PAPER}"/>'
            f'<text x="{cx}" y="{y_texto}" fill="{SOFT}" font-size="8" font-family="{MONO}" '
            f'text-anchor="middle" letter-spacing="0.06em">{texto}</text>')

    def nodo(self, x, y, w, h, tipo, nombre, *subs):
        fill, stroke, dash = KINDS[tipo]
        cx = x + w / 2
        lineas = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>',
                  f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" '
                  f'stroke="{stroke}" stroke-width="1"{dash}/>']
        y_nombre = y + (28 if subs else 38)
        lineas.append(f'<text x="{cx}" y="{y_nombre}" fill="{INK}" font-size="12" font-weight="600" '
                      f'font-family="{SANS}" text-anchor="middle">{nombre}</text>')
        for i, sub in enumerate(subs):
            lineas.append(f'<text x="{cx}" y="{y_nombre + 16 + 14 * i}" fill="{MUTED}" font-size="9" '
                          f'font-family="{MONO}" text-anchor="middle">{sub}</text>')
        self.nodos.append("".join(lineas))

    def leyenda_item(self, tipo, texto):
        self.leyenda.append((tipo, texto))

    def guardar(self):
        y_leyenda = self.alto - 28
        items, x = [], 30
        for tipo, texto in self.leyenda:
            fill, stroke, dash = KINDS[tipo]
            items.append(f'<rect x="{x}" y="{y_leyenda - 2}" width="14" height="10" rx="2" fill="{fill}" '
                         f'stroke="{stroke}" stroke-width="1"{dash}/>'
                         f'<text x="{x + 20}" y="{y_leyenda + 7}" fill="{MUTED}" font-size="8" '
                         f'font-family="{MONO}">{texto}</text>')
            x += 20 + int(len(texto) * 5.2) + 28
        svg = f'''<svg viewBox="0 0 {self.ancho} {self.alto}" width="{self.ancho}" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="{self.slug}-title {self.slug}-desc">
<title id="{self.slug}-title">{self.titulo}</title>
<desc id="{self.slug}-desc">{self.desc}</desc>
<defs>
<marker id="arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{MUTED}"/></marker>
<marker id="arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{ACCENT}"/></marker>
<marker id="arrow-link" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{LINK}"/></marker>
</defs>
<rect width="100%" height="100%" fill="{PAPER}"/>
{"".join(self.zonas)}
{"".join(self.flechas)}
{"".join(self.etiquetas)}
{"".join(self.nodos)}
<line x1="30" y1="{y_leyenda - 14}" x2="{self.ancho - 30}" y2="{y_leyenda - 14}" stroke="rgba(32,43,55,0.10)" stroke-width="0.8"/>
{"".join(items)}
</svg>
'''
        (OUT / f"{self.slug}.svg").write_text(svg, encoding="utf-8")


def crud():
    c = Lienzo("arquitectura-crud", 960, 360, "trip-forge-crud: arquitectura hexagonal",
               "Hexagonal architecture of the routes CRUD: the http adapter calls the app use cases, which depend on the pure domain and on two ports implemented by the Mongo and MID adapters.")
    c.zona(204, 64, 284, 248, "NÚCLEO · SIN HTTP NI MONGO")
    # flechas
    c.linea(164, 136, 224, 136)
    c.vertical(346, 168, 224)
    c.linea(468, 124, 548, 124)
    c.codo(468, 148, 518, 256, 548, "default")
    c.linea(696, 136, 748, 136, "link")
    c.linea(696, 256, 748, 256, "link")
    # etiquetas
    c.etiqueta(194, 126, "LLAMA")
    c.etiqueta(378, 200, "REGLAS")
    c.etiqueta(722, 126, "DRIVER")
    c.etiqueta(722, 246, "HTTP")
    # nodos
    c.nodo(16, 104, 148, 64, "backend", "adapters/http", "entra por el gateway")
    c.nodo(224, 104, 244, 64, "focal", "app", "PublicarRuta · AjustarCupos")
    c.nodo(224, 224, 244, 64, "backend", "domain", "Ruta · Trazado · validaciones")
    c.nodo(548, 104, 148, 64, "backend", "adapters/mongo", "puerto AlmacenRutas")
    c.nodo(548, 224, 148, 64, "backend", "adapters/mid", "puerto GeneradorTrazado")
    c.nodo(748, 104, 156, 64, "store", "MongoDB", "2dsphere · :27017")
    c.nodo(748, 224, 156, 64, "external", "trip-forge-mid", "POST /interno/trazados")
    c.leyenda_item("focal", "casos de uso")
    c.leyenda_item("backend", "código del repo")
    c.leyenda_item("store", "almacén")
    c.leyenda_item("external", "otro servicio")
    c.guardar()


def mid():
    c = Lienzo("arquitectura-mid", 960, 464, "trip-forge-mid: arquitectura hexagonal",
               "Hexagonal architecture of the search MID: the http adapter calls the app use cases, which depend on the pure domain and on three ports implemented by the routes, reputation and openrouteservice adapters.")
    c.zona(204, 168, 284, 232, "NÚCLEO · SIN HTTP NI CLIENTES")
    c.linea(164, 232, 224, 232)
    c.vertical(346, 264, 312)
    c.codo(468, 216, 518, 120, 548)
    c.linea(468, 232, 548, 232)
    c.codo(468, 248, 518, 344, 548)
    c.linea(720, 120, 768, 120, "link")
    c.linea(720, 232, 768, 232, "link")
    c.linea(720, 344, 768, 344, "link")
    c.etiqueta(194, 222, "LLAMA")
    c.etiqueta(378, 292, "REGLAS")
    for y in (110, 222, 334):
        c.etiqueta(744, y, "HTTP")
    c.nodo(16, 200, 148, 64, "backend", "adapters/http", "3 endpoints + /health")
    c.nodo(224, 200, 244, 64, "focal", "app", "BuscarCompatibles · PanelConductor")
    c.nodo(224, 312, 244, 64, "backend", "domain", "geometría · ranking · Insignia")
    c.nodo(548, 88, 172, 64, "backend", "adapters/rutascrud", "puerto BuscadorRutas")
    c.nodo(548, 200, 172, 64, "backend", "adapters/reputacion", "puerto ConsultorReputacion")
    c.nodo(548, 312, 172, 64, "backend", "adapters/ors", "puerto ProveedorVial")
    c.nodo(768, 88, 156, 64, "external", "trip-forge-crud", "GET /rutas")
    c.nodo(768, 200, 156, 64, "external", "Reputación (grupo B)", "perfil e insignia")
    c.nodo(768, 312, 156, 64, "external", "openrouteservice", "API de tercero")
    c.leyenda_item("focal", "casos de uso")
    c.leyenda_item("backend", "código del repo")
    c.leyenda_item("external", "servicio externo")
    c.guardar()


def infra():
    c = Lienzo("arquitectura-infra", 960, 520, "trip-forge-infra: entorno local del grupo A",
               "Local topology started by compose: e2e scripts call the routes CRUD and MID, which talk to each other, to MongoDB, to a reputation stub and optionally to openrouteservice.")
    c.zona(232, 64, 692, 320, "compose.yaml · RED LOCAL")
    # e2e -> crud / mid
    c.codo(164, 220, 196, 136, 248)
    c.codo(164, 244, 196, 328, 248)
    # mid -> crud (sube) y crud -> mid (baja)
    c.vertical(280, 296, 168)
    c.vertical(380, 168, 296)
    # crud -> mongo ; seed -> mongo
    c.linea(412, 136, 520, 136)
    c.linea(744, 136, 668, 136, "dashed")
    # mid -> stub ; mid -> ors
    c.linea(412, 317, 520, 317, "link")
    c.codo(412, 339, 480, 432, 520, "dashed")
    c.etiqueta(256, 236, "LISTA")
    c.etiqueta(414, 236, "TRAZADOS")
    c.etiqueta(466, 126, "DRIVER")
    c.etiqueta(706, 126, "CARGA")
    c.etiqueta(466, 307, "HTTP")
    c.nodo(16, 200, 148, 64, "backend", "e2e/*.sh", "smoke · demo · reservas")
    c.nodo(248, 104, 164, 64, "focal", "rutas-crud", ":8081 · imagen GHCR")
    c.nodo(248, 296, 164, 64, "backend", "rutas-mid", ":8082 · imagen GHCR")
    c.nodo(520, 104, 148, 64, "store", "mongo:8.0", ":27017 · volumen")
    c.nodo(520, 296, 148, 64, "backend", "reputacion-stub", "perfiles fijos")
    c.nodo(744, 104, 148, 64, "optional", "seed", "15 rutas · perfil")
    c.nodo(520, 400, 148, 64, "optional", "openrouteservice", "opcional · ORS_API_KEY")
    c.leyenda_item("focal", "dueño de Mongo")
    c.leyenda_item("backend", "servicio local")
    c.leyenda_item("store", "almacén")
    c.leyenda_item("optional", "opcional")
    c.guardar()


crud(); mid(); infra()
print(sorted(p.name for p in OUT.iterdir()))
