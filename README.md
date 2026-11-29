# Mayores imperios de la historia

*English: an interactive map and timeline of 26 of the largest empires in history, from the Achaemenids to the end of the Portuguese Empire in 1999. The page is available in Spanish and English.*

Página interactiva con un mapa del mundo y una línea temporal para explorar 26 grandes imperios, desde el aqueménida (550 a. C.) hasta la entrega de Macao (1999): cómo crecen, cuándo alcanzan su máxima extensión, cómo se derrumban y con qué otros imperios coincidieron.

**Ver la página:** https://kklykov.github.io/imperios/

## Qué se puede hacer

- Reproducir, pausar, avanzar y retroceder el tiempo (±1 / ±10 años) a velocidades de 2 a 100 años por segundo, o saltar a un año concreto.
- Arrastrar sobre los carriles de la línea temporal: cada imperio es una franja que se ensancha con su superficie.
- Abrir la ficha de cada imperio: fechas, capital, superficie en el mapa frente al máximo estimado, fase, causas de la caída y sus hitos principales, ubicados en el mapa. Su gráfica de superficie es una línea temporal propia: se puede arrastrar (o usar las flechas del teclado) para avanzar año a año dentro de la vida de ese imperio, y mueve también la línea temporal general.
- «Recorrer su historia» reproduce solo la vida de un imperio, encuadrado en el mapa.
- En el móvil, el mapa ocupa toda la pantalla y no hay scroll: abajo quedan la tarjeta del imperio elegido y la línea temporal (la tirita superior despliega todos los carriles); la ficha (Resumen / Hitos) y las Opciones se abren como hojas que suben desde abajo y se cierran tocando fuera o deslizándolas hacia abajo.
- **Visitas guiadas**: seis recorridos narrados (Roma, Alejandro, los mongoles, 1492–1600, China de los Han a los Qing y el mundo en 1683). El mapa y el tiempo se mueven solos; se avanza paso a paso o en modo automático.
- **¿Quién gobernó aquí?**: con el botón de la diana, toca cualquier punto del mapa y verás qué imperios lo controlaron y cuándo, con una mini línea temporal; cada periodo lleva a ese momento.
- **Comparar tamaño**: desde la ficha, una silueta del imperio que se puede arrastrar por el mapa conservando su tamaño real (se rota sobre la esfera, así que se deforma como lo haría el propio mapa).
- **Clasificación del año**: los imperios presentes ordenados por superficie, que se reordenan al avanzar el tiempo (en el móvil, los chips superiores van ordenados y muestran la superficie).
- **Capitales**: un marcador cuadrado en la capital de cada imperio, que cambia cuando se traslada (Roma → Mediolanum → Rávena, Moscú → San Petersburgo…).
- **Hitos con tipo y filtro**: cada hito es de un tipo (guerras y conquistas, política, cultura y ciencia, exploración y comercio, crisis y revueltas), con su icono en el mapa, la lista, los avisos y las ventanas. La fila «Hitos» (en el móvil, dentro de Opciones) filtra qué tipos se muestran; el filtro se aplica también a «Pausar en cada hito» y se recuerda entre visitas.
- **Más contexto**: tres hitos clave por imperio tienen un texto ampliado («Leer más» en la lista y en la ventana del mapa), y cada hito enlaza a Wikipedia en el idioma de la página (al artículo correspondiente o, si no lo hay, a la búsqueda).
- **Relaciones**: en la ficha, enlaces a predecesores, sucesores, rivales y contactos que llevan a ese imperio en el año adecuado.
- **Enlaces a un momento**: la dirección guarda imperio, año e idioma (`?e=roma&y=117&lang=es`) y el botón «Copiar enlace» de la ficha la copia (en el móvil abre el menú de compartir).
- Atajos de teclado: barra espaciadora (reproducir/pausar), flechas (±1 año), Mayús + flechas (±10 años).
- En español y en inglés: botón ES | EN en la cabecera. Por defecto usa el idioma del navegador y recuerda la elección; también se puede forzar con `?lang=es` o `?lang=en` en la dirección.

Imperios incluidos: aqueménida, Alejandro Magno, maurya, Roma (república e imperio), parto, Han, sasánida, gupta, bizantino, Tang, omeya, abasí, carolingio, jemer, mongol, Mali, otomano, portugués, azteca (Triple Alianza), inca, español, mogol, colonial francés, ruso (zarato e imperio), británico y Qing.

## Archivos

| Archivo | Contenido |
| --- | --- |
| `index.html` | La página: estilos, lógica y datos estructurales de cada imperio (fechas, colores, fases, coordenadas y tipo de los hitos). |
| `es.json`, `en.json` | Todos los textos en cada idioma: interfaz, fichas, fases e hitos (en el mismo orden que en `index.html`). Cada hito es `[título, descripción, texto ampliado, artículo de Wikipedia]`; los dos últimos son opcionales. Para añadir un idioma basta con traducir uno de estos archivos y añadir su código a `LANGS` y al selector. |
| `imperios.json` | Fronteras de cada imperio en sus años clave (TopoJSON, objeto `keyframes`, propiedades `e` = imperio, `y` = año, `a` = superficie en miles de km²). |
| `land.json` | Contorno de los continentes (Natural Earth 1:110m vía `world-atlas`). |
| `scripts/build.py` | Script que genera las fronteras a partir de las fuentes. |

La página es estática: basta con servir la carpeta (por ejemplo, `python3 -m http.server`) o publicarla en GitHub Pages desde la rama `main`. D3 y topojson-client se cargan desde jsDelivr.

## Fuentes y limitaciones

- Fronteras: [historical-basemaps](https://github.com/aourednik/historical-basemaps) de André Ourednik (GPL-3.0) y [Natural Earth](https://www.naturalearthdata.com/) (dominio público), con reconstrucciones propias para los años en que no hay mapa o el mapa es incoherente (conquistas de Alejandro, primeros años de los mongoles, inicios otomano, inca y azteca, ocupaciones de Cosroes II, imperios coloniales portugués y francés sobre fronteras actuales, descolonización británica, etc.). Entre dos mapas clave, la transición se interpola.
- La superficie «en el mapa» se mide sobre esos polígonos e incluye territorios reclamados o tributarios, por lo que puede diferir del máximo estimado por los historiadores (Taagepera, Turchin y otros), que se muestra aparte.
- Los imperios coloniales (español, portugués, francés y británico) se dibujan en buena parte sobre fronteras actuales, de modo que en algunos años exageran el territorio realmente controlado; Brasil, por ejemplo, aparece con su extensión actual desde mediados del siglo XVIII.
- Las fronteras son aproximadas y las fechas antiguas, orientativas.

### Regenerar las fronteras

```bash
pip install shapely pyproj
npm i world-atlas@2 topojson-client@3 mapshaper@0.6
# convertir countries-50m y land-50m de world-atlas a GeoJSON (countries-50m.geojson, land-50m.geojson) en WORK_DIR
HB_DIR=ruta/a/historical-basemaps/geojson WORK_DIR=. python3 scripts/build.py
npx mapshaper keyframes.geojson -simplify dp interval=4000 keep-shapes \
  -filter-islands min-area=150km2 -o format=topojson quantization=60000 imperios.json
```

## Licencia

GPL-3.0 (véase `LICENSE`), porque `imperios.json` deriva de los datos de historical-basemaps.
