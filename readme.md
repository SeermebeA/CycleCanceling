# Descripción del Script: [solve_cycle_canceling.py](src/solve_cycle_canceling.py)

Este script implementa el **Algoritmo de Klein (Cycle Canceling)** para resolver problemas de **Flujo de Costo Mínimo (Min-Cost Flow)**. A continuación se detalla su funcionamiento y estructura.

## 1. Carga de Datos y Preprocesamiento
El script lee la topología del grafo desde [grafo.txt](data/grafo.txt). 
- **Formato**: CSV con columnas `Origen`, `Destino`, `Costo`, `Capacidad`.
- **Limpieza**: Maneja caracteres invisibles (como el espacio de ancho cero `\u200b`) que a veces aparecen al copiar datos.
- **Estructura**: Usa un `networkx.DiGraph` para representar la red.

## 2. Fase 1: Flujo Factible Inicial ([get_feasible_flow](src/solve_cycle_canceling.py#30-54))
Antes de optimizar costos, el algoritmo necesita un flujo inicial que cumpla con la demanda (180 unidades en este caso).
- Utiliza una técnica similar a **Edmonds-Karp** simplificada (buscando caminos más cortos por número de arcos) para empujar flujo desde el nodo `1` (fuente) al `6` (sumidero).

## 3. Fase 2: Optimización por Cancelación de Ciclos
El núcleo del algoritmo es iterativo y se basa en el teorema de que un flujo es de costo mínimo si y solo si su **red residual** no contiene ciclos de costo negativo.

### Proceso por iteración:
1. **Construcción de la Red Residual ([build_residual_network](src/solve_cycle_canceling.py#56-68))**:
   - Crea un arco hacia adelante (*forward*) si queda capacidad ($c_{ij} - f_{ij} > 0$), con el costo original $w_{ij}$.
   - Crea un arco hacia atrás (*backward*) si hay flujo ($f_{ij} > 0$), con el costo negativo $-w_{ij}$.
2. **Detección de Ciclos Negativos ([find_negative_cycle_universal](src/solve_cycle_canceling.py#100-112))**:
   - Utiliza `nx.find_negative_cycle`, que internamente aplica algoritmos como Bellman-Ford o SPFA para encontrar ciclos donde la suma de pesos sea menor a cero.
3. **Cancelación del Ciclo**:
   - Encuentra la capacidad residual mínima ($\delta$) a lo largo del ciclo.
   - Aumenta el flujo en los arcos *forward* y lo disminuye en los *backward* del ciclo original por esa cantidad $\delta$.
   - Esto reduce el costo total del flujo sin alterar el balance de los nodos ni violar capacidades.

## 4. Visualización y Resultados
El script genera tres visualizaciones clave:
- [ciclo_negativo_iter_1.png](output/ciclo_negativo_iter_1.png): Resalta en rojo el primer ciclo detectado para fines pedagógicos.
- [red_residual.png](output/red_residual.png): Muestra el estado final de la red residual (sin ciclos negativos).
- [solucion_cycle_canceling.png](output/solucion_cycle_canceling.png): El grafo original con los flujos óptimos finales, donde el grosor de los arcos es proporcional al flujo enviado.

---
### Observaciones Técnicas
- **Complejidad**: Es un algoritmo pseudo-polinomial en su forma básica. Para redes grandes con capacidades altas, existen versiones controladas (como el escalamiento de capacidades), pero para este ejemplo académico es muy eficiente.

---
# Resultados de la Ejecución

El proceso de optimización se completó con éxito, reduciendo el costo del flujo mediante la detección de un ciclo negativo.

## Resumen de Ejecución
- **Demanda Inicial**: 180 unidades.
- **Flujo Inicial**: 180 unidades encontradas rápidamente.
- **Optimización**: Se detectó 1 ciclo negativo en la primera iteración.
- **Resultado Final**: Costo total de **3180.00**.

## Visualizaciones por Iteración

### 1. Ciclo Negativo Detectado (Iteración 1)
![Visualización del primer Ciclo Negativo detectado](output/ciclo_negativo_iter_1.png)

### 2. Red Residual Final
![Estado final de la Red Residual sin ciclos negativos](output/red_residual.png)

### 3. Solución Óptima Final
![Mapa del grafo original con la Solución Óptima Final](output/solucion_cycle_canceling.png)

### Detalles de la Optimización
El algoritmo detectó el siguiente ciclo negativo:
- **Nodos**: `['3', '2', '5', '6', '3']`
- **Costo del Ciclo**: -4.0
- **Flujo Reasignado ($\delta$)**: 15.0

Esto confirma que el flujo inicial no era el de costo mínimo y que el algoritmo de Klein logró reducir el costo total satisfactoriamente.
