+++
title = "Cómo publicar tu texto en el GLiB"
slug = "contribuir"
date = 2025-02-14T10:52:00-01:00
description = "Instrucciones para publicar un texto en el GLiB"
+++

Muchas gracias por interesarte en compartir tu texto en el sitio del Grupo
Linuxero del Bajío.

El [GLiB](https://glib.org.mx) es un sitio web para compartir información sobre
*Software Libre* y tecnología en general, orientado a la gente del [Bajío
mexicano](https://es.wikipedia.org/wiki/Baj%C3%ADo_(M%C3%A9xico)). Es, en su
mayoría, HTML estático: ya no es el manejador de contenidos (CMS) en PHP que
usábamos antes. Los textos se escriben en
[Markdown](https://www.markdownguide.org/getting-started/), un formato de texto
plano más fácil de usar y de convertir a diferentes formatos.

Los textos en Markdown se convierten a HTML con
[Zola](https://www.getzola.org/), un [generador de sitios
estáticos](https://es.wikipedia.org/wiki/Generador_de_sitios_est%C3%A1ticos) muy
eficiente.

Para contribuir se usa el mismo procedimiento que en el desarrollo de software
libre: el sistema de control de versiones
[Git](https://git-scm.com/book/es/v2), con
[GitHub](https://github.com/gliborgmx/static-glib) como servidor principal.
GitHub también genera y despliega las páginas HTML de manera automática cuando
se integra un cambio en el repositorio principal.

Para facilitar la creación de un artículo nuevo, el repositorio incluye el
script
[`scripts/crear_articulo.py`](https://github.com/gliborgmx/static-glib/blob/main/scripts/crear_articulo.py),
que prepara el archivo con sus metadatos y las operaciones iniciales de `Git`.
Esta guía explica su uso y, como alternativa, el procedimiento manual.

Aprender a usar `Markdown` y `Git` puede parecer difícil, sobre todo para
quienes empiezan. Sin embargo, los animamos a verlo como una oportunidad para
aprender herramientas indispensables hoy en día en el desarrollo de software.

<!-- more -->

## Crear una cuenta en GitHub

Si no tienes una cuenta en GitHub, lo primero es [crear
una](https://docs.github.com/es/get-started/start-your-journey/creating-an-account-on-github).
Es gratis.

La necesitas porque para contribuir usamos el mecanismo de [pull
requests](https://docs.github.com/es/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/about-pull-request-reviews):
una forma de proponer cambios para que sean revisados, integrados y
desplegados. Este mecanismo requiere una copia del repositorio en GitHub.

## Bifurcar el repositorio original

Con tu cuenta de GitHub puedes hacer una copia *personal* (o bifurcación) del
[repositorio del sitio del
GLiB](https://github.com/gliborgmx/static-glib), conocida como
[fork](https://docs.github.com/es/pull-requests/collaborating-with-pull-requests/working-with-forks/fork-a-repo).

1. Ve a <https://github.com/gliborgmx/static-glib>.
2. Oprime el botón `Fork`.

Con esta copia puedes hacer todos los cambios que quieras, pero no se publicarán
en el sitio hasta que sean integrados en el repositorio original. Puedes jugar
con ella cuanto quieras.

<!-- pyml disable-next-line line-length-->
{{ <figure page src="fork.png" alt="Captura de pantalla para copiar el repositorio original" /> }}

Recuerda que tu copia personal tendrá una dirección con esta forma (reemplaza
`<usuario>` por tu nombre de usuario en GitHub):
`https://github.com/<usuario>/static-glib`.

## Clonar tu repositorio

Estos pasos pueden evitarse usando directamente la interfaz web de GitHub, pero
este texto no documenta esa opción; consideramos que el usuario puede
descubrirla por su cuenta.

Para empujar tus cambios locales a tu repositorio personal en GitHub se necesita
el protocolo [SSH](https://es.wikipedia.org/wiki/Secure_Shell), así que primero
debes [añadir claves SSH a tu cuenta de
GitHub](https://docs.github.com/es/authentication/connecting-to-github-with-ssh/adding-a-new-ssh-key-to-your-github-account).
Después puedes clonar tu repositorio en tu computadora.

Para conocer la dirección SSH, haz clic en el botón `Code` y clona tu
bifurcación:

```bash
git clone git@github.com:<usuario>/static-glib.git
cd static-glib
```

<!-- pyml disable-next-line line-length-->
{{ <figure page src="clone.png" alt="Captura de pantalla con el URL para usar Git con SSH" /> }}

La siguiente videografía muestra cómo clonar tu repositorio y revisar su
estado inicial:

{{ <asciinema page file="clone.cast" id="clone" /> }}

## Preparar el entorno

El script está escrito en [Python](https://es.wikipedia.org/wiki/Python) y se
ejecuta con [`uv`](https://docs.astral.sh/uv/). Necesitas:

+ `Git`, para clonar el repositorio y enviar tus cambios.
+ `Python` 3.12 o posterior.
+ `uv`, el administrador de entornos y dependencias de Python.

Si no tienes `uv`, instálalo siguiendo su
[guía de instalación](https://docs.astral.sh/uv/getting-started/installation/).
Dentro del repositorio, instala las dependencias con `uv sync`.

Para ver el sitio mientras escribes, ejecuta `./zola serve`. El sitio estará
disponible en `http://127.0.0.1:1111`.

## Activar pre-commit (opcional)

[pre-commit](https://pre-commit.com/) es un [punto de enganche de
Git](https://git-scm.com/book/es/v2/Personalizaci%C3%B3n-de-Git-Puntos-de-enganche-en-Git)
que ayuda a validar los cambios.

Cuando se abre un *pull request*, los cambios pasan por una validación
automática de:

1. Ortografía, usando [Hunspell](https://es.wikipedia.org/wiki/Hunspell) con un
   diccionario local.
2. Formato de Markdown, validado de manera estricta.
3. Que el artículo no esté en borrador (`draft = true`).
4. Que Zola genere el sitio web correctamente.

Estas validaciones remotas no son inmediatas y pueden ser frustrantes. Por eso
puedes ejecutar las mismas validaciones de manera local y automática al
integrar tus cambios. Para habilitarlas, instala el punto de enganche con
`uv run pre-commit install`.

## Crear tu artículo con el script

Desde la raíz del repositorio, ejecuta:

```bash
uv run scripts/crear_articulo.py --title "Título del artículo" --tema articulos
```

El script crea el artículo y lo abre en tu editor predeterminado. Durante su
ejecución:

1. Genera un identificador con la fecha y hora actuales (`%Y%m%d%H%M%S`) y un
   número aleatorio de tres dígitos, como el que usaba GeekLog.
2. Crea `content/<slug>/index.md`, de modo que las imágenes y otros recursos del
   artículo se guarden en el mismo directorio.
3. Salvo que uses `--no-git`, actualiza las referencias remotas, guarda cambios
   sin confirmar con `git stash`, cambia a `main`, ejecuta `git pull`, crea una
   rama a partir del título y restaura los cambios guardados.
4. Escribe el *front matter* con título, `slug`, fecha, `draft = true` y las
   taxonomías `autor` y `tema`.
5. Abre el archivo en tu editor, salvo que uses `--no-edit`.

Por omisión el artículo queda en borrador (`draft = true`). Para publicarlo usa
`--no-draft` al crearlo, o cambia `draft` a `false` en el archivo; la
integración continua rechaza artículos en borrador.

El autor se obtiene con `git config user.name`. Si no es el que quieres
publicar, usa `--author "Nombre completo"`.

Opciones del script:

+ `--title`, `-t`: título del texto.
+ `--tema`, `-T`: tema obligatorio: `anuncios`, `articulos`, `educacion`,
  `noticias`, `glib`, `preguntas` o `seguridad`.
+ `--date`, `-d`: fecha de publicación (`AAAA-MM-DD`); por omisión, la fecha y
  hora actuales.
+ `--author`, `-a`: nombre completo de quien escribe.
+ `--no-draft`: crea el artículo con `draft = false`.
+ `--no-edit`: no abre el editor.
+ `--output-dir`, `-o`: directorio de salida; por omisión, `content`.
+ `--no-git`: omite las operaciones de `Git`; útil para pruebas.
+ `--help`: muestra la ayuda completa.

La siguiente videografía muestra cómo crear un artículo con el script y
editarlo con `vim`:

{{ <asciinema page file="edit.cast" id="edit" first={false} /> }}

### Metadatos del artículo

El *front matter* se escribe en `TOML` entre líneas `+++`. Sus campos principales
son:

+ `title`: título del texto.
+ `slug`: nombre que aparece en la URL; coincide con el del directorio.
+ `date`: fecha en formato
  [RFC3339](https://datatracker.ietf.org/doc/html/rfc3339), por ejemplo
  `2025-02-14T10:52:00-01:00`.
+ `draft`: `true` para borrador y `false` cuando está listo para revisión.
+ `[taxonomies]`: `autor`, lista con el nombre completo de quien escribe, y
  `tema`, lista con el tema del artículo.
+ `[extra]`: sección opcional para campos adicionales, como `og_image`.

Consulta más en la [documentación de
Zola](https://www.getzola.org/documentation/content/page/). Guarda las imágenes
y recursos en `content/<slug>/` y enlaza cada uno con una ruta relativa, por
ejemplo `![Descripción](imagen.png)`.

### Crear el artículo sin el script

Si prefieres crear el archivo manualmente, usa también
`content/<slug>/index.md`, con el `slug` formado por la fecha y hora
(`%Y%m%d%H%M%S`) y un número aleatorio de tres dígitos. El archivo debe comenzar
con un *front matter* como este:

```toml
+++
title = "Título del artículo"
slug = "20250214105200123"
date = "2025-02-14T10:52:00-01:00"
draft = false

[taxonomies]
autor = ["Nombre completo del autor"]
tema = ["articulos"]
+++
```

## Integrar y empujar tus cambios

El script ya creó una rama a partir del título y cambió a ella. Revisa el
estado y confirma el cambio:

```bash
git status
git add content/<slug>/index.md
git commit -m "artículo: Título del artículo" -m "Breve resumen del texto"
git push -u origin <nombre-de-la-rama>
```

Si usaste `--no-git`, crea primero una rama con
`git switch -c <nombre-de-la-rama>`. Consulta la rama actual con
`git branch --show-current`.

La siguiente videografía muestra cómo confirmar y empujar los cambios:

{{ <asciinema page file="push.cast" id="push" first={false} /> }}

## Abrir pull request

Para solicitar que los administradores integren y publiquen tus cambios, abre un
*pull request* desde la página de GitHub de tu *fork*.

<!-- pyml disable-next-line line-length-->
{{ <figure page src="pull.png" alt="Captura de pantalla para crear un pull request" /> }}

<!-- pyml disable-next-line line-length-->
{{ <figure page src="pull-2.png" alt="Captura de pantalla para confirmar el pull request" /> }}

Se ejecutarán las validaciones automáticas (ortografía, formato Markdown, que
el artículo no sea borrador y que Zola genere el sitio) y las manuales de los
administradores, quienes integrarán los cambios al repositorio original y los
publicarán.

## Conclusiones

Publicar en el sitio del GLiB exige aprender a usar `Markdown`, `Git` y algunas
herramientas de línea de comandos. El script `scripts/crear_articulo.py` reduce
buena parte del trabajo repetitivo, y estamos convencidos de que así mejorará
la calidad de los artículos y el conocimiento técnico de nuestros colaboradores.

<!-- Imagen sugerida: una persona frente a una terminal ejecutando
scripts/crear_articulo.py para crear un artículo, con el logotipo del GLiB y un
árbol de ramas de Git al fondo. -->
