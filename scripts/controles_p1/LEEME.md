# Análisis de los controles del paper 1 (2026-12-22)

Se corren desde la raíz del repo y necesitan `runs/p1_*` y `runs/barrido_giro_info`. Compilar cada .cpp con
`clang++ -std=c++17 -O3 -Isrc src/{params,genome,controller,world}.cpp scripts/controles_p1/X.cpp -o <salida>`.

- `vara.cpp`, `vara.py`, `vara_tab.py`: miden a todas las presas igual (solas, 2000 pasos, arranque central o uniforme) y en su propio ambiente. `vara_tab.py` lee `vara.csv` de la carpeta actual.
- `busqueda.cpp`, `busqueda.py`: qué hace el depredador cuando no ve a ninguna presa.
- `recta.py`: ventaja de agruparse con el depredador normal y con uno que va recto sin blanco. El segundo binario es `vara.cpp` compilado con una copia de `src/` donde, tras la línea de `pred_const` en `World::step`, se añade
  `if (a.kind == PRED && targets[i] < 0) actions[i].turn = 0.f;`
