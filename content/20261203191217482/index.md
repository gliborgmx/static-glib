+++
title = "Criptografía poscuántica: la transición se adelantó"
slug = "20261203191217482"
date = "2026-12-03T19:12:21.063146+01:00"
[taxonomies]
autor = ["Víctor Manuel Jáquez Leal"]
tema = ["articulos"]
[extra]
og_image = "reloj-arena-poscuantica.png"
+++

Un ladrón de secretos no siempre tiene prisa. Puede grabar hoy una conexión
cifrada, archivarla en un disco y esperar años: si algún día la matemática que
la protege se debilita, leerá de golpe todo lo acumulado. La estrategia se llama
en inglés `harvest now, decrypt later`, cosechar ahora y descifrar después, y es
la razón de fondo de la urgencia que sacudió a la criptografía esta semana. El
1 de diciembre de 2026 la [Agencia de Seguridad
Nacional](https://es.wikipedia.org/wiki/Agencia_de_Seguridad_Nacional) de
Estados Unidos, la NSA, publicó un aviso con una palabra que casi nunca emplea:
*inmediata*. Pide acelerar de inmediato la transición a la [criptografía
poscuántica](https://es.wikipedia.org/wiki/Criptograf%C3%ADa_postcu%C3%A1ntica).
¿Qué pasó y por qué importa?

![La transición poscuántica](reloj-arena-poscuantica.png)

## El aviso y su lectura

El aviso se acompaña de una declaración conjunta de la Oficina del Director
Nacional Cibernético de Estados Unidos (ONCD), la NSA y la CISA, la agencia
estadounidense de ciberseguridad e infraestructura. El texto admite
que empresas de inteligencia artificial compartieron con el gobierno
descubrimientos recientes que afectan la seguridad de algunos sistemas
criptográficos en uso, pero no dice cuáles. Para leer entre líneas, el
criptógrafo Filippo Valsorda publicó un análisis el 2 de diciembre con una
conclusión clara: las curvas elípticas de 256 bits (`P-256`, `X25519`,
`Ed25519`) probablemente están rotas o debilitadas; `RSA` y `P-384` sirven como
puente temporal; y `ML-KEM` y `ML-DSA`, los algoritmos postcuánticos
estandarizados por el `NIST`, siguen en pie y hay que adoptarlos cuanto antes.

La pista más reveladora está en el inventario que pide el aviso: señalar los
sistemas que usen curvas distintas de `P-384` o `P-521` y firmas `EdDSA`. Por
exclusión, eso apunta a `P-256` y a `Ed25519`, y a su pariente `Curve25519`. En
cambio, el aviso no llama la atención sobre `RSA`. Para las autoridades de
certificación propone como parches `RSA` de 3072 bits o `P-384`, y autoriza el
intercambio híbrido `X25519MLKEM768` (RFC 10024), que la propia NSA había mirado
con recelo. Traducción libre: salgan ya de las curvas de 256 bits.

## La matemática detrás

¿De dónde salió la prisa? El artículo de Daroc Alden publicado el 1 de diciembre
en [LWN](https://lwn.net/Articles/1110270/) ordena la cadena de descubrimientos.
La criptografía asimétrica descansa en problemas fáciles de resolver con un dato
secreto y difíciles sin él: la [factorización de
enteros](https://es.wikipedia.org/wiki/Factorizaci%C3%B3n_de_enteros) en `RSA`,
el [logaritmo discreto](https://es.wikipedia.org/wiki/Logaritmo_discreto) en la
[criptografía de curva
elíptica](https://es.wikipedia.org/wiki/Criptograf%C3%ADa_de_curva_el%C3%ADptica)
y los problemas de [retículos](https://es.wikipedia.org/wiki/Criptograf%C3%ADa_basada_en_ret%C3%ADculos)
en la poscuántica. En octubre de 2026, OpenAI y Anthropic publicaron por
separado un algoritmo que resuelve el problema
[3-SAT](https://es.wikipedia.org/wiki/Problema_de_satisfacibilidad_booleana) en
tiempo subexponencial, con lo que refuta la [hipótesis del tiempo
exponencial](https://en.wikipedia.org/wiki/Exponential_time_hypothesis), una
conjetura central de la teoría de la complejidad. Como 3-SAT es un problema
[NP-completo](https://es.wikipedia.org/wiki/NP-completo) al que se reducen
muchos otros, la técnica llegó a la factorización en menos de un día.

Luego vino la parte incómoda. Investigadores del Instituto Max Planck y de la
Universidad del Ruhr en Bochum aplicaron la idea al logaritmo discreto: en una
computadora clásica, sin cuántica de por medio, con complejidad subexponencial.
La Universidad de Zhejiang refinó el algoritmo hasta hacerlo determinista. Y
Anthropic publicó otro resultado, este con [computadora
cuántica](https://es.wikipedia.org/wiki/Computadora_cu%C3%A1ntica), contra una
parte de los problemas de retículos; es teórico y no afecta a `ML-KEM` ni a
`ML-DSA`, como aclaró el equipo de `GnuPG` a sus usuarios.

La letra chica es que todos estos algoritmos son galácticos: más rápidos que los
conocidos solo para entradas enormes, tan enormes que ningún equipo actual puede
ejecutarlos. Nada de lo desplegado se rompe mañana. Lo que cambia es el
horizonte: si los algoritmos solo mejoran, agrandar las claves deja de ser un
refugio infinito. Hoy el cruce para las curvas elípticas ronda los campos de
4096 bits; si alguien simplifica el ataque a 3-SAT, ese número puede caer
rápido. El teórico Scott Aaronson escribió en su blog que los laboratorios
publicarán más avances y que circulan rumores, no verificables, de que guardan
algo más serio. No hay pánico, pero tampoco garantías.

## La industria acelera

Cloudflare respondió el 3 de diciembre con el proyecto *Quantum Leap*: adelantó
su meta de ser totalmente poscuántica de 2029 a 2027. La empresa lleva una
década empujando este cambio: el 73 por ciento de las conexiones de navegadores
a su red ya usa cifrado poscuántico desde 2022, pero los certificados que
prueban la identidad del otro lado siguen siendo clásicos. Su plan es que a
finales de 2026 sus componentes clave soporten la poscuántica; en el primer
trimestre de 2027, emitir los primeros certificados `MTC`; en el segundo,
migrar tokens y conexiones internas; y al cierre del año, ser por completo
poscuántica, con exigencia a sus proveedores críticos.

Los `MTC` (*Merkle Tree Certificates*, certificados de [árbol de
Merkle](https://es.wikipedia.org/wiki/%C3%81rbol_de_Merkle)) son la pieza nueva.
Let's Encrypt explicó en junio por qué hacen falta: una [firma
digital](https://es.wikipedia.org/wiki/Firma_digital) `ML-DSA-44` mide 2420
bytes, contra los 256 de `RSA-2048` y los 64 de `ECDSA-P256`; un saludo
[TLS](https://es.wikipedia.org/wiki/Seguridad_de_la_capa_de_transporte) firmado
por completo con poscuántica superaría los diez kilobytes y una parte notable
de las conexiones reales fallaría. La alternativa es emitir certificados por
lotes: una sola firma poscuántica cubre todo el lote, los navegadores la
descargan por separado y cada certificado viaja con una prueba de pertenencia
al árbol. De paso, la transparencia queda integrada a la emisión, porque un
certificado no puede existir fuera del árbol. Let's Encrypt planea un entorno
de pruebas a finales de 2026 y producción en 2027, y recomienda a quienes
operan servidores algo más sencillo: activar el intercambio híbrido
`X25519MLKEM768`, que los navegadores y sistemas operativos principales ya
soportan.

## ¿Y en Linux?

Para el software libre, la pregunta la formuló Christian Kastner el 3 de
diciembre en la lista de desarrollo de Debian: la parte preocupante del aviso
es la palabra *inmediata*, ¿cómo sería esa transición para nosotros? Su
escenario es suponer lo peor, que en cinco años exista un ataque práctico
contra la factorización, y decidir dónde debe estar Debian para entonces. Es
la pregunta correcta.

Valsorda resume las tareas: llevar el `TLS` a `X25519MLKEM768`; migrar las
[infraestructuras de clave
pública](https://es.wikipedia.org/wiki/Infraestructura_de_clave_p%C3%BAblica)
internas a `ML-DSA`, o a `RSA-3072` o `P-384` mientras no se pueda; y actualizar
`OpenSSH` a la versión 10.6 para rotar las claves a `ssh-mldsa44-ed25519`. Para
quien administra un servidor hoy, activar el híbrido y actualizar `OpenSSH`
cubren la mayor parte del camino.

## Sin pánico, con prisa

Nada de lo publicado rompe sistemas hoy: los algoritmos nuevos son galácticos y
los poscuánticos estandarizados siguen firmes. Lo que murió esta semana fue la
calma. El calendario cómodo que apuntaba a los años treinta se convirtió en un
*inmediato* de la NSA, en un 2027 de Cloudflare y en una pregunta urgente en la
lista de Debian. La criptografía siempre vivió de problemas que se creían
difíciles; ahora se sabe que no lo son en un sentido riguroso, sino económico.
Mientras ese margen se acorta, conviene tener actualizados el software y el
plan.

## Referencias

- [Aviso de la NSA: Immediate Actions to Push Toward
  PQC](https://media.defense.gov/2026/Dec/01/2004039413/-1/-1/0/CSA_Immediate_Actions_Push_Toward_PQC.PDF)
- [Comunicado de prensa de la
  NSA](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/)
- [Declaración conjunta de la ONCD, la NSA y la
  CISA](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662453/joint-statement-from-oncd-nsa-and-cisa-on-recent-advances-in-cryptographic-and/)
- [What to Make of the NSA Advisory, de Filippo
  Valsorda](https://words.filippo.io/nsa-advisory/)
- [Asymmetric cryptography is feeling the squeeze, en
  LWN](https://lwn.net/Articles/1110270/)
- [Project Quantum Leap: Cloudflare will be fully post-quantum in
  2027](https://blog.cloudflare.com/project-quantum-leap)
- [A Post-Quantum Future for Let's
  Encrypt](https://letsencrypt.org/2026/06/03/pq-certs)
- [Transitioning our keys to post-quantum cryptography, en la lista de
  Debian](https://lists.debian.org/debian-devel/2026/12/msg00020.html)
- [RFC 10024](https://www.rfc-editor.org/info/rfc10024)

<!-- Imagen sugerida: un reloj de arena apoyado sobre un teclado. En la mitad
superior, candados abiertos y cadenas rotas caen como arena; en la inferior,
candados nuevos, más grandes y de formas geométricas de retícula, ya
acumulados. Al fondo, una pantalla con una terminal que muestra un comando
`ssh` y un calendario donde la fecha 2029 aparece tachada y escrita encima
2027. -->
