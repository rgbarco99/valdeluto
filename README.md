# Valdeluto · Retrato de un ahogado

![Portada de Valdeluto](docs/portada.jpg)

Un juego de misterio para el navegador, dibujado como un manga en tinta negra con el rojo como único color.

**[Jugar](https://rgbarco99.github.io/valdeluto/)** · unos 60 minutos · ocho finales · en español · sin instalar nada

## De qué va

1 de noviembre de 1964, Noche de Difuntos. Vera, fotógrafa de muertos, llega al balneario de Valdeluto para hacer un retrato. El edificio está a la orilla de un pantano, y debajo hay un pueblo entero, inundado quince años atrás. Dentro esperan siete personas que se conocen demasiado bien. El dueño ha prometido contarles algo a medianoche.

Desde ahí, la noche depende de lo que explores, de a quién creas y de lo que decidas enseñar.

> **Aviso de contenido:** trata sobre la muerte, el ahogamiento y el suicidio, y contiene destellos. Los destellos se pueden reducir en *Ajustes*.

## Cómo se juega

- **Explora** el balneario en vista cenital, con movimiento libre por 19 escenarios.
- **Interroga** a los siete en escenas de diálogo a modo de viñeta. Lo que preguntas, lo que enseñas y lo que callas cambia lo que te cuentan.
- **Administra el tiempo:** cada conversación y cada registro cuestan minutos, y no da tiempo a todo.
- **Usa el flash:** enseña cosas que a simple vista no se ven, pero las bombillas se acaban.
- **Piensa:** las preguntas del cuaderno se abren según lo que vas descubriendo, y cada respuesta hay que sostenerla con una prueba. Probar suerte cuesta tiempo.

| Acción | Teclado | Táctil |
|---|---|---|
| Moverse | WASD o flechas (Mayús para correr) | Palanca |
| Hablar, examinar, cruzar puertas | E, Intro o Espacio | Botón E |
| Disparar el flash | F | Botón Flash |
| Cuaderno | Q | Botón Cuaderno |
| Plano | P | Botón Plano |
| Ajustes | Esc | Botón Ajustes |

La partida se guarda sola en el navegador. Hace falta un navegador con WebGL.

| | |
|---|---|
| ![Escena de diálogo](docs/dialogo.jpg) | ![Exploración del salón](docs/mapa.jpg) |

## Cómo se ha hecho

La idea, la dirección creativa y las pruebas son de Rubén García Barco. El código, el guion, las ilustraciones y la música se han desarrollado con [Claude](https://claude.ai), la IA de Anthropic, siguiendo esa dirección y corrigiendo versión a versión.

- **Ilustraciones.** No salen de un generador de imágenes. Los escenarios, los objetos y los personajes son modelos 3D que se construyen con scripts de Blender. Un entintador propio lee la profundidad, las normales y la luz de cada render, y dibuja encima la línea, el rayado y la trama. Vera es la excepción: está dibujada en 2D con trazos vectoriales y pasa por el mismo entintador.
- **Sensación de profundidad.** Cada escena lleva su mapa de profundidad, y el juego lo usa para mover los planos con paralaje.
- **Historia.** Está escrita en archivos de texto con un lenguaje propio de condiciones, opciones y efectos. Un compilador los convierte en los 419 nodos del juego y avisa si algo apunta a una pista, una sala o una imagen que no existe.
- **Música y sonido.** No hay archivos de audio: todo se sintetiza en el momento con Web Audio, y la música cambia con lo que ocurre.
- **Pruebas.** Unos scripts juegan noches completas para comprobar que se llega a los ocho finales, cruzan todas las puertas y verifican que se puede llegar a cada objeto. Otro escucha partidas al azar para comprobar que nadie sabe ni dice algo antes de tiempo.

## Tecnologías

| Parte | Tecnología |
|---|---|
| Juego | JavaScript, WebGL, Canvas 2D, Web Audio, HTML y CSS. Sin motor, sin librerías y sin servidor |
| Compilador de la historia | Node.js |
| Ilustraciones | Python, Blender (`bpy`), OpenCV, NumPy y Cairo |
| Pruebas | Playwright y Node.js |
| Publicación | GitHub Pages, con un workflow que se lanza en cada push a `main` |

## Estructura

> `story/`, `src/story.js` y `src/data.js` cuentan la historia entera. Mejor jugar antes de abrirlos.

```
index.html     página del juego
src/           motor, vista WebGL, audio, estilos y datos
assets/        ilustraciones y mapas ya generados
story/         guion
build/         compilador del guion y pruebas
art/           scripts que generan las ilustraciones
licenses/      licencias de las tipografías
```

## Desarrollo

El juego es estático, pero necesita un servidor local porque el navegador no deja cargar las texturas desde un archivo suelto:

```bash
python3 -m http.server 8000     # http://localhost:8000
```

```bash
node build/compile.mjs          # story/*.txt -> src/story.js
python3 build/assets.py         # mapas y caras -> src/assets.js

# Pruebas (Python + Playwright; CHROME es opcional y apunta a tu Chrome)
python3 build/t_paths.py all    # los ocho finales
python3 build/t_order.py 20     # nadie sabe nada antes de tiempo
python3 build/t_doors.py        # todas las puertas
node build/t_reach.mjs          # todo es alcanzable
```

Para volver a generar ilustraciones hacen falta `bpy`, `opencv-python`, `numpy` y `cairocffi`, además del código fuente de [MakeHuman](https://github.com/makehumancommunity/makehuman) para los cuerpos:

```bash
cd art
MAKEHUMAN=/ruta/a/makehuman/makehuman python3 clues.py correa
```

## Propiedad intelectual

© 2026 Rubén García Barco. Todos los derechos reservados.

El código, la historia, los personajes, los textos, las ilustraciones y la música se publican aquí para que puedas jugar y ver cómo están hechos. No tienen una licencia abierta: si quieres copiarlos, modificarlos, redistribuirlos o usarlos en otro proyecto, pide permiso antes. Enlazar el juego, hacer capturas y grabar partidas no necesita permiso.

El material de terceros conserva su propia licencia:

| Material | Uso | Licencia |
|---|---|---|
| [Comic Neue](https://github.com/crozynski/comicneue) | Diálogos | [SIL OFL 1.1](licenses/ComicNeue-OFL.txt) |
| [Grenze Gotisch](https://github.com/Omnibus-Type/Grenze-Gotisch) | Títulos | [SIL OFL 1.1](licenses/GrenzeGotisch-OFL.txt) |
| [Reggae One](https://github.com/fontworks-fonts/Reggae) | Onomatopeyas | [SIL OFL 1.1](licenses/ReggaeOne-OFL.txt) |
| Special Elite | Reloj y documentos | [Apache 2.0](licenses/SpecialElite-Apache-2.0.txt) |
| Malla base de [MakeHuman](https://github.com/makehumancommunity/makehuman) | Cuerpos de los modelos 3D | CC0 1.0 |

Las tipografías van incrustadas en `src/fonts.css`, en versiones reducidas.

Valdeluto, sus habitantes y los hechos que se cuentan son ficticios. Cualquier parecido con personas o lugares reales es casual.

## Autor

Rubén García Barco · [Portfolio](https://rgbarco99.github.io) · [LinkedIn](https://www.linkedin.com/in/rgbarco)
