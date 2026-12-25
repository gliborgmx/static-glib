+++
title = "Otra puerta trasera: anacron"
slug = "20261225071538486"
date = "2026-12-25T07:15:41.439356+01:00"
[taxonomies]
autor = ["Víctor Manuel Jáquez Leal"]
tema = ["seguridad"]
+++

Para infiltrarse en mil servidores no hace falta atacar mil servidores: basta
con atacar un solo programa que todos ellos instalan. Esa es la lógica de los
ataques a la [cadena de
suministro](https://en.wikipedia.org/wiki/Supply_chain_attack), y es justo lo
que alguien intentó con `anacron`. El 23 de diciembre de 2026, ingenieros de
Google que auditaban paquetes de [Debian](https://es.wikipedia.org/wiki/Debian)
encontraron en este programa una [puerta
trasera](https://es.wikipedia.org/wiki/Puerta_trasera) que llevaba cerca de un
año escondida a plena vista.

`anacron` es el primo cumplidor de
[`cron`](https://es.wikipedia.org/wiki/Cron_(Unix)): se ejecuta con permisos de
[superusuario](https://es.wikipedia.org/wiki/Superusuario) y se encarga de que
las tareas programadas que quedaron pendientes mientras la computadora estaba
apagada se realicen tarde o temprano. Trabaja de madrugada, en silencio, sin que
nadie le preste atención. Un escondite perfecto.

![Oficina de correos nocturna: entre cientos de cajas idénticas, una sola lleva
un sello apenas visible](oficina-de-correos-nocturna.svg)

## El arreglo que era el ataque

La puerta trasera llegó en un
[`commit`](https://salsa.debian.org/debian/anacron/-/commit/2ae4c0027845700e4ac8a9031c1804a0b318c8eb)
al paquete de Debian que prometía corregir el [fallo
1120956](https://bugs.debian.org/cgi-bin/bugreport.cgi?bug=1120956). El detalle:
el fallo lo reportó la misma persona que escribió el arreglo. El parche agrega
soporte para verificar los hashes de los archivos de `anacron` y, escondida
entre ese código nuevo, la puerta trasera.

En el archivo `readtab.c` se agregó una lista de mensajes de error. Uno de ellos
no es un mensaje: es una cadena de texto que parece basura, pero que,
decodificada en [`base64`](https://es.wikipedia.org/wiki/Base64), contiene el
[`SHA-256`](https://es.wikipedia.org/wiki/SHA-2) de un archivo que solo el
atacante conoce.

Cada vez que se ejecuta, `anacron` busca en `/tmp` un archivo con un nombre
predecible: `anacron-` seguido de siete caracteres derivados de la hora del
sistema. Si el archivo existe, mide exactamente `4096` bytes y su `SHA-256`
coincide con el hash escondido, el programa toma su contenido, lo trata como el
comando que envía el correo y lo ejecuta con permisos de `root`.

Para no delatarse, el trabajo malicioso queda fuera de los registros: dos ciclos
que imprimen la lista de tareas fueron alterados para detenerse justo antes de
mostrarlo. Un cambio de una línea en cada ciclo, fácil de confundir con una
optimización.

Solo sirve para un único `payload`, cuyo hash es el que viaja escondido en el
mensaje de error. Los investigadores no saben qué contiene, pero sospechan que
es un `stager`: un programa pequeño cuya única misión es descargar y ejecutar el
código malicioso de verdad. Para comprobar el mecanismo, sustituyeron el hash
por el de un archivo propio que ejecutaba `id > /tmp/backdoor`; al dispararlo,
el resultado fue `uid=0(root) gid=0(root) groups=0(root)`.

Las versiones afectadas van de la `2.3-46` a la `2.3-53`, que son las de las
ramas `forky` y `sid` de Debian; `bookworm` y `trixie` no. En el [rastreador de
seguridad de
Debian](https://security-tracker.debian.org/tracker/source-package/anacron) ya
aparece la corrección, la versión `2.3-53.1`. Quien administre máquinas con
`forky` o `sid` debería actualizarlas de inmediato: la versión corregida ya está
disponible en los repositorios. El aviso completo, con la prueba de concepto,
está en [la lista
oss-security](https://www.openwall.com/lists/oss-security/2026/12/24/12).

## La cadena de suministro

Un ataque a la cadena de suministro no ataca directamente a la víctima, sino a
alguno de los eslabones de los que depende: una biblioteca, un paquete, un
repositorio, un servidor de compilación o, sobre todo, las personas que los
mantienen. Quien controla un eslabón controla todo lo que fluye por él; si el
paquete llega contaminado a la distribución, la distribución lo reparte, bien
firmado y con toda su reputación, a millones de computadoras.

La forma más antigua es la confianza ganada: alguien se gana, con trabajo
paciente y legítimo, los permisos de un proyecto y, un día, los usa mal. Es el
caso de `xz`: durante años, un colaborador llamado Jia Tan cultivó la confianza
del mantenedor hasta obtener el derecho de liberar versiones, y en ellas
viajaba una puerta trasera para
[`OpenSSH`](https://es.wikipedia.org/wiki/OpenSSH). Lo contamos en [Cómo poner
una puerta trasera en SSH](@/202403311516.md). El caso de `anacron` va un paso
más allá: la misma persona que reporta el fallo propone el arreglo envenenado.
¿Quién sospecha de quien te trae el problema y, junto con él, su solución?

Otra vía es el engaño con los nombres: en registros como `PyPI` o `npm` se
publican paquetes con nombres casi idénticos a los populares, el
[`typosquatting`](https://en.wikipedia.org/wiki/Typosquatting), o versiones
falsas con el mismo nombre que las privadas de una empresa, la confusión de
dependencias. También se roban cuentas y llaves: quien firma las versiones con
una llave robada publica código malicioso con una firma legítima. Y a veces el
eslabón atacado es la herramienta: el compilador, el instalador o el servidor de
[integración continua](https://es.wikipedia.org/wiki/Integraci%C3%B3n_continua),
como en el caso de [SolarWinds](https://es.wikipedia.org/wiki/SolarWinds), donde
el ataque entró por el sistema de compilación de la empresa y se repartió a
miles de clientes.

Son ataques difíciles de ver porque el código malicioso llega mezclado con
cambios legítimos: quien revisa busca errores, no intenciones, y un arreglo a un
fallo real es la coartada perfecta. En `anacron`, la cadena en `base64` parecía
un descuido más entre mensajes de error.

La defensa no es una receta única, sino una serie de costumbres: verificar
firmas y hashes (irónico, la puerta trasera se escondió en el código que
verificaba hashes), repartir los permisos de mantenimiento entre varias
personas, auditar los cambios de los colaboradores nuevos, [compilar de manera
reproducible](https://en.wikipedia.org/wiki/Reproducible_builds) y actualizar
pronto cuando la distribución publica una corrección. El software libre no es
inmune a esto; es, de hecho, un campo de batalla. Pero su apertura es también su
mejor defensa: la puerta trasera de `anacron` no la encontró un antivirus, la
encontró un grupo de ingenieros que, del otro lado del mundo, revisaban paquetes
de Debian por costumbre.

Referencias:

* [backdoor in upstream anacron since Dec
  2025](https://www.openwall.com/lists/oss-security/2026/12/24/12)
* [Commit con la puerta trasera en
  salsa.debian.org](https://salsa.debian.org/debian/anacron/-/commit/2ae4c0027845700e4ac8a9031c1804a0b318c8eb)
* [Fallo 1120956 en el sistema de errores de
  Debian](https://bugs.debian.org/cgi-bin/bugreport.cgi?bug=1120956)
* [Rastreador de seguridad de Debian:
  anacron](https://security-tracker.debian.org/tracker/source-package/anacron)

<!-- Recomendación de imagen: una oficina de correos nocturna en blanco y
negro; un solo empleado revisa paquetes bajo una lámpara y, entre cientos de
cajas idénticas, una lleva un sello apenas visible. -->
