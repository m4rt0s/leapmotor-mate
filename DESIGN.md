---
name: LeapMotor Mate, tema propio
description: Panel del coche, tranquilo y compacto, para móvil y escritorio, en claro y oscuro
colors:
  page: "#1b1d23"
  surface: "#262930"
  raised: "#353943"
  line: "#3a3e48"
  muted: "#a3a9b3"
  text: "#eff0f2"
  accent: "#2cc4b1"
  accent-ink: "#06231f"
  page-light: "#f2f3f5"
  surface-light: "#ffffff"
  raised-light: "#ebecef"
  line-light: "#e6e8eb"
  muted-light: "#5c636f"
  text-light: "#1a1c20"
  accent-strong-light: "#0f766e"
  field-edge: "#7b818d"
  field-edge-light: "#858b96"
  danger: "#f87171"
  danger-light: "#b42318"
  power: "#fbbf24"
  power-light: "#9c7616"
  battery: "#22c55e"
  route: "#4f7df0"
typography:
  hero: { fontFamily: "system-ui, -apple-system, sans-serif", fontSize: "3rem", fontWeight: 600 }
  section: { fontFamily: "system-ui, -apple-system, sans-serif", fontSize: "1.25rem", fontWeight: 600 }
  card-title: { fontFamily: "system-ui, -apple-system, sans-serif", fontSize: "0.875rem", fontWeight: 600 }
  body: { fontFamily: "system-ui, -apple-system, sans-serif", fontSize: "0.875rem", fontWeight: 400 }
  label: { fontFamily: "system-ui, -apple-system, sans-serif", fontSize: "0.8125rem", fontWeight: 400 }
rounded:
  plot: "4px"
  control: "0.625rem"
  map: "0.75rem"
  card: "1.25rem"
  pill: "999px"
spacing:
  card: "1.25rem"
  between-cards: "1rem"
components:
  button-primary:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.accent-ink}"
    rounded: "{rounded.control}"
    height: "2.75rem"
  button-primary-light:
    backgroundColor: "{colors.accent-strong-light}"
    textColor: "{colors.surface-light}"
  field:
    backgroundColor: "{colors.page}"
    textColor: "{colors.text}"
    rounded: "{rounded.control}"
    height: "2.75rem"
  card:
    backgroundColor: "{colors.surface}"
    rounded: "{rounded.card}"
    padding: "{spacing.card}"
---

# Lenguaje de diseño

Léelo antes de tocar una pantalla. Sale de lo que se ha ido corrigiendo pantalla a pantalla; cada corrección nueva se añade aquí en el mismo cambio. Los valores que mandan son las variables de `theme.css`; si no coinciden con este fichero, corrige el fichero.

## Overview

Un panel para mirar el coche de un vistazo, muchas veces desde el móvil. Los datos son lo único que destaca; lo demás se calla.

- **Compacto y sin repetir.** Cada dato o estado sale una sola vez en la pantalla. Lo que no aporta se quita, no se rediseña. Al entregar se dice todo lo quitado, por qué y dónde está ahora ese dato, o que ya no está.
- **No maquillamos, arreglamos.** Si un control original de Mate es feo, no se recoloca ni se recolorea: se hace uno propio que use la misma API.
- **Misma cosa, misma forma.** Trayectos, cargas y eventos comparten filas, calendario, filtros y páginas de detalle.
- **Pocos datos a la vez.** Agrupar por lo que toca antes (próximo, por revisión, por día) en vez de soltar la lista entera.

## Colors

Grises azulados y un solo acento turquesa. El color significa algo o no está.

- **Una sola definición.** Todos los grises, esquinas y huecos están al principio de `theme.css`, uno por papel y con su valor en claro y en oscuro. Una página los usa por nombre; nunca escribe un gris a mano.

| Variable | Para qué |
|---|---|
| `--page`, `--side` | fondo de la página y del menú |
| `--surface` | todas las tarjetas, también las filas de Trayectos y Cargas |
| `--control`, `--seg` | campos, desplegables y listas flotantes; cambio de vista |
| `--raised`, `--hover` | botón u opción elegida; bajo el puntero |
| `--track`, `--line`, `--edge` | parte vacía de una barra; separadores; borde de un campo |
| `--r-card`, `--pad-card`, `--gap-card` | esquina, relleno y separación de las tarjetas |

- **Se comprueba solo:** `node check_style.mjs http://127.0.0.1:4556` abre todas las páginas en claro y oscuro, móvil y escritorio, y dice cuál se sale. Se pasa antes de dar por buena cualquier página.
- El oscuro no es negro: página, tarjeta y elemento elevado se distinguen entre sí.
- **Cada medida tiene su color en toda la app**: potencia amarilla, batería verde, ruta azul. En claro la misma serie se oscurece; línea, punto y nombre llevan el mismo tono.
- Sobre blanco, el turquesa de acento no se lee: botones y enlaces usan `#0f766e`.
- Rojo solo para borrar y para errores, visible siempre y no solo al pasar el ratón.
- Contraste: texto 4,5:1 y bordes de campos 3:1, medido en los dos temas.

## Typography

La letra del sistema. La jerarquía sale del tamaño y del peso.

- Sin cursiva. Sin mayúsculas sostenidas en las etiquetas.
- Cifras grandes con `--fs-hero`, títulos de bloque con `--fs-section`, cifras secundarias con `--fs-figure`: las mismas en todas las páginas.
- La unidad va más pequeña y gris junto a la cifra. No se repite si el contexto ya la dice, pero un número suelto sin unidad no vale.
- Energía con un decimal en resúmenes, listas y calendario; el mismo total se lee igual en todos.
- Un total incompleto lo dice al lado («Solo 1 de 9 con precio») y lleva a donde se arregla.
- Horas y columnas de cifras con `tabular-nums`. Formato español: `12,5 kWh`, `65 %`.

## Layout

- **Bordes compartidos.** En una columna de tarjetas, los títulos, las escalas y los mapas llegan al mismo relleno (1,25rem). Las áreas de dibujo de dos gráficas seguidas empiezan y acaban en el mismo punto, con el mismo hueco a cada lado. Se comprueba midiendo, no a ojo.
- Filas en una lista antes que mosaicos de tarjetas. Iconos y textos de una fila, alineados igual en todas.
- Barra lateral completa a la izquierda, plegable a iconos; en móvil es un cajón con el botón arriba a la izquierda. No hay menú «Más».
- En el móvil una fila de controles no pasa del ancho de la tarjeta. Si no cabe con botones de 44 px, el grupo menos usado baja a la fila siguiente, a la derecha (el zoom de Gráficos, junto a «Fold stops»).
- Cada aviso lleva un solo icono, el que dibuja Mate; el tema solo le da tamaño y color.
- Listas largas: de 25 en 25 al bajar, con un aviso suave de carga.
- El detalle de un trayecto o una carga es una página propia: título y datos, cifras y gráficas. El mapa va arriba en un trayecto (el recorrido es la noticia) y al final en una carga.
- Todo se diseña también para móvil. Se comprueba a 375–390 px y en escritorio, en claro y oscuro, sin desplazamiento horizontal.

## Elevation & Depth

Plano. Las capas se separan por tono: las tarjetas no llevan borde ni sombra, y dentro de una tarjeta no hay otra caja, sino columnas y una línea. Solo flotan el diálogo, el selector y el aviso de guardado.

## Shapes

Tarjeta 1,25rem (`--r-card`), mapa 0,75rem, botones y campos 0,625rem (`--r-field`), zona de dibujo 4px. Las fichas y los controles por segmentos pueden ser píldoras.

## Components

**Editar.** Un botón visible con la palabra «Editar» y un solo formulario con un único «Guardar»: diálogo en escritorio, hoja inferior en móvil. Ni lápices sueltos ni varios formularios pequeños.

**Formularios.** Etiqueta siempre visible y ayuda debajo. El error sale bajo su campo, dice cómo arreglarlo y recibe el foco. Cerrar con cambios sin guardar avisa una vez. Al guardar aparece «Cambios guardados».

**Botones.** Uno principal por pantalla o diálogo. Altura táctil de 2,75rem. Borrar va aparte y pide confirmación.

**Ajustes sobre su dato.** Un ajuste se pone encima de lo que cambia, no en una tarjeta aparte con un campo: el límite de carga es una marca que se arrastra en la barra de batería. Se guarda al soltarla, sin botones: al lado pone «Guardando…» y «Guardado»; si falla, la marca vuelve a su sitio y se dice. Está igual en la portada y en Cargas, y la recarga automática espera mientras se arrastra o se envía. La marca se ve siempre: parte del último valor que dio el coche y, si no hay ninguno, sale gris con «sin datos».

**Panel «Ahora».** Una sola tarjeta con líneas finas entre partes, siempre en este orden: batería y autonomía emparejadas, la barra con su límite, qué está haciendo, el cable y la gráfica plegada. Si no pasa nada (sin enchufar), esas partes no salen. Cada dato sale una vez: la potencia en la frase, lo cargado, el inicio, el fin y lo que queda en cuatro cifras alineadas con las del resumen, y tensión, corriente y temperaturas dentro de la gráfica. Con un dato viejo se dice de cuándo es en lugar de lo que queda. Lo que se abre sigue abierto cuando la página se refresca.

**Barras de reparto.** Solo con dos partes o más, y miden lo mismo que dicen sus cifras.

**Filas con fecha.** El día va en 1rem, por debajo del título de la sección; el número de elementos solo si hay más de uno. La fila mide lo que ocupa su contenido.

**Gráficas.** Línea fina, rejilla tenue, eje con unidad. Leyenda dentro de la gráfica con punto y nombre; nada de recuadros colgando debajo. La escala se ajusta a lo que se muestra. Dos magnitudes que se comparan en el tiempo van una encima de otra con el mismo eje horizontal.

**Mapas.** MapLibre con los estilos CARTO claro y oscuro. Ruta azul y extremos como puntos. Los botones del mapa son una familia: mismo tamaño, fondo `--surface` y borde `--line`, en los dos temas. Todos los mapas usan el mismo fondo, también los pequeños que Mate dibuja con Leaflet (`thTiles` pone MapLibre debajo). Zoom arriba a la derecha y crédito siempre visible. Las teselas sueltas de CARTO piden clave: no usarlas.

**Calendario.** Como el de Apple: solo los días del mes, sin cuadros vacíos; el fin de semana algo más oscuro que el resto en claro. El título abre el selector de mes y año.

**Filtros.** Rangos rápidos y fechas dentro del mismo selector. Al elegir una categoría se quita el resto.

**Estados.** Lo normal no se anuncia: solo se ve lo que está abierto, activo o pendiente. Sobre el coche hay un único aviso neutro («Todo cerrado»); si hay algo abierto, solo salen esos avisos, en ámbar o rojo, con icono de línea y fondo suave sin borde.

**Cargando.** Se dice en palabras bajo el coche: «Cargando a 7,3 kW» y cuánto queda. La única animación es un brillo que recorre lo ya lleno de la barra de batería, la misma en la portada y en Cargas, y se quita con movimiento reducido. Ni puntos, ni enchufes, ni una segunda barra.

**Iconos.** De línea, un solo grosor, sin emojis. Se distinguen por el dibujo antes que por el color.
- Un control partido mide 36 px a la vista y 44 al tacto. Un `radio` invisible necesita `border-radius:0`, o solo responde en un óvalo.

## Do's and Don'ts

- **Sí:** medir bordes, tamaños y contraste en la página real antes de darla por buena.
- **Sí:** revisar cómo entra la página; no debe verse un instante el aspecto original.
- **Sí:** textos en español claro, los que diría quien conduce el coche.
- **No:** recuadros sueltos, leyendas duplicadas o controles que salen a la vez que su resumen.
- **No:** pegar un bloque a sangre junto a otros con margen.
- **No:** `:has()` con un sujeto amplio; con las gráficas bloquea el navegador.
- **No:** paletas, tipografías o estilos sacados de otra guía. Manda `impeccable`; UI/UX Pro Max es lista de comprobación y shadcn/ui, referencia de comportamiento.

## Preparar el coche

- Un mismo conjunto de mandos se escribe una vez (`prep_macros.html`) y en la página solo hay uno a la vista, el de «Ahora». Lo que el coche hace solo (al encender aquí; lo que va a una hora, en Programación) es una fila que dice cuándo y qué, con «Editar», y se abre en un diálogo.
- Un ajuste automático se resume en una frase («Frío a 18 °C», «Si dentro hay más de 25 °C») y se enciende con su interruptor. Si aún no tiene nada elegido, encenderlo abre el diálogo.
- Un mando sin nada que elegir no se enseña apagado: queda solo su dato (la temperatura es fija en Frío, 18 °C, y en Calor, 32 °C).
- Modo de clima: baldosas 3×2 con icono. Tres opciones cortas: control partido. Sí o no: interruptor. Los días empiezan en lunes.
- Diálogos: clase `th-dialog`, la misma pieza que «Editar carga». Borrar pregunta en el mismo pie, no en otra ventana. Al editar se conserva lo que la página no enseña (asientos traseros, destino).
- Nada de «READY», «API» ni «nube» en los textos.
- El resumen dice lo que recibirá el coche, no lo guardado: Frío 18, Calor 32 y nunca menos de 18.
- Ventanillas: «No» no las toca y «Cerrar» las cierra. Son cosas distintas y no se pierden al editar.
- Con Apagada o Desempañar, la temperatura no tiene fila.
- Sin sesión con el coche no hay tarjeta «Ahora», sino la frase de Comandos, con el mismo criterio.
- Mientras una orden va en camino, sus mandos no se mueven.

## Armonía entre páginas

Antes de dar una página por buena se compara con las demás, no se mira sola.

- **Columna:** todas las páginas usan la misma, 64rem con el título a la misma altura; también Ajustes, Precios y Mapa. Ninguna tarjeta es más estrecha que la columna. Lo que no debe estirarse es el campo (30rem como mucho) y el texto (75 caracteres).
- **Cambiar de vista** (pestañas, periodos): píldora gris con la opción elegida en claro. **Elegir un valor** (asientos, reparto): la misma píldora, con la elegida en gris.
- **Botones:** uno principal relleno por bloque. Los demás, grises sin borde. Nada de contornos de color.
- **Avisos:** una línea de texto gris con su icono. Ámbar o rojo solo si algo va mal.
- **Días:** cuadrados iguales, de lunes a domingo, en una sola fila también en el móvil.
- **Plegables y flechas:** un ángulo fino. Anterior y siguiente, en un cuadrado pequeño de esquinas redondas, como en Eventos.
- **Colores:** los tipos de carga no llevan color en el texto; se distinguen por nombre e icono.
- **Etiquetas:** nunca por debajo de 12 px.

## Cargas

- Una tarea ocasional (añadir una carga, importar un archivo) es una fila al final que abre el diálogo compartido, no un formulario a la vista.
- Un aviso de la página es una sola línea bajo el título, con un enlace.
- «Sin resultados» dice en qué fechas se buscó y ofrece ampliar.
- Un coste sin precio no se escribe como 0,00 €. Si es gratis, se dice con palabras, una vez.
- Lo que no se sabe se omite en la fila: ni raya ni flecha a ningún sitio.
- Un solo total de energía por lista, mes y día.
- AC, DC y tramos van en gris: son palabras, no estados.
- El texto de los ejes mide 12 px y cabe dentro de la tarjeta.
- Un control de menos de 44 px amplía su zona de toque sin verse mayor.
- «Potencia según batería» sale en todas las cargas, AC y DC (decisión del dueño, 2026-12-30). No volver a proponer quitarla.

## Precios de la carga

- Una fila por tipo: icono, nombre, forma de cobrar y precio. Se guarda al cambiar, sin botón, y lo dice en la cabecera («Guardado»).
- Franjas y sitios son filas que abren el diálogo común (`dialog.html`, `thDialog`). Las franjas solo se ven si algún tipo las usa.
- Las notas de Mate salen solo en el modo al que se refieren.
- Un sitio se marca en el mapa o buscando la calle; las coordenadas no se escriben a mano.
- Un 0 no es «gratis»: esas cargas se quedan sin coste, y la fila lo dice. Lo gratis se marca en la carga o con un sitio «Pública gratis».
- Dos franjas del mismo tipo no se pisan; el error dice horas y días. Si el cruce ya existía, la lista dice cuál vale.
- Dos sitios automáticos que se cruzan se anulan en Mate: se avisa una vez, y guardar otra vez lo acepta.
- Un precio de más de 2 € pregunta si son céntimos. El tope de 100 es solo para euros y para los sitios.
- Si el mapa no carga, se quita y se dice, con otra forma de marcar el punto. La búsqueda escribe lo que ha marcado.
- Al borrar algo que otras filas citan por número, ese número no puede pasar al siguiente.

## Informes

- Un informe es de un solo periodo: el selector de mes manda en toda la página. Nada de «Hoy» o «Esta semana» dentro.
- Lo que se compara se cuenta en el mismo orden: Conducción y Carga son dos tarjetas gemelas (total, días del mes, tres datos, reparto) y el mapa cierra la página.
- El mes anterior se dice con su cifra («Noviembre 2026: 35 km»), no con un porcentaje: contra un mes a medias o casi vacío no significa nada.
- Sin tarifa, la tarjeta de carga cuenta kWh y enlaza a ponerla. No se enseñan ceros ni filas de guiones; un bloque sin datos lo dice con una frase.
- Barras por día: el máximo escrito al lado; al pasar el dedo, el ratón o con las flechas, ese texto dice el día elegido. Sin recuadros flotantes.
- La misma cifra se lee igual que en Trayectos y en Cargas, con el mismo redondeo.

## Mapa

- Una sola elección a la vez: Todo, Rutas, Sitios o Cargas. El coche se ve siempre, y «Ir al coche» lo dice con la antigüedad de la señal.
- Los puntos se distinguen por el icono, no por el color, y un sitio frecuente lleva su nombre («Casa, 33 visitas»). Solo cuentan las llegadas.

## No dar por cierto lo que no se sabe

Regla de todas las páginas, sacada de la revisión de las 16.

- **No leído no es apagado.** Si el coche no contesta, se dice y no se deja guardar encima (Programación).
- **Sin tarifa no hay importe.** Nada de 0,00 €: «Solo 2 de 9 con precio. Pon tu tarifa».
- **Una muestra no es una tendencia.** La salud de la batería sale a partir de tres cargas válidas y nunca pasa del 100 %.
- **Una carga o un viaje que cruza la medianoche cuenta una vez**, en el día en que empezó.
- **Lo que no se puede pulsar no parece un botón.** Sin conexión con el coche quedan los datos y una frase que lo explica.
- **La misma cifra, igual en la lista y en el detalle.**
- **Volver deja la lista como estaba:** filtros, periodo y posición.
- **El error dice la causa:** no encontrar una calle y no tener conexión son dos textos distintos.
- Un mando que está en dos páginas (clima, volante, retrovisores) es la misma pieza con el mismo nombre.
- Todo envío pasa por `prep.heard()`: enviado, sin confirmar o fallo con su causa. Vale también para eliminar y para 45 s sin respuesta. «Enviado» no es «hecho».

## Programación

- Todo lo que el coche hace a una hora está aquí: cargar y prepararse. Una sola lista de preparaciones; en «Preparar el coche» solo queda un enlace.
- El límite de carga es siempre el tirador de la batería, el mismo de Resumen y Cargas. No se repite como campo.
- Apagar no borra: el horario y los días siguen a la vista, en gris, y vuelven al encender.
- Cada guardado reescribe el plan entero del coche. Solo se puede guardar lo que se ha leído completo, y mientras un mando guarda, el otro espera.
- Los días se cuentan distinto en cada lista del coche (carga: lunes 0; preparaciones: domingo 0). En pantalla siempre empiezan en lunes.
- Lo que el coche tiene de otra lista se enseña aunque no se pueda editar: esconderlo no lo para.
- Las preparaciones van por hora del día. La que ya pasó lo dice y va en gris.

## Ajustes

- Agrupar por para qué sirve, no por cómo está hecho: el coche, cargas y trayectos, avisos, idioma, copias, cuenta. Lo que casi nadie toca (conexiones, técnicos, diagnóstico) va plegado al final.
- Una fila por ajuste: nombre, una línea que dice qué hace o a quién envía datos, y el control a la derecha, también en el móvil.
- Un interruptor o una lista se guarda al cambiar y lo dice en la cabecera de su tarjeta. Si falla, vuelve a su valor y lo explica debajo. Varios campos juntos se editan en el diálogo, con Guardar.
- Un cambio que toca datos ya guardados pregunta antes, en la misma fila, y dice qué va a pasar.
- La fila enseña el estado, no una descripción: «Cada día a las 05:00», «Sin contraseña». En ámbar solo lo que pide hacer algo, y la línea de abajo dice qué.
- Una clave guardada nunca se enseña: «Guardada. Escribe otra para cambiarla». Vacío no la borra.
- Los avisos son nuestros («Cambios guardados»), no el texto crudo de Mate.
- Rojo solo para lo que borra. Volver a los valores de serie es «Restablecer», en gris.
- La unidad va dentro del campo, a la derecha, y la lista lleva la misma flecha que el resto.
- Mate usa `<base>`: una dirección con solo `#algo` lleva al Resumen. Se escribe siempre `location.pathname + '#algo'`.

## Navegación

- La página responde a «¿a dónde vas?»: se elige un sitio, venga de una búsqueda, de «Tus sitios» o de los cargadores, y un solo botón lo manda.
- **Se envía lo que se ve.** Cambiar el texto, la red o la pestaña borra la elección. El destino elegido va siempre con su botón al lado: barra fija abajo en el móvil, bajo el mapa en escritorio.
- Una búsqueda enseña hasta cinco candidatos, no adivina uno. Nombre arriba, calle y ciudad debajo, distancia al coche a la derecha. Quien escribe una calle recibe la calle, no las tiendas de ese portal.
- La lista es el camino para el teclado; los puntos del mapa son un atajo y solo salen los que están en la lista. Se distinguen por el icono: coche, sitio, cargador. El elegido, en turquesa.
- **Un envío tiene tres finales:** enviado, no enviado, y sin confirmar. El tercero no se cuenta como fallo: pide mirar la pantalla del coche antes de repetir. Mate contesta 200 también cuando falla, así que se lee el texto.
- Un aviso flotante no puede caer sobre una barra fija: el resultado se escribe dentro de la barra.

## Comandos

- **El mismo aire arriba y abajo en todas las tarjetas**, contando la última fila visible: un interruptor es más bajo que un botón y engaña al ojo. Se mide.
- Dos tarjetas en paralelo empiezan y acaban a la misma altura.
- La tarjeta que crece según su estado (Climatización) ocupa todo el ancho, en vez de estirar a su vecina.
- **Lo que tiene posiciones intermedias lleva barra, no solo abrir y cerrar.** Ventanillas (0, 20, 50 y 100 %, las que admite el B10) y parasol (de 5 en 5) tienen su botón y, debajo, la barra. Mientras se arrastra, la línea de estado dice qué pasará al soltar («Abrir al 50 %»).
- La barra que envía una orden es siempre la misma pieza: clase `th-range`, la de la corriente del Wallbox. Se envía al soltar, o un segundo después de la última tecla.
- Lo pedido se queda en pantalla («Moviéndose: 50 %») hasta que el coche lo confirma; si falla, la barra vuelve a su sitio y lo dice.
- Sin conexión con el coche no hay órdenes que enviar: los datos conocidos ocupan la página y no queda una columna vacía.

## Trayectos

- **Un botón que abre algo solo sale si hay algo.** «Unir trayectos» aparece en un día con dos trayectos que Mate deja unir (parada de menos de 90 min y sin carga en medio), no en todos para luego decir que no hay nada.
- Al unir, la lista del día no cambia: entre los dos trayectos sale «Unir estos dos» con los minutos de parada. No hay que elegir una parada máxima: se enseñan todas las uniones posibles y cada una dice la suya.
- La confirmación usa el diálogo común, con el recorrido en azul y las cifras del trayecto que saldría. Un trayecto unido dice «2 tramos» y lleva «Separar» debajo.
- Lo que falta en las cifras del mes (km sin conexión) va en una línea gris bajo el calendario, no dentro de él.
- El reparto de energía no sale mientras no haya datos.
- En el móvil, la duración no estrecha la columna del lugar.

## Un trayecto

- Orden: destino como título, mapa, cuatro cifras, batería, cifras menores, gráficas, en qué se fue la energía y «Más datos» plegado.
- **Una cifra sale una sola vez en la página.** Lo que ya está arriba no se repite en «Más datos» ni en baldosas sobre las gráficas. Lo que falta o vale cero se omite.
- **Una magnitud por gráfica, con su escala y su unidad en el título.** Velocidad y potencia van una debajo de la otra, con el mismo eje de tiempo y la zona de dibujo alineada. Sin leyenda para una sola línea.
- Pasar por una gráfica mueve un punto por el mapa. Un corte de señal se ve como hueco en la gráfica y línea discontinua en el mapa, nunca unido.
- La barra de batería enseña lo que queda en verde y lo gastado en verde tenue.
- Las gráficas secundarias (autonomía, temperatura de la batería) se dibujan al abrir «Más datos», con las mismas columnas que las filas de encima.
- Motivo y socio solo aparecen si el viaje es de trabajo o ya estaban escritos.
- Si no hay recorrido se dice por qué, en una línea gris, y no se deja el hueco del mapa.

## Salud de la batería

- Dos tarjetas gemelas, como en Informes: cifra, gráfica y una fila de cierre en cada una. Las gráficas empiezan a la misma altura y las filas también.
- **Una estimación no se disfraza de medida.** La salud en % sale con tres cargas válidas o más, entera y nunca por encima de 100, y Ajustes no ofrece la capacidad medida hasta entonces. Con menos, la cifra es la capacidad y pone «Orientativo».
- **Lo que no cuenta se enseña y dice por qué.** Círculo hueco y, al señalarlo, el motivo con palabras corrientes («batería a 7 °C»), no «LFP» ni «BMS».
- La pérdida se dibuja como lo perdido cada día. Nada de extrapolar una parada de dos horas a 24. Una parada larga se reparte entre sus días.
- Un hueco no es un cero: «sin pérdida medible», «no se pudo medir» y «sin paradas medidas» son cosas distintas.
- **La lectura tiene su línea fija** bajo el título de la gráfica: señalar un punto no mueve nada. `thRead` (`theme.js`) sirve a todas las gráficas pequeñas, con dedo, ratón y flechas.
- La explicación va en un solo «Cómo se calcula», plegado.
- Un enlace a otra página lleva `?back=` y esa página vuelve de donde se vino. Una carga unida abre la principal, nunca la lista.

## Estadísticas

- Tres pestañas: Totales, Consumo y Gráficos. Una pestaña que solo repite otra página sobra: los meses son una lista que abre cada informe.
- **Lo mismo se cuenta igual.** Totales copia las tarjetas de Informes: mismas palabras, orden y redondeo. Los totales de carga salen de las mismas sumas que los informes, para que una tarjeta no diga 184,7 arriba y 188,0 abajo.
- Con un solo mes no se repiten sus cifras: solo el enlace.
- **La energía y los kilómetros de una media son de los mismos trayectos.** Si a la nube le faltan muchos, mandan las cifras de Mate, como en Informes, y se dice que el reparto es parcial. Dividir lo que llegó entre todos los km da consumos imposibles (8,8).
- Trayectos, km y kWh cargados de un mes son los de su informe. El consumo puede variar un poco: el informe lo cambia por el de la nube cuando contesta.
- **Una respuesta vacía no se interpreta.** La nube contesta lo mismo si no se ha conducido que si ha fallado, y la tarjeta lo dice así, con «Reintentar» en su propia línea.
- «Todo» incluye lo gastado aparcado y los demás periodos no: se avisa junto a la cifra.
- Al cambiar de periodo, una respuesta anterior que llega tarde no pisa a la nueva.
- Los ejes llevan marcas redondas (de 5 en 5, de 10 en 10), nunca «17,5».
- Con más de 200 puntos, los puntos se hacen pequeños y claros y la línea va encima. La línea solo sale desde 20 trayectos.
- Una comparación solo sale si hay diferencia: tramos de temperatura con tres trayectos o más y 0,5 kWh/100 km de distancia.
- El consumo se dibuja en azul; el verde es de la batería.

## Resumen

- Contesta en orden: ¿está bien cerrado?, ¿cuánta batería queda?, ¿pasa algo?, ¿dónde está? Lo demás lleva a su página.
- **Lo medido va primero; lo estimado, debajo y con «unos».** En V2L la cifra grande es lo que sale de la batería, que el coche mide; lo que llega al aparato lo calcula Mate y con cargas pequeñas falla mucho.
- **Lo normal no se anuncia.** Climatización, parasol, velocidad, coche encendido, seguridad y V2L solo tienen fila cuando dicen algo. La consigna de temperatura no sale con el clima apagado.
- **La antigüedad del dato se dice una vez**, bajo el título, y en ámbar cuando no es de fiar. El refresco de 30 s la actualiza.
- El aviso de conexión solo sale si los datos no son de fiar, y dice qué pasa y qué hacer con palabras corrientes. El error técnico, plegado.
- Las presiones van en color de texto; el ámbar y el rojo son para la rueda que está mal. Salen de lo guardado, sin preguntar a la nube.
- **La energía de una carga es la de su página** (`charge_energy_view`), también en las anteriores y en el total del mes. Nunca la de batería en un sitio y la del cargador en otro.
- Los trayectos son las mismas filas de Trayectos, no una versión reducida.
- Un estado sin datos dice qué falta en su sitio, sin tarjeta vacía ni raya suelta.
- `overview_page()` (`patch.py`) cambia la página entera o nada. Al reiniciar solo renueva las piezas.

## Wallbox

- Tres tarjetas a todo el ancho: «Ahora», «Del wallbox a la batería» y «Cargas en casa». En escritorio, la cifra a la izquierda y sus datos a la derecha. **Dos tarjetas en paralelo solo si las dos tienen siempre contenido parecido**: con el coche sin enchufar, la de al lado se quedaba medio vacía.
- El estado se dice con palabras de la app. Lo que escribe el wallbox («Waiting for schedule») sale solo si está enchufado sin cargar o no da su potencia, que es cuando puede explicar algo.
- Sin potencia no se afirma que no carga: «El wallbox no da su potencia».
- El rendimiento dice de cuántas cargas sale y cuántas no cuentan.
- Cada carga es una fila que lleva a su página (`?back=wallbox`). La gráfica del coche frente al wallbox está allí, no aquí.
- **Un deslizador que manda órdenes manda una cada vez.** Lo elegido mientras hay otra en camino sale después; solo habla la última, y si falla vuelve al valor que se sabe bueno.
- `wallbox_page()` (`patch.py`) cambia la página entera o nada.

## Mantenimiento

- Una línea bajo el título: kilómetros y entrega, con «Editar» al lado. Si falta la fecha, dice qué pasa sin ella y el enlace es «Añadir».
- **Nada se despliega entre las filas.** Cada pieza es una fila entera que se pulsa y abre la ventana con solo esa pieza; «Registrar revisión», al pie de la tarjeta, abre la misma ventana con todo marcado.
- «Registrar revisión» es gris mientras no toca y pasa a ser el botón principal cuando la revisión está cerca o vencida.
- Una lista de casillas necesita 44 px por fila: los márgenes negativos de `.tick` son para una casilla suelta.
- «Historial»: qué fue, fecha y kilómetros, nota, y los trabajos plegados. Se borra desde ahí. En la ventana de una pieza solo se borra lo que el historial no enseña (registros sueltos antiguos).
- Mate responde 200 aunque no guarde: la razón viene en `.mt-error` y se enseña en la ventana, sin redibujar la página.
- Las ventanas viven en `maint_page.html`, fuera de `#maint-content`, que se redibuja en cada cambio.
- Las fechas en texto van sin cero delante: «1 jun 2026».
- `service_plan()` (`patch.py`) cambia la página entera o nada.

## Vehículo

- Decisión del dueño (30 dic 2026): las filas de puertas, ventanillas, maletero, parasol y climatización salen siempre, también cerradas y apagadas, y las presiones normales van en verde. Es una excepción a «lo normal no se anuncia»; no volver a proponerlo.

## Eventos

- Sin subtítulo: las pestañas «Día» y «Registro» ya dicen qué hay.
- Un día sin viajes ni cargas no enseña cifras; la barra mantiene su aire con la cabecera.
- Los iconos de «Aparcado» y «Sin conexión» se pintan con `--muted` por máscara, nunca con un gris fijo dentro del SVG: en claro desaparecían.
- Registro: la hora sin segundos (están en el `title`), batería sin decimales y energía con uno. «Coche apagado» no repite los kilómetros si el trayecto acaba en ese mismo segundo; si no hay trayecto que lo cuente, sí los dice.
- El punto que separa datos va detrás del dato, para que nunca abra una línea.
- «Restablecer filtros» sale solo si hay algo elegido.
- Dentro de «Puertas» o «Ventanillas» cada filtro lleva solo su nombre: «Delantera izquierda».
- `events_log()` y `day_view()` (`patch.py`) hacen los cambios; cada uno se salta lo que Mate haya cambiado.
