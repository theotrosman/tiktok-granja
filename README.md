# tiktok-granja

**Granja de contenido para TikTok que escribe, anima, narra, publica y aprende sola.**
Un LLM escribe guiones de videos educativos; un motor de animación propio (Pillow + numpy para las escenas 2D, y three.js corriendo en un Chromium sin ventana para el pueblo 3D) dibuja cada escena; `edge-tts` pone la voz; Playwright sube el video desde el navegador (sin la API de TikTok); y un "cerebro" mide los resultados reales y decide qué formatos, fondos, voces y temas repetir.

![estadisticas](https://github.com/theotrosman/tiktok-granja/actions/workflows/estadisticas.yml/badge.svg)
![python](https://img.shields.io/badge/python-3.9%2B-blue)
![licencia](https://img.shields.io/badge/licencia-MIT-green)

> El ejemplo de este repositorio es un canal de matemática (secundaria y primeros años de facultad: derivadas, integrales, ecuaciones...), pero el tema, el tono, el idioma, el nombre del canal y las plantillas son configurables.

---

## Qué hace

```mermaid
flowchart LR
    T[Tema de un curso\n3 a 5 partes] --> G[Guion con Groq\nformato de hook + lecciones]
    G --> C{Crítico\nnota >= 7?}
    C -- no, 1 reescritura --> G
    C -- sí --> R[Render\nanimación + voz + subtítulos + sfx]
    R --> Q[(Cola)]
    Q --> P[Publicación\nTikTok Studio por navegador]
    P --> M[Métricas reales\nvistas, likes, comentarios]
    M --> B[Cerebro\nbandido bayesiano + lecciones]
    B --> G
```

| Etapa | Cómo funciona |
|---|---|
| **Guiones** | Groq (`openai/gpt-oss-120b`) arma un *curso* de 3 a 5 partes por tema y un guion por parte. Cada video usa un **formato de hook** distinto (ver plantillas). |
| **Animación** | Motor propio en `granja/animacion.py` (escenas 2D) y `granja/web3d/mundo.html` (mundo 3D con three.js: luces, sombras, personajes de bloques articulados, monstruo, balanza, pueblo con molino, nubes y vecinos que caminan). 18 tipos de escena que *ilustran el tema* (derivada como recta tangente en movimiento, integral como rectángulos de Riemann, dados simulados, pueblo 3D de bloques...). Cámara siempre en movimiento, glitch corto en los cortes, subtítulos palabra por palabra. |
| **Voz y sonido** | `edge-tts` (gratis, varias voces), efectos de sonido que vos ponés en `assets/sfx/`, y un sonido en tendencia agregado a bajo volumen en el editor de TikTok. |
| **Fondo** | Clips propios en `assets/fondos/` (gameplay, parkour, lo que quieras). Sin clips usa fondos generados con fórmulas. |
| **Publicación** | Playwright sobre TikTok Studio con tu sesión (iniciás sesión vos una vez; la contraseña nunca pasa por el código). Activa la etiqueta de *contenido generado por IA*. |
| **Ritmo orgánico** | Cuenta nueva = pocos videos por día, que suben de a poco; esperas con variación al azar; descanso de noche; tope diario. |
| **Cerebro** | Mide, decide (Thompson sampling), aprende reglas y critica antes de renderizar. Ver [Data science](#data-science). |

### Galería: tipos de escena

Todas se dibujan por código (`python -m granja.galeria` regenera la imagen):

![galeria](docs/img/galeria.png)

---

## Data science

El cerebro (`granja/cerebro.py`) cierra el ciclo *publicar → medir → decidir*:

1. **Medir.** Cada ~3 h lee de TikTok Studio las vistas, me gusta y comentarios de cada video y los empareja con lo que se generó (formato, fondo, voz, tema).
2. **Puntaje.** `puntaje = log(1 + vistas) + 30 · (likes + 3 · comentarios) / max(vistas, 20)`. Premia el alcance, pero pesa mucho la *proporción* de interacción, que es la señal de que el video gustó. Un video se evalúa recién a las 6 horas de publicado.
3. **Decidir con un bandido bayesiano.** Para elegir formato, fondo, voz y tema se hace *muestreo de Thompson*: de cada opción se sortea un puntaje plausible `N(media, σ/√(n+1))` y se elige el mayor. Con pocos datos es casi al azar (explora); a medida que hay evidencia explota lo que rinde, y un 12 % de las veces sigue explorando.
4. **Aprender reglas.** Cada 6 videos medidos, el modelo de lenguaje mira los 4 mejores y los 4 peores y escribe hasta 8 reglas concretas que se agregan al prompt de los guiones siguientes.
5. **Criticar.** Antes de gastar render, un crítico le pone nota de 1 a 10 al guion (hook, humor, claridad visual, didáctica, matemática correcta). Si es menor a 7 se reescribe una vez con su consejo.

> ¿Por qué no una red neuronal? Con decenas de videos no hay datos para entrenarla; un bandido funciona bien con 10 o 20 observaciones y mejora con más. El diseño deja la política de elección aislada en `cerebro.elegir()`, para cambiarla por un modelo más complejo cuando haya volumen.

### Estadísticas del proyecto (se actualizan solas con GitHub Actions)

Estos gráficos los genera `granja/estadisticas.py` a partir de `docs/datos.json`, y el workflow [`estadisticas.yml`](.github/workflows/estadisticas.yml) los vuelve a dibujar y commitear cada vez que cambian los datos (y una vez por semana).

> ⚠️ **Mientras no haya al menos 8 videos medidos, los gráficos muestran datos SIMULADOS** (lo dicen en grande en cada imagen). Son una simulación de un bandido aprendiendo, para ver cómo van a verse; no son resultados reales de ningún canal.

![por formato](docs/img/puntaje_por_formato.png)

![aprendizaje](docs/img/aprendizaje.png)

| | |
|---|---|
| ![vistas](docs/img/distribucion_vistas.png) | ![engagement](docs/img/alcance_vs_interaccion.png) |

![fondo y voz](docs/img/fondo_y_voz.png)

**Cómo alimentar los gráficos con tus datos reales:**

```bash
.venv/bin/python main.py exportar          # métricas anónimas (sin títulos ni cuenta) -> docs/datos.json
git add docs/datos.json && git commit -m "Actualizar datos" && git push
```

GitHub Actions hace el resto. Para ver el ranking en la terminal: `python main.py reporte`.

---

## Plantillas de video (formatos de hook)

Cada video usa un formato distinto, elegido por el bandido. Están en `FORMATOS` dentro de `granja/guion_mate.py`: agregar uno nuevo es agregar una entrada con su instrucción.

| Formato | De qué se trata |
|---|---|
| `pueblo` | "En este pueblo...": fábula con personajes de bloques en 3D, estilo la tendencia viral de historias (regla absurda → alguien la rompe → consecuencia → giro), y después la clase. |
| `reddit_joda` | Historia de foro ultrazarpada y *sin matemática*, y de golpe "era joda, vamos a estudiar un poquito". Necesita clips de fondo. |
| `quiz` | Examen de 5 segundos con cuenta regresiva y reveló del error común. |
| `ranking` | Top 3 de errores o trampas del tema, en cuenta regresiva. |
| `anti_tutorial` | "Cómo arruinar tu examen en tres pasos". |
| `trailer` | El tema como tráiler de película con voz dramática. |
| `roast` | Burla con cariño del error más común. |
| `pregunta_imposible`, `te_mintieron`, `apuesta`, `pov`, `magia`, `noticia`, `polemica`, `confesion` | Otras formas de abrir. |

El humor, la estructura de enseñanza, las reglas de enganche (bucle abierto, desafío para comentar al final, línea para compartir) y los temas están en los prompts y listas de `granja/guion_mate.py`: es el archivo que hay que tocar para cambiar de nicho.

---

## Biblioteca de cursos escritos a mano

`granja/biblioteca.py` trae cursos completos con humor ácido (derivadas e integrales en 4 partes cada uno: intuición, por definición, por tabla y trucos; más límites, ecuaciones, Pitágoras y probabilidad). La granja alterna un video de la biblioteca con uno generado por Groq, así salen intercalados. `python main.py biblioteca [todos]` los renderiza a la cola. Un guion puede pedir un efecto de sonido puntual (`sfx="huss"`, `sfx_fin="huss"` al terminar la frase); además hay remates automáticos: vine boom en las explosiones, bruh en los errores comunes, scratch cuando aparece el monstruo.

## Usar como plantilla

Este repo es una plantilla de GitHub: tocá **Use this template** arriba a la derecha y te queda una copia propia, sin el historial.
Después, en tu copia:

1. Copiá `.env.example` a `.env` y poné tu clave de Groq, el nombre de tu canal (`NOMBRE_CANAL`) y tu usuario (`MARCA`, la marca de agua).
2. Cambiá el tema del canal: los temas y cursos están en `granja/guion_mate.py` (`TEMAS`), los formatos de hook en `FORMATOS`, las tramas del pueblo en `granja/tramas.py` y los videos escritos a mano en `granja/biblioteca.py`.
3. Poné tus sonidos en `assets/sfx/` y, si querés, clips de fondo propios en `assets/fondos/` (ver *Contenido ajeno* en los avisos).
4. `python main.py probar` para ver un video antes de publicar nada; la publicación arranca recién cuando creás `state/publicar_ok`.

## Empezar

El 3D usa three.js, que se baja una vez con `python main.py preparar3d` (a `assets/vendor/`, ignorado por git). Requisitos: Python 3.9+, una cuenta de TikTok y una clave gratis de [Groq](https://console.groq.com/keys). `ffmpeg` viene incluido vía `imageio-ffmpeg`. Probado en macOS (las fuentes del motor de animación se buscan en `/System/Library/Fonts`; en Linux cae a DejaVu).

```bash
git clone https://github.com/theotrosman/tiktok-granja.git && cd tiktok-granja
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m playwright install chromium
cp .env.example .env          # completá GROQ_API_KEY, NOMBRE_CANAL y MARCA
.venv/bin/python main.py login      # iniciás sesión en TikTok a mano, una sola vez
.venv/bin/python main.py probar     # genera UN video en out/pendientes (sin subir)
.venv/bin/python main.py correr     # modo automático
```

`python main.py empezar` hace los primeros pasos guiados (pide la clave sin mostrarla y abre el login).

Para dejarla corriendo sin que la compu se duerma (macOS):

```bash
caffeinate -i bash -c 'while true; do .venv/bin/python main.py correr; sleep 30; done'
```

Si querés revisar antes de publicar, creá la carpeta/archivo según tu flujo: `correr` solo genera y publica; `probar` solo genera, así podés mirar el video antes de subir nada (`python main.py subir` publica el más viejo de la cola).

### Fondos propios

Copiá mp4/mov/webm verticales (o los recorta solo) a `assets/fondos/`. Se elige un clip y un tramo al azar, en bucle. **Usá solo material que puedas reutilizar** (propio, Creative Commons, o con permiso del autor) y, si la licencia lo pide, agregá el crédito en `assets/fondos/creditos.json` (`{"nombre_del_archivo_sin_extension": "Autor (licencia)"}`): se suma solo a la descripción del video.

### Efectos de sonido

Copiá mp3/wav a `assets/sfx/`. Convenciones por nombre: `hook_*` suena al arrancar, `corte_*` en cambios de escena (bajito), cualquier otro suena en los remates (máx. 4 por video).

---

## Configuración (`.env`)

| Variable | Qué hace | Por defecto |
|---|---|---|
| `GROQ_API_KEY` | Clave de Groq | — |
| `GROQ_MODEL` | Modelo de Groq | `openai/gpt-oss-120b` |
| `GROQ_TOKENS_DIA` | Presupuesto diario de tokens (el plan gratis da ~200.000/día) | `150000` |
| `NOMBRE_CANAL`, `MARCA` | Nombre arriba del video y marca de agua chica | `Mi Canal`, `@tu_usuario` |
| `IDIOMA` | Idioma y registro de los guiones | `español rioplatense` |
| `INTERVALO_MIN` | Intervalo base entre videos | `150` |
| `COLCHON` | Videos renderizados de antemano | `2` |
| `TIKTOK_VISIBLE` | `1` muestra el navegador al subir, `0` lo oculta | `1` |
| `SONIDO_DB` | Volumen del sonido en tendencia (más negativo = más bajito) | `-24` |

### Ritmo de publicación

`granja/ritmo.py`: la cuenta nueva publica con un intervalo 2,4× el base los primeros 3 días y 1,5× hasta el día 7; cada espera varía entre −25 % y +30 %; no publica entre la 1:00 y las 8:00; máximo 8 por día; si se reinicia, respeta la espera desde la última publicación. Nada de esto garantiza que TikTok no limite una cuenta (no publica sus reglas): es una forma de no parecer un robot.

### Consumo de Groq

Para que alcance todo el día: el prompt de sistema es idéntico en cada llamada (Groq lo reutiliza), el crítico recibe una versión compacta del guion, hay una sola reescritura por guion, la cola es chica y se lleva un presupuesto diario de tokens. Si Groq informa que se acabó el límite diario, la granja espera lo que indique el mensaje y se reactiva sola.

---

## Estructura

```
main.py                 comandos: empezar, login, probar, correr, subir, reporte, exportar
granja/
  biblioteca.py         cursos escritos a mano que se mezclan con los generados
  mundo3d.py  web3d/    mundo 3D (three.js en Chromium sin ventana)
  guion_mate.py         temas, formatos, prompts y generación del guion
  cerebro.py            métricas, bandido bayesiano, lecciones, crítico, exportar
  animacion.py          motor de animación (escenas, fondos, cámara)
  render.py             audio + subtítulos + frames -> mp4 (ffmpeg)
  voz.py  sfx.py        voz (edge-tts) y efectos de sonido
  tiktok_web.py         login, subida y lectura de métricas (Playwright)
  ritmo.py              publicación orgánica
  estadisticas.py       gráficos de docs/ (los regenera GitHub Actions)
  galeria.py            imagen con todos los tipos de escena
docs/                   datos.json (anónimo) e img/ (gráficos y galería)
assets/                 fondos/ (clips), sfx/ (sonidos)
.github/workflows/      estadisticas.yml
```

## Avisos

- **Términos de TikTok.** Automatizar la publicación desde el navegador puede ir contra sus términos de servicio. Usalo bajo tu responsabilidad y con tu propia cuenta. El proyecto activa la etiqueta de contenido generado por IA.
- **Contenido ajeno.** Fondos, sonidos y música tienen que ser tuyos o reutilizables.
- **Datos.** Los datos de `docs/datos.json` no incluyen títulos, descripciones ni nombre de cuenta.
- **Sesión.** La sesión de TikTok queda en `state/tiktok_perfil` (ignorada por git). No la subas.

## Licencia

MIT. Ver [LICENSE](LICENSE).
