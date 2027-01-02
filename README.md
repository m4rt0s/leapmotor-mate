# Tema propio para LeapMotor Mate

> A redesign of [LeapMotor Mate](https://github.com/ProtossBlaster/leapmotor-mate) as a layer over the official image. It is a personal theme, not part of Mate and not supported by its author. Notes are in Spanish. Written for Mate 5.16.2. AGPL-3.0, like Mate; `maplibre/` has its own licence.

Capa sobre la imagen oficial, sin fork (Trayectos y Cargas abren con los últimos 30 días agrupados por día): menú completo en la barra lateral izquierda (cajón en el móvil) y una columna centrada,
cifras y listas sin cajas y sin emojis (`theme.js` los quita en la página, también los que llegan por HTMX). `patch.py` corre como comando del contenedor: cambia la paleta,
añade `theme.css` y `theme.js` a las páginas y arranca `/run.sh`. Si falla, Mate arranca con su aspecto original.

Probar en local con datos de demo:

```bash
docker run --rm -e MATE_DEMO=1 -p 127.0.0.1:4556:4000 -v "$PWD":/theme:ro ghcr.io/protossblaster/leapmotor-mate:5.16.2 python3 /theme/patch.py
```

## Imagen propia

`Dockerfile` hace una imagen con el tema ya aplicado sobre la oficial, fijada por digest. Si el tema no encaja, la construcción falla en vez de arrancar con el aspecto original.

```bash
docker buildx build --platform linux/amd64 -t leapmotor-mate-tema:5.16.2-tema.N --load .
```

Con otra versión de Mate se cambia el `FROM` y se compara el resultado con la imagen anterior: solo deben aparecer los cambios de Mate.

Tras cada versión nueva de Mate hay que mirar las pantallas: los selectores dependen de sus clases.

El lenguaje de diseño está en [DESIGN.md](DESIGN.md): se lee antes de tocar una pantalla y se amplía con cada corrección.

## Página de Trayectos

Tres bloques: **Ahora** (viaje en curso, gráficas plegadas), **Resumen** y **Historial** (Lista con búsqueda, filtros y periodo; o Calendario como mapa de calor). El buscador original de Mate solo se muestra si se llega con un enlace de búsqueda.

Además de la apariencia, `patch.py` hace dos cambios en el código de Mate al arrancar, para las cifras del viaje en curso: añade la capacidad de la batería a `_trip_live_chart` (`main.py`) y los datos del viaje a `partials/trip_live_chart.html`. Si una versión nueva cambia esas líneas, el consumo sale como "—" (o no aparece el panel nuevo) y el resto sigue igual. Probar al subir de versión.

Las filas de la Lista y las del día elegido en el Calendario son la misma tarjeta. La miniatura de cada trayecto pinta el recorrido sobre teselas de OpenStreetMap (`patch.py` añade `/trips/<id>/route.json`); el navegador pide las teselas solo de las filas visibles, así que OpenStreetMap ve por qué zonas se circuló, igual que con los mapas de la página de cada trayecto. Sin esa ruta queda el dibujo original de Mate.

Cada día del calendario muestra kilómetros, trayectos y kWh consumidos (`patch.py` pone los kWh en la casilla). En móvil el calendario imita al del iPhone: número, km y un punto por trayecto (píldora a partir de tres); los kWh salen al tocar el día.

Mapas sobre el estilo de CARTO, con MapLibre también debajo de los de Leaflet (`thTiles` en `theme.js`), ruta azul con los extremos como puntos, y gráficas con línea fina y sin cajas de fondo. Los cambios de `trip-track.js`, `trip_detail.html`, `trip_profile_chart.html` y `band-chart.js` los hace `patch.py`: si una versión nueva de Mate cambia esas líneas, esas partes vuelven al aspecto original sin romper nada.

Pulsar el título del calendario («Diciembre 2026») abre un selector de año y mes.

En el listado, los rangos (7, 30, 90 días, este año, todo) están dentro del selector de fechas, y los trayectos se cargan de 25 en 25 al hacer scroll (`patch.py` añade `limit`/`offset` a `/api/trips/search`).

Gráficas del trayecto en tarjetas, una por magnitud y con el mismo eje de tiempo, dibujadas por `theme.js` (`cards()`) en lugar de la gráfica por bandas de Mate. Las usa también el viaje en marcha.

La página de un trayecto es `trip_page.html`, que `patch.py` (`trip_page()`) instala como `theme_trip.html`. Un coche con generador (REEV), o una versión de Mate cuya página tenga otras piezas, conserva la página original. El mapa lo dibuja `thRoutes` (`theme.js`), que también mueve el punto al pasar por las gráficas.
Eventos abre en una vista por días (`theme_day.py` y `day.html`): cifras, barra de 24 h y línea de tiempo con los eventos de cada tramo. El registro original de Mate, con sus filtros y mapa, está en la pestaña «Registro». Usa funciones internas de `db_reader`: si una versión nueva las cambia, queda solo el registro.
La pestaña Registro lleva el estilo de la vista por días; las líneas que unen inicio y fin solo salen al pulsar el icono de un evento. Carga de 25 en 25, y el botón de mapa de cada fila abre un mapa pequeño debajo (sustituye al mapa lateral). Filtros: buscador + botón de fecha (rangos y desde/hasta dentro), categorías con icono (al elegir una se queda sola) y los eventos concretos solo con una categoría elegida; sin «Filtros avanzados». Mapa: la leyenda son botones de capas arriba (rutas, sitios, coche, recargas), los dos contadores están en «Opciones», botones «Ver todo» e «Ir al coche», y teselas oscuras con agua y verde distinguibles. Vehículo: arriba el render oficial del coche (`api/car-picture`, con lo que esté abierto) y debajo el coche visto desde arriba con la presión en cada rueda, puertas abiertas, ventanillas y maletero marcados, y el resto en una lista (`vehicle_status.html`; si la plantilla de Mate cambia, se queda la original).

Plegar la barra, los grupos del menú y elegir tema (claro, oscuro o automático) los trae Mate desde la 5.16, que incluyó nuestro PR 562. El tema ya no lleva sus propios botones: `chrome.css` solo da estilo a los de Mate, y `mate_theme()` (`patch.py`) hace que empiece en automático, respeta lo elegido con los botones antiguos y evita que los mapas recarguen la página al cambiar de tema. El claro de nuestras páginas se genera a partir del oscuro (`light.py`) más unos ajustes en `light.css`.
- Vehículo, gráfica de presiones: arriba la mínima diaria de cada rueda, justo debajo la temperatura exterior mínima, unidas por una guía vertical; sin recuadro flotante: los valores del día bajo el ratón se leen en las claves de arriba. Pulsar una rueda la deja sola (otra vez, todas). La temperatura del día (mínima y máxima) se lee en la línea del título de su gráfica.
- La escala de la gráfica de presión se ajusta a las ruedas que se muestran.
- Versión: hecho para Mate 5.16.2 y no sirve para versiones anteriores a la 5.16, que no traen el menú ni el cambio de tema. Antes de la 5.15.2 no se aplica el Resumen nuevo (queda el de antes) y falta el total de V2L, porque la 5.15.2 cambió los datos del V2L (en 5.15 la cabecera de la gráfica de presiones cambió y el título del menú se ajusta a una línea).
- Comandos (desde 5.15.1): solo CSS sobre el marcado de Mate. Cada mando es una fila (icono, nombre y estado, botón); los ids y lo que envía cada botón no se tocan. El estado «Encendido» no se ha podido ver en la demo, que no aplica las órdenes.
- Comandos: los niveles (asientos, volante, ventanillas) se muestran como opciones; theme.js pone el valor en el control original de Mate y lanza sus eventos. Los modos de clima son fichas (el botón original, a todo el tamaño).
- Comandos: cada asiento es un solo control (ventilar 3·2·1, apagado, calentar 1·2·3); al cambiar de lado manda primero apagar el otro y solo sigue si sale bien. Los dos retrovisores comparten orden en Mate y son una fila.
- Al cargar, la página no se pinta hasta que theme.js la ha reordenado (clase theme-loading, con tope de 1,5 s), para no ver el aspecto original.
- Comandos incluye «Liberar el cable» (Mate lo tiene solo en Cargas; misma orden y misma confirmación) y ya no muestra las etiquetas de cable y carga.
- Estadísticas: ver su sección, más abajo.
- Para comparar con datos reales: copiar la base de Mate sin `secret.key` ni certificados, borrar credenciales y levantar solo la web.
- Gráficos: controles rehechos en tres niveles (periodo y fechas, vista, series en el gráfico); son los mismos enlaces de Mate, recolocados por theme.js.
- Rendimiento: no usar :has() con sujeto amplio (main, .card con descendientes) en el CSS: con las gráficas SVG bloquea el navegador segundos. Marcar el estado con una clase desde theme.js.
- Mantenimiento: página propia (maint_page.html con las ventanas, maint_content.html con lo que se redibuja, maint.html y theme_maint.py con el plan por revisión).
- Wallbox: `wallbox_page()` cambia `wallbox.html` y las piezas `wallbox_live.html` (cada 10 s) y `wallbox_control.html` (corriente máxima; el envío está en `theme.js`, `.wb-ctl`).
- Resumen: `overview_page()` monta la página con `overview_status.html` (batería, límite, datos y ruedas), `overview_charge.html` (última carga, con `theme_overview.py`), `overview_link.html` (aviso de conexión), `overview_v2l.html` y `overview_trips.html`. Si Mate cambia alguna de las marcas que busca, se queda la versión anterior del tema.

- Tema claro: `light.py` repite cada regla de `theme.css` invirtiendo los grises. Una regla escrita ya para
  `html[data-theme="light"]` se copia tal cual (sin invertir), así que ahí se pone el color que se quiere ver.

## Página de Cargas

El límite de carga es una marca sobre la barra de batería (`charge_limit.html`, `#cl`): usa la misma ruta de Mate (`api/charge-limit`) y envía al soltar la marca (evento `change`, con 0,4 s de espera para el teclado). Si Mate cambia ese bloque, vuelve su tarjeta original.

Misma estructura que Trayectos: **Ahora** (estado, batería y límite; las cifras de potencia, corriente y tensión solo salen mientras carga), **Resumen** (`charges_summary.html`, sustituye a los dos anillos y los seis recuadros de Mate) e **Historial** (Lista con búsqueda, filtros y periodo, o el Calendario de Mate). Añadir o importar cargas queda al final. `patch.py` (`charges_page`) retoca además `charge_card.html`, `charge_type_badge.html`, `charging_live.html` y el calendario; si Mate cambia esas líneas, esa parte vuelve a su aspecto original.

Cada carga tiene su propia página (`/charges/<id>`, plantilla `charge_page.html`): al pulsar una fila se abre,
con energía, potencia, duración, coste, batería, potencia según nivel de batería, la gráfica de Mate,
el botón «Editar» (un solo formulario, `#ch-edit`, que envía a las rutas de Mate solo lo que cambia) y, al final, el mapa (MapLibre y los estilos de CARTO, como Mi Tesla; la librería está en `maplibre/`). `patch.py` añade esa ruta y `/charges/<id>/detail.json`.

El calendario de Cargas comparte estilo con el de Trayectos (mes y año desplegables, cifras del mes y días con kWh y sesiones), y la lista muestra los totales del periodo.

## Portada: avisos y carga

`hero_state.html` (qué está abierto) y `hero_charge.html` (potencia y tiempo que queda) sustituyen a las píldoras y a la animación de puntos de Mate; los monta `overview_car()` en `patch.py`. El brillo de la barra es `.soc-bar.filling` / `.cl-soc` en `theme.css`.

`prepare_car.html` y `scheduling.html` sustituyen a «Preparar el coche» y «Programación», y comparten `prep_list.html`, `prep_macros.html` y `prep_js.html`. Las monta `prep_pages()` en `patch.py`, las dos o ninguna, con las mismas rutas y campos de Mate. Si Mate las cambia (faltan rutas o campos), se quedan las suyas.

`costs.html` sustituye a «Precios de la carga» de la misma forma (`costs_page()`), y añade la posición del coche a esa ruta para abrir el mapa allí. `dialog.html` es el diálogo de edición que comparten las dos páginas.

`settings.html` y `settings_js.html` sustituyen a «Ajustes» (`settings_page()`). Solo se montan si Mate tiene exactamente las rutas y los campos de `SETTINGS_ROUTES` y `SETTINGS_FIELDS`; si una versión añade o quita un ajuste, se queda la página de Mate hasta que la nuestra lo recoja. `dialog.html` admite además `removeText`, `removeSure`, `data-save`, `data-busy` y que `save()` devuelva `{ say }` para cambiar el aviso.

`navigation.html` y `theme_nav.py` son la página Navegación. `navigation_page()` comprueba antes todo lo que necesita (rutas, `db_reader.py`, `geocode.py`); si algo no está, se queda la página de Mate. Añade la ruta `GET /api/nav/places?q=`, que pregunta a Photon por hasta cinco sitios y le manda la posición del coche redondeada a 2 decimales (cerca de 1 km) para ordenar por cercanía. El envío usa la ruta de Mate, `POST /api/nav/send`.

`report.html` sustituye a «Informes» (`report_page()`) y `report_energy.html` a la respuesta que rellena sus cifras con las de la nube del coche. También añade a cada día del informe los kWh cargados, en `db_reader.py`.

`map.html` sustituye a la página del Mapa (`map_page()`). `honest()` en `patch.py` reúne las correcciones de datos: programación no leída, costes sin tarifa, salud de la batería con pocas cargas y visitas contadas dos veces.

## Salud de la batería

`battery.html` más `battery_health.html` y `battery_parked.html`, que `patch.py` (`battery_page()`) instala sobre la página y los dos parciales de Mate. Usa las mismas rutas, porque son sumas lentas y la página llega antes. Si `main.py` o `db_reader.py` ya no dan esos datos, se queda la página de Mate. Se han quitado los selectores Tiempo/Distancia (los km salen al señalar una carga) y %/día, por parada o por fecha.

## Cargas, bloque «Ahora»

`charge_now.html` sustituye a las cuatro tarjetas de Mate y `charge_now_battery.html`, `charge_now_state.html` y `charge_now_chart.html` van sobre los parciales que Mate refresca cada 30 s. Se conservan sus ids: por ellos van los refrescos y la recarga al acabar una carga. Las cifras salen de `theme_charge_now()` (`theme_overview.py`). La gráfica se dibuja al abrir el desplegable, porque plegada no tiene ancho (`theme.js`). Si cambia el bloque o las rutas de Mate, se quedan sus tarjetas.

## Estadísticas

`stats_pages()` (`patch.py`) pone tres pestañas en lugar de cinco, o ninguna si a Mate le falta algo de lo que usan. `stats_totals.html` y `stats_consumption.html` son las páginas, `stats_tabs.html` las pestañas, `stats_weeks.html` responde a `plugin-consumption` y `consumption-rank`, y `stats_split.html` al reparto de energía. Las direcciones antiguas `/statistics/energy` y `/statistics/months` llevan a Consumo y a Totales.

`energy_breakdown.html` la usan también Trayectos y Mate: solo cambia cuando la pide `#sk-split` (cabecera `HX-Target`). Los meses salen de `theme_stats_months()` (`theme_overview.py`), con las sumas de los informes.

Sin probar: los bloques de los coches con generador (`is_reev`), que siguen siendo los de Mate.
- Estilo compartido: los grises, esquinas y huecos se definen una vez al principio de `theme.css`. `node check_style.mjs <dirección>` recorre todas las páginas y dice cuál no lo sigue (necesita Chrome; solo mira).
- Tailwind se compila en el navegador y dos compilaciones a la vez se pisan: en Safari las páginas salían sin maquetar (con Chrome no pasaba). `tailwind_in_turn()` (`patch.py`) las pone en fila; si no encuentra el sitio en `tailwind.js`, la construcción falla.
- Antes de publicar una imagen hay que abrir las páginas también en Safari (simulador de iPhone): `check_style.mjs` solo usa Chrome.
