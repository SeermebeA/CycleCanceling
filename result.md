# Resultados de la Ejecución: Cycle Canceling

He verificado el funcionamiento del script [solve_cycle_canceling.py](solve_cycle_canceling.py). El proceso se completó con éxito, optimizando el costo del flujo mediante la detección de un ciclo negativo.

## Resumen de Ejecución
- **Demanda Inicial**: 180 unidades.
- **Flujo Inicial**: 180 unidades encontradas rápidamente.
- **Optimización**: Se detectó 1 ciclo negativo en la primera iteración.
- **Resultado Final**: Costo total de **3180.00**.

## Visualizaciones por Iteración

````carousel
![Ciclo Negativo - Iteración 1](ciclo_negativo_iter_1.png)
<!-- slide -->
![Red Residual Final](red_residual.png)
<!-- slide -->
![Solución Óptima Final](solucion_cycle_canceling.png)
````

### Detalles de la Optimización
El algoritmo detectó el siguiente ciclo negativo:
- **Nodos**: `['3', '2', '5', '6', '3']`
- **Costo del Ciclo**: -4.0
- **Flujo Reasignado ($\delta$)**: 15.0

Esto confirma que el flujo inicial no era el de costo mínimo y que el algoritmo de Klein logró reducir el costo total satisfactoriamente.
