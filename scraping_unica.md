# Scraping de UNICA

## Qué se hará

Se construirá un scraper para recorrer la web de la UNICA, descubrir enlaces internos del dominio unica.cu, extraer texto limpio por página, calcular checksum SHA256 y guardar el material en PostgreSQL para su posterior limpieza, chunking e indexación.

## Por qué se hace

El objetivo es convertir el contenido público de la universidad en una base de conocimiento estructurada para un chatbot RAG. El scraping es la entrada de datos del sistema: sin una captura fiable de las páginas, no habrá contenido útil para la búsqueda semántica ni para las respuestas del bot.

## Resultado esperado

- Lista de URLs internas detectadas automáticamente.
- Texto limpio de cada página.
- Registro de cada página en FUENTES_WEB con su checksum.
- Documentos listos para limpieza y segmentación.
- Base para detectar cambios futuros en el sitio.

## Problemas posibles

- Páginas con JavaScript que no renderizan bien con Requests + BeautifulSoup.
- Bloqueos temporales o rate limiting.
- Contenido duplicado, menús repetidos o páginas vacías.
- Enlaces rotos, redirecciones o timeouts.
- Cambios en la estructura HTML de la web.
- Riesgo de recoger contenido no deseado si no se filtran bien los enlaces internos.

## Herramientas no-code útiles

Estas herramientas pueden servir para prototipar o comparar resultados sin programar tanto:

- ParseHub
- Octoparse
- Browse AI
- Apify
- WebScraper.io

## Criterio de aceptación

El scraping se considerará útil si logra cubrir páginas relevantes de unica.cu, detectar duplicados por checksum y dejar texto limpio suficiente para la fase de limpieza e indexación.
