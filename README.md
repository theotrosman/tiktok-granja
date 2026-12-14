# tiktok-granja

Canal de matemática con animaciones y humor vulgar rioplatense, automático de punta a punta.

- **Guion:** Groq escribe un video por tema (40 temas) con un hook bizarro, una escena animada por idea y chistes guarangos. Una segunda pasada de Groq revisa que la matemática sea correcta.
- **Animación:** motor propio en `granja/animacion.py`, sin servicios externos. Estilo de la casa: pizarrón oscuro con tiza neón que "hierve", símbolos flotando, flash entre escenas y un profe que mueve la boca cuando habla. Tipos de escena: texto grande, ecuaciones paso a paso, gráficos de funciones (con área bajo la curva), contadores, figuras geométricas y listas.
- **Voz y subtítulos:** edge-tts (gratis, voz argentina), subtítulos palabra por palabra con la palabra actual resaltada.
- **Música:** lo-fi generado por código, sin derechos de autor.
- **Subida:** desde el navegador con Playwright, sin API de TikTok.

## Instalación

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m playwright install chromium
cp .env.example .env   # completá GROQ_API_KEY
```

ffmpeg viene incluido vía `imageio-ffmpeg`.

## Uso

```bash
.venv/bin/python main.py ejemplo   # video de ejemplo (integrales), sin Groq ni TikTok
.venv/bin/python main.py probar    # un video con Groq en out/cola, sin subir
.venv/bin/python main.py login     # iniciás sesión en TikTok a mano, una sola vez
.venv/bin/python main.py correr    # automático: un video cada INTERVALO_MIN minutos
```

## Sobre el login

`main.py login` abre Chromium en tiktok.com. Iniciás sesión vos, con tus datos, en esa ventana (incluido el captcha si aparece). La contraseña no pasa por el código ni se guarda; solo quedan las cookies de la sesión en `state/tiktok_perfil/`, que no se sube a git.

## Cosas a tener en cuenta

- Automatizar la web de TikTok va contra sus condiciones de uso y la cuenta puede sancionarse. Además, TikTok cambia la página seguido: si un paso falla, queda una captura en `out/error_subida.png` y hay que ajustar los selectores de `granja/tiktok_web.py`.
- 96 videos por día de contenido repetitivo suele marcarse como spam. Si la cuenta importa, subí `INTERVALO_MIN`.
- El audio con mucha grosería puede perder alcance o recomendación en TikTok.
- Agregá animaciones nuevas en `granja/animacion.py` (funciones `esc_*`) y listalas en `ESCENAS` y en el prompt de `granja/guion_mate.py`.
