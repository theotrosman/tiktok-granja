"""Arma el video: animación propia + voz + subtítulos palabra por palabra + música."""
import json
import random
import re
import shutil
import subprocess
import time
import uuid
from pathlib import Path

import imageio_ffmpeg

from . import config, sfx, voz
from PIL import Image

from .animacion import Animador, H, W

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
FUENTES = Path("/System/Library/Fonts/Supplemental")
FPS = 30


def _t(seg):
    h, resto = divmod(seg, 3600)
    m, s = divmod(resto, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


# (fuente, tamaño, contorno, mayúsculas) de los subtítulos: un creador cambia de estilo, una fábrica no
LETRAS = [("Arial Black", 66, 7, True), ("Impact", 78, 6, True), ("Arial Rounded MT Bold", 68, 7, False),
          ("Trebuchet MS", 70, 7, False), ("Futura", 70, 7, True), ("Verdana", 60, 7, False)]
RESALTES = ["&H00FFBE&", "&H00E5FF&", "&H9640FF&", "&HFFDE00&", "&H3C8CFF&"]  # (BGR) verde, amarillo, rosa, cian, naranja


def estilo_de(id_):
    """El look de un video: varía de un video a otro (no parece plantilla). Cuando la red neuronal ya aprendió,
    se sortean 6 looks y se queda con el que una red sorteada cree que retiene más."""
    from . import red
    cands = [_estilo_azar(f"{id_}-{k}") for k in range(6)]
    if red.listo():
        base = red.rasgos([{"narracion": "x", "visual": {"tipo": "pueblo3d"}}])
        return red.elegir(cands, lambda e: dict(base, **{k: v for k, v in red.rasgos([{"narracion": "x"}], estilo=e).items()
                                                        if k in ("marca", "portada", "glitch", "por_grupo", "mayus") or k.startswith("letra=")})) or cands[0]
    return cands[0]


def _estilo_azar(semilla):
    r = random.Random(str(semilla))
    return {"letra": r.choice(LETRAS), "resalte": r.choice(RESALTES), "alto": r.choice([430, 470, 490, 520, 560]),
            "por_grupo": r.choice([2, 3, 3, 4]), "marca": r.random() < 0.45, "acentos": r.randrange(4),
            "glitch": r.choice([0.6, 0.8, 1.0, 1.0, 1.25]), "portada": r.random() < 0.8}


ADELANTO = 1.5  # segundos


# invitación a seguir: una sola, con motivo (el elenco y la serie), distinta en cada video para que no suene a fórmula
SEGUIR = [
    "Seguime, que mañana el economista la caga de nuevo.",
    "Si querés ver al abogado perder un juicio, seguime.",
    "Seguime. El comité ya está planeando la próxima.",
    "Seguí la cuenta, que esto en la facu no te lo explican así.",
    "Seguime y aprobás. O no. Pero te reís.",
    "El del seguro vuelve la semana que viene. Seguime.",
    "Seguime, que el intendente ya firmó otro decreto.",
    "Si te sirvió, seguime: hay un pueblo entero que no sabe matemática.",
]
SEGUIR_DILEMA = [
    "Seguime, que mañana le ofrecen otra cosa al economista. Y la va a cagar.",
    "Seguime: hay más ofertas con trampa, y el elenco cae en todas.",
    "¿Vos qué elegías? Comentá y seguime para el próximo dilema.",
    "Si elegiste bien, seguime. Si elegiste mal, seguime más.",
]
GUARDAR = [
    "Guardalo para el parcial y seguime, que vienen más trucos.",
    "Guardá este video, que en el parcial no te vas a acordar. Y seguime.",
    "Mandáselo al que siempre se olvida esto. Y seguime para el próximo truco.",
    "Guardalo. Seguime. Aprobá. En ese orden.",
]
SEGUIR_SERIE = [
    "La parte {k} ya está en mi perfil. Seguime para no perder la que sigue.",
    "Seguime: en la parte {k} se pone peor.",
    "Esto sigue en la parte {k}. Seguime y no te la perdés.",
]
QUIERE_SEGUIR = re.compile(r"\bsegu[ií]me\b|\bsegu[ií] (la|el) (cuenta|canal)", re.I)


def agregar_seguir(escenas, g):
    """Antes del desafío final, el narrador invita a seguir (si el guion no lo hace ya). La escena es el narrador
    saludando a cámara en el pueblo, y en pantalla aparece el botón de seguir apuntando al perfil."""
    if len(escenas) < 4 or any(QUIERE_SEGUIR.search(str(e.get("narracion", ""))) for e in escenas):
        for e in escenas:
            if QUIERE_SEGUIR.search(str(e.get("narracion", ""))):
                e["seguir"] = True
        return escenas
    r = random.Random(str(g.get("id") or g.get("titulo")))
    k, n = g.get("parte") or (1, 1)
    if g.get("formato") == "dilema":
        frase = r.choice(SEGUIR_DILEMA)
    else:
        frase = r.choice(GUARDAR) if es_truco(escenas) else (r.choice(SEGUIR_SERIE).format(k=k + 1) if k < n else r.choice(SEGUIR))
    cielo = next(((e.get("visual") or {}).get("cielo") for e in reversed(escenas) if (e.get("visual") or {}).get("tipo") == "pueblo3d"), "dia")
    nueva = {"narracion": frase, "mood": "feliz", "reaccion": None, "habla": None, "seguir": True,
             "visual": {"tipo": "pueblo3d", "cielo": cielo or "dia", "camara": ["primer"], "accion": "saluda",
                        "personajes": [{"x": 0, "z": 1, "accion": "saluda", "quien": "yo"}]}}
    return escenas[:-1] + [nueva] + escenas[-1:]


TRUCO_VISUAL = {"mnemo", "ronda", "tabla_di", "sarrus", "escalera"}


def es_truco(escenas):
    return any((e.get("visual") or {}).get("tipo") in TRUCO_VISUAL for e in escenas)


def adelanto_truco(escenas):
    """En un video de truco, el gancho es el truco mismo: el arranque muestra el truco ya armado (la última escena de
    truco, que es la más completa) con el cartel GUARDÁ ESTE TRUCO. Lo que se guarda es lo que más empuja TikTok."""
    ks = [k for k, e in enumerate(escenas[:-1]) if k > 0 and (e.get("visual") or {}).get("tipo") in TRUCO_VISUAL]
    completos = [k for k in ks if any((escenas[k].get("visual") or {}).get(c) for c in ("resultado", "det"))]
    return (completos or ks or [None])[0 if not completos else -1]


def climax(escenas):
    """La escena más fuerte del video (explosión, monstruo, puente que se parte, el remate con sticker), para mostrarla
    en el primer segundo y medio: quien llega desde el feed ve adónde va la historia antes de decidir si se queda."""
    mejor, puntos = None, 0
    for i, e in enumerate(escenas[:-1]):  # la última es el desafío
        if i == 0:
            continue
        v = e.get("visual") or {}
        acc = [str(v.get("accion", ""))] + [str(p.get("accion", "")) for p in (v.get("personajes") if isinstance(v.get("personajes"), list) else []) if isinstance(p, dict)]
        mon = v.get("monstruo") if isinstance(v.get("monstruo"), dict) else {}
        s = (4 if ("explota" in acc or mon.get("explota")) else 0) + (3 if v.get("puente") == "rompe" or mon.get("cae") else 0)
        s += (2 if mon else 0) + (1 if e.get("reaccion") else 0) + (1 if set(acc) & {"asusta", "corre", "cae"} else 0)
        s += 1 if v.get("tipo") in ("simulacion", "numero", "circulos", "tangente", "riemann") and e.get("reaccion") else 0
        s += 2 if v.get("cielo") in ("rojo", "lluvia") else 0  # la catástrofe del pueblo
        s += 2 if str(e.get("sfx_fin") or e.get("sfx") or "").lower() in ("fahhh", "vineboom", "hook_vineboom") else 0
        s += 1 if v.get("tipo") == "pueblo3d" and v.get("comercios") else 0
        if s > puntos:
            mejor, puntos = i, s
    return mejor if puntos >= 2 else None


def _ass(palabras, destino, fin_total, estilo=None, cortes=()):
    estilo = estilo or estilo_de("base")
    fuente, tam, borde, mayus = estilo["letra"]
    cab = (
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n\n"
        "[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,"
        "Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,"
        "MarginL,MarginR,MarginV,Encoding\n"
        f"Style: Base,{fuente},{tam},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,{borde},3,2,130,130,{estilo['alto']},1\n\n"
        "[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
    )
    ev, grupos, actual = [], [], []
    for q in palabras:  # grupos de hasta 3 palabras y 20 letras: que el renglón entre siempre en la pantalla
        letras = sum(len(x["w"]) for x in actual) + len(q["w"])
        corte = any(actual[-1]["t"] < c <= q["t"] for c in cortes) if actual else False  # nunca mezclar dos escenas (ni dos voces)
        if actual and (len(actual) >= estilo["por_grupo"] or letras > 20 or corte):
            grupos.append(actual)
            actual = []
        actual.append(q)
    if actual:
        grupos.append(actual)
    for gi, chunk in enumerate(grupos):
        for k, p in enumerate(chunk):
            fin = chunk[k + 1]["t"] if k + 1 < len(chunk) else (
                grupos[gi + 1][0]["t"] if gi + 1 < len(grupos) else min(p["fin"] + 0.3, fin_total))
            caja = (lambda x: x.upper()) if mayus else (lambda x: x)
            texto = " ".join(
                ("{\\c" + estilo["resalte"] + "\\fscx110\\fscy110}" + caja(censurar(q["w"])) + "{\\r}") if j == k else caja(censurar(q["w"]))
                for j, q in enumerate(chunk))
            ev.append(f"Dialogue: 0,{_t(p['t'])},{_t(fin)},Base,,0,0,0,,{texto}")
    destino.write_text(cab + "\n".join(ev) + "\n", encoding="utf-8")


MALAS = re.compile(
    r"^(put[oa]s?|mierda|carajo|pelotud[oa]s?|bolud[oa]s?|forr[oa]s?|conchud[oa]s?|concha|verga|culo|cag[aoá]\w*|garch\w*|pij[ao]|chota|"
    r"mogolic\w*|idiota|imbecil|estupid[oa]|hdp)$", re.I)


def censurar(w):
    """Las groserías se ven como P**** en los subtítulos (la voz no se toca)."""
    m = re.match(r"^(\W*)(\w+)(\W*)$", w, re.U)
    if not m:
        return w
    a, nucleo, b = m.groups()
    if MALAS.match(nucleo):
        nucleo = nucleo[0] + "*" * (len(nucleo) - 1)
    return a + nucleo + b


TECNICOS = {"tipo", "expr", "que", "forma", "accion", "cielo", "camara", "quien", "puente", "sub"}


def limpiar_visual(v, clave=None):
    """Lo que se lee en pantalla: groserías censuradas (P*******, igual que en los subtítulos) y 2*3 escrito 2×3.
    Las claves técnicas (fórmulas de gráficos, acciones del 3D) no se tocan."""
    if isinstance(v, dict):
        return {k: (x if k in TECNICOS else limpiar_visual(x, k)) for k, x in v.items()}
    if isinstance(v, list):
        return [limpiar_visual(x, clave) for x in v]
    if isinstance(v, str):
        v = re.sub(r"(?<=[\w)²³])\*(?=[\w(√])", "×", v)
        return " ".join(censurar(w) for w in v.split(" "))
    return v


def _duracion(ruta):
    r = subprocess.run([FFMPEG, "-i", str(ruta)], capture_output=True, text=True)
    for linea in r.stderr.splitlines():
        if "Duration:" in linea:
            h, m, s = linea.split("Duration:")[1].split(",")[0].strip().split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    raise RuntimeError("No pude leer la duración")


FONDOS = config.RAIZ / "assets" / "fondos"


def clips_de_fondo():
    """Videos de fondo que pone el usuario (gameplays, parkour, lo que sea) en assets/fondos/."""
    FONDOS.mkdir(parents=True, exist_ok=True)
    return sorted(p for p in FONDOS.iterdir() if p.suffix.lower() in (".mp4", ".mov", ".webm", ".mkv"))


class _Lector:
    """Lee un video de fondo cuadro por cuadro (en loop, desde un punto al azar), ya recortado a vertical."""

    def __init__(self, ruta, inicio):
        self.p = subprocess.Popen(
            [FFMPEG, "-loglevel", "error", "-stream_loop", "-1", "-ss", f"{inicio:.2f}", "-i", str(ruta), "-an",
             "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}",
             "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)

    def __call__(self):
        b = self.p.stdout.read(W * H * 3)
        return Image.frombytes("RGB", (W, H), b) if len(b) == W * H * 3 else Image.new("RGB", (W, H), (20, 20, 25))

    def cerrar(self):
        self.p.kill()
        self.p.wait()


ROLES = [("economista", r"economista|repartidor|cajero"), ("abogado", r"abogado|constructora"), ("seguro", r"del seguro|vendedor de seguros|seguros"),
         ("intendente", r"intendente"), ("comite", r"comit[eé]"), ("yo", r"\b(yo|me|mi|nos|fuimos|probé|medí|descubrí|expliqué|abrí)\b")]


def asignar_elenco(escenas):
    """Pone 'quien' a cada personaje de las escenas 3D según a quién nombra la narración, así el economista es siempre
    el mismo muñeco con su traje y la gente lo reconoce. Sin nadie nombrado, sigue el elenco de la escena anterior."""
    anterior = ["yo"]
    for e in escenas:
        v = e.get("visual")
        if not isinstance(v, dict) or v.get("tipo") != "pueblo3d":
            continue
        pe = v.get("personajes", 3)
        if not isinstance(pe, list):
            n = max(1, min(6, int(pe or 3) if str(pe).isdigit() else 3))
            pe = [{"x": (1 if k % 2 else -1) * (2.6 + 1.5 * (k // 2)), "z": 1 + 1.1 * (k % 3)} for k in range(n)]
            v["personajes"] = pe
        txt = str(e.get("narracion", "")).lower()
        hits = []
        for j, (rol, rx) in enumerate(ROLES):
            m = re.search(rx, txt)
            if m:
                hits += [(m.start(), j, i, r) for i, r in enumerate(["economista", "abogado", "seguro"] if rol == "comite" else [rol])]
        nombrados = list(dict.fromkeys(h[3] for h in sorted(hits)))
        # los nombrados primero; los lugares que sobran, para los que venían en la escena anterior y para mí
        habla = [e["habla"]] if e.get("habla") in ("economista", "abogado", "seguro", "intendente") else []  # el que habla, al frente
        elenco = list(dict.fromkeys(habla + nombrados + anterior + ["yo"]))
        for k, p in enumerate(pe):
            if isinstance(p, dict) and not p.get("quien") and k < len(elenco):
                p["quien"] = elenco[k]
        if nombrados:
            anterior = nombrados
    return escenas


def portada(g):
    """Título corto para los primeros segundos: la parte después de ':' del título (la historia), o el título entero."""
    t = str(g.get("portada") or g.get("titulo") or "").replace("*", "").strip()
    t = t.split(":", 1)[1].strip() if ":" in t else t
    return t[:48] or None


def renderizar(g, salida_dir=None, musica_vol=0.12):
    id_ = uuid.uuid4().hex[:8]
    w = config.TRABAJO / id_
    w.mkdir(parents=True)
    try:
        return _renderizar(g, w, id_, salida_dir)
    finally:  # aunque falle, no quedan carpetas de trabajo colgadas
        shutil.rmtree(w, ignore_errors=True)


def _renderizar(g, w, id_, salida_dir):
    from . import reddit
    foro = bool(g.get("id")) and g.get("formato") in (None, "biblioteca") and reddit.toca(g)  # 1 de cada 5 de la biblioteca: hook de chisme de foro
    escenas = asignar_elenco(agregar_seguir([dict(e) for e in (reddit.escenas(g) if foro else []) + g["escenas"]], g))
    if foro:
        g["formato"] = "reddit_biblioteca"
    hook_propio = g.get("formato") == "dilema" or bool(g.get("hook_propio"))  # el primer cuadro ya es el hook: sin título ni adelanto encima
    for e in escenas:
        if isinstance(e.get("visual"), dict):
            e["visual"] = limpiar_visual(e["visual"])
    v0 = escenas[0].get("visual") if escenas else None
    if isinstance(v0, dict) and v0.get("tipo") == "pueblo3d":  # el primer cuadro ya se mueve: la cámara se acerca de golpe al narrador
        cam = v0.get("camara")
        resto = [c for c in (cam if isinstance(cam, list) else [cam]) if c and c != "crash"]
        v0["camara"] = ["crash"] + resto[:1]
    narrador = g.get("voz", config.VOZ_NARRADOR)
    if narrador in voz.VOCES_ELENCO:  # el narrador nunca suena igual que un personaje
        narrador = config.VOZ_NARRADOR
    for intento, espera in enumerate((5, 20, 60, 150)):  # el servicio de voz a veces se cae un rato: se reintenta con paciencia
        try:
            palabras = voz.narrar_escenas(escenas, narrador, w / "voz.mp3", g.get("velocidad", "+10%"), g.get("tono", "+0Hz"))
            if palabras and _duracion(w / "voz.mp3") > 1:
                break
            print(f"[voz] intento {intento + 1}: audio vacío")
        except Exception as ex:  # noqa: BLE001  (cualquier error del servicio: se reintenta)
            print(f"[voz] intento {intento + 1}: {type(ex).__name__}: {str(ex)[:120]}")
        time.sleep(espera)
    else:
        raise RuntimeError("el servicio de voz no devolvió audio después de 4 intentos")

    # cuándo empieza cada escena: según cuántas palabras tiene la narración anterior
    inicios, acum = [], 0
    for e in escenas:
        inicios.append(0.0 if not inicios else palabras[min(acum, len(palabras) - 1)]["t"] - 0.05)
        acum += len(e["narracion"].split())
    dur = _duracion(w / "voz.mp3") + 0.4
    estilo = estilo_de(id_)
    _ass(palabras, w / "subs.ass", dur, estilo, inicios[1:])
    fondo, lector = g.get("fondo", "formulas"), None
    if fondo == "clip":
        clip = next((c for c in clips_de_fondo() if c.stem == g.get("clip")), None) or random.choice(clips_de_fondo())
        ini = random.uniform(0, max(0.0, _duracion(clip) - dur - 2))
        lector = _Lector(clip, ini)
        try:  # crédito del creador del fondo (las licencias CC BY lo piden)
            cred = json.loads((FONDOS / "creditos.json").read_text()).get(clip.stem)
            if cred and "Fondo:" not in g["descripcion"]:
                g["descripcion"] = f"{g['descripcion']} · Fondo: {cred}"
        except (OSError, ValueError):
            pass
    an = Animador(escenas, inicios, dur, palabras, config.NOMBRE_CANAL, g.get("parte"), config.MARCA if estilo["marca"] else None,
                  fondo, lector, portada(g) if estilo["portada"] and not (foro or hook_propio) else None, estilo)
    for e in escenas:  # el desafío final con 3 segundos de cuenta: 5 era tiempo muerto justo donde el video puede dar la vuelta
        v = e.get("visual") or {}
        if v.get("tipo") == "cuenta" and int(v.get("desde") or 5) > 3:
            e["visual"] = dict(v, desde=3)
    truco = None if foro else adelanto_truco(escenas)
    an.adelanto = None if (foro or hook_propio) else (truco if truco is not None else climax(escenas))  # con foro, el gancho es el chisme
    an.cartel_adelanto = "GUARDÁ ESTE TRUCO" if truco is not None else "ESTO TERMINA MAL"
    g["es_truco"] = truco is not None
    from . import red
    g["rasgos"] = red.rasgos(escenas, inicios, dur, estilo, an.adelanto,
                             {"formato": g.get("formato") or "biblioteca", "voz": g.get("voz") or config.VOZ_NARRADOR, "fondo": fondo,
                              "parte": (g.get("parte") or (1, 1))[0] / 5, "origen": "biblioteca" if g.get("id") else "groq"})

    destino = (salida_dir or config.COLA) / f"{id_}.mp4"
    parcial = w / "salida.mp4"  # se arma en la carpeta de trabajo y recién completo pasa a la cola
    eventos = sfx.plan(escenas, inicios, dur)
    clim = an.adelanto
    if clim is not None:  # el corte del adelanto a la historia suena
        cortes_sfx = [p for p in sfx._archivos() if p.name.lower().startswith("corte_")]
        if cortes_sfx:
            eventos.append((ADELANTO - 0.08, random.choice(cortes_sfx), 0.5))
    # la voz con presencia de locutor: sin graves que embarran, comprimida (todas las palabras igual de fuertes) y con brillo
    VOZ = "[1:a]highpass=f=90,equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=3200:t=q:w=1.5:g=4,equalizer=f=9000:t=q:w=1:g=2,acompressor=threshold=-22dB:ratio=4:attack=4:release=90:makeup=3"
    audio = VOZ + "[a]"
    if eventos:
        partes = [VOZ + "[v0]"]
        for k, (seg, ruta, vol) in enumerate(eventos):
            ms = int(seg * 1000)
            partes.append(f"[{k + 2}:a]aformat=sample_rates=44100:channel_layouts=stereo,adelay={ms}|{ms},volume={vol}[s{k}]")
        etiquetas = "[v0]" + "".join(f"[s{k}]" for k in range(len(eventos)))
        audio = ";".join(partes) + f";{etiquetas}amix=inputs={len(eventos) + 1}:duration=first:normalize=0[a]"
    # la voz al volumen estándar de TikTok (-14 LUFS): así queda siempre por encima del sonido en tendencia que se agrega al subir
    audio = audio[:-3] + "[m];[m]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]"
    filtro = (
        f"[0:v]scale=1080:1920:flags=lanczos,ass=subs.ass:fontsdir={FUENTES}[v];"
        + audio
    )
    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", "voz.mp3", *[x for e in eventos for x in ("-i", str(e[1]))],
           "-filter_complex", filtro, "-map", "[v]", "-map", "[a]", "-t", f"{dur:.2f}",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-maxrate", "4M", "-bufsize", "8M", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "salida.mp4"]
    with open(w / "ffmpeg.log", "w") as log:
        proc = subprocess.Popen(cmd, cwd=w, stdin=subprocess.PIPE, stderr=log)
        try:
            for i in range(int(dur * FPS)):
                proc.stdin.write(an.cuadro(i / FPS).tobytes())
            proc.stdin.close()
        except BrokenPipeError:
            pass
        proc.wait()
        if lector:
            lector.cerrar()
    if proc.returncode:
        raise RuntimeError((w / "ffmpeg.log").read_text()[-1500:])
    meta = {k: g.get(k) for k in ("titulo", "descripcion", "hashtags", "parte", "formato", "fondo", "voz", "tema", "hook", "rasgos", "es_truco", "prioridad", "portada")}
    try:  # portada diseñada en los 2 primeros cuadros (la que TikTok muestra en el perfil)
        from . import portadas
        meta["con_portada"] = portadas.poner(parcial, meta)
    except Exception as ex:  # noqa: BLE001  (sin portada el video igual sirve)
        print(f"[portada] no se pudo: {str(ex)[:120]}")
    destino.with_suffix(".json").write_text(json.dumps(meta, ensure_ascii=False))
    shutil.move(str(parcial), str(destino))  # el mp4 aparece en la cola al final: nunca hay videos a medias
    return destino
