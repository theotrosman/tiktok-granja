# tiktok-granja

Granja de contenido automática: Groq escribe historias estilo Reddit (a veces contadas por personajes recurrentes), edge-tts las narra, y ffmpeg arma el video vertical con fondo "satisfying", tarjeta de Reddit, subtítulos palabra por palabra y música lo-fi. Sube uno cada 15 minutos a TikTok.

## Instalación

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cp .env.example .env   # y completá las claves
```

ffmpeg viene incluido vía `imageio-ffmpeg`, no hace falta instalarlo.

## Uso

```bash
.venv/bin/python main.py probar      # genera un video en out/cola sin subir nada
.venv/bin/python main.py autorizar   # login de TikTok, una sola vez
.venv/bin/python main.py correr      # automático: un video cada INTERVALO_MIN minutos
```

## Claves necesarias (`.env`, nunca se sube a git)

| Clave | Dónde |
|---|---|
| `GROQ_API_KEY` | console.groq.com/keys (gratis) |
| `PEXELS_API_KEY` | pexels.com/api (gratis). Descarga sola fondos "satisfying" libres de derechos |
| `TIKTOK_CLIENT_KEY` / `TIKTOK_CLIENT_SECRET` | developers.tiktok.com, app con productos Login Kit + Content Posting API. Redirect URI: `http://localhost:8765/callback` |

## Limitaciones a tener en cuenta

- **Auditoría de TikTok:** hasta que TikTok audite tu app, la API solo publica en `SELF_ONLY` (privado). Para público hay que pasar la auditoría y poner `TIKTOK_PRIVACIDAD=PUBLIC_TO_EVERYONE`.
- **Cadencia:** 96 videos por día de contenido sintético repetitivo es el patrón que TikTok suele marcar como spam. Si la cuenta importa, subí `INTERVALO_MIN` (por ejemplo 60-120).
- Los videos se suben con la etiqueta de contenido generado por IA (`TIKTOK_AIGC=1`), que TikTok exige.
- Sin `PEXELS_API_KEY` ni videos en `assets/backgrounds/`, el fondo es un degradé animado. También podés tirar tus propios `.mp4` verticales ahí.
- La música se genera por código (lo-fi suave), sin derechos de autor. Podés sumar tus pistas en `assets/music/`.
