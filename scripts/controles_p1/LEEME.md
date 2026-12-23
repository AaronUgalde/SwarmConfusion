# Análisis de los controles del paper 1 (2026-12-22)

Se corren desde la raíz del repo y necesitan `runs/p1_*` y `runs/barrido_giro_info`. Compilar cada .cpp con
`clang++ -std=c++17 -O3 -Isrc src/{params,genome,controller,world}.cpp scripts/controles_p1/X.cpp -o <salida>`.

- `vara.cpp`, `vara.py`, `vara_tab.py`: miden a todas las presas igual (solas, 2000 pasos, arranque central o uniforme) y en su propio ambiente. `vara_tab.py` lee `vara.csv` de la carpeta actual.
- `busqueda.cpp`, `busqueda.py`: qué hace el depredador cuando no ve a ninguna presa.
- `recta.py`: ventaja de agruparse con el depredador normal y con uno que va recto sin blanco. Se corrió con una copia parchada de `src/`; hoy basta el parámetro `pred_search 1`.
- `recta_evo.py`, `retina_busca.py`: lo mismo con depredadores ya evolucionados (exacto y fijo; retina). De aquí salieron las predicciones de `p1_busqueda_recta_otros`.
- `retina_falla.py`, `valle.py`: por qué falló la predicción de retina a 6°. `valle.py` mide presas de toda densidad contra 12 depredadores por celda; lee los CSV de `vara.py`.

- `reencuentro.cpp`, `reencuentro.py`: qué tan rápido recupera el contacto cada depredador tras perderlo y si eso ordena las celdas con enjambre (solo evaluación, 30 s por juego de presas).
- `ventaja.py`: vivas agrupadas menos dispersas contra los depredadores de 57 celdas (usa el binario de `reencuentro.cpp`; 73 s).
- `sectores.py`: pone el sensor de sectores (`pred_sect`) a exactos ya evolucionados y mide si cazan y si agruparse paga (binario de `reencuentro.cpp`; 21 s).
- `sectores_evo.py`: en los que evolucionaron con ese sensor, desplazamiento sin presas a la vista y cambio de búsqueda (binarios de `busqueda.cpp` y `reencuentro.cpp`; 23 s).
- `trayectoria.cpp`, `trayectoria.py`: bifurcan la misma partida cuando el depredador pierde de vista al grupo (su búsqueda o recta) y eligen el caso mediano para la figura.
- `vueltas_ciego.py`, `vueltas_mapa.py`: si los depredadores dan vueltas al perder al grupo, en cada giro (la primera es la medida buena).
- `lesion.cpp`, `lesion.py`: lesiones en los cerebros (conexiones que enderezan la búsqueda, memoria, entradas de la presa).
- `cambia_busqueda.py`: cambia solo `pred_search` en depredadores ya evolucionados y mide la ventaja de agruparse (usa el binario de `reencuentro.cpp`; 58 s).
- `retina_una.py`: retina que señala a una sola presa frente a la normal: vueltas a ciegas y ventaja de agruparse al cambiar la búsqueda (31 s).
- `nulo.cpp`, `nulo.py`: control de si dar vueltas es adaptación (redes al azar, deriva sin selección) y presas dispersas vivas en el tiempo.
