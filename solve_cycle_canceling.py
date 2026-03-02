import csv
import os
import networkx as nx
import time
import matplotlib.pyplot as plt

# Rutas de archivos
INPUT_FILE = '/Users/falcon/Library/CloudStorage/GoogleDrive-seermebe@gmail.com/Mi unidad/Temp/networkx/grafo.txt'
OUTPUT_IMAGE = '/Users/falcon/Library/CloudStorage/GoogleDrive-seermebe@gmail.com/Mi unidad/Temp/networkx/solucion_cycle_canceling.png'
OUTPUT_RESIDUAL_IMAGE = '/Users/falcon/Library/CloudStorage/GoogleDrive-seermebe@gmail.com/Mi unidad/Temp/networkx/red_residual.png'
OUTPUT_CYCLE_IMAGE_TEMPLATE = '/Users/falcon/Library/CloudStorage/GoogleDrive-seermebe@gmail.com/Mi unidad/Temp/networkx/ciclo_negativo_iter_{iteration}.png'

def load_graph():
    G = nx.DiGraph()
    if not os.path.exists(INPUT_FILE):
        return None
    
    with open(INPUT_FILE, mode='r', encoding='utf-8') as f:
        # Limpiar caracteres invisibles (U+200B)
        lines = [line.strip().replace('\u200b', '') for line in f]
        reader = csv.DictReader(lines)
        for row in reader:
            u, v = row['Origen'], row['Destino']
            cost = float(row.get('Costo', 0))
            cap = float(row.get('Capacidad​', row.get('Capacidad', 0)))
            if cost > 0 or cap > 0:
                G.add_edge(u, v, weight=cost, capacity=cap, flow=0.0)
    return G

def get_feasible_flow(G, demand=180):
    """Encuentra un flujo factible de valor 'demand'. 
    Usamos un enfoque simple que no necesariamente es el óptimo para asegurar que existan ciclos negativos después."""
    total_flow = 0
    while total_flow < demand:
        R_cap = nx.DiGraph()
        for u, v, d in G.edges(data=True):
            if d['flow'] < d['capacity']:
                R_cap.add_edge(u, v, capacity=d['capacity'] - d['flow'])
        
        try:
            # Usamos shortest_path (por arcos) para encontrar flujo inicial rápido
            path = nx.shortest_path(R_cap, source='1', target='6')
            can_push = min(R_cap[path[i]][path[i+1]]['capacity'] for i in range(len(path)-1))
            push = min(can_push, demand - total_flow)
            
            if push <= 0: break
            for i in range(len(path)-1):
                G[path[i]][path[i+1]]['flow'] += push
            total_flow += push
        except nx.NetworkXNoPath:
            break
            
    print(f"Flujo inicial factible encontrado: {total_flow}")
    return total_flow

def build_residual_network(G):
    """Construye la red residual G_f."""
    R = nx.DiGraph()
    for u, v, d in G.edges(data=True):
        f = d['flow']
        c = d['capacity']
        w = d['weight']
        
        if f < c:
            R.add_edge(u, v, weight=w, capacity=c - f, type='forward')
        if f > 0:
            R.add_edge(v, u, weight=-w, capacity=f, type='backward')
    return R

def visualize_cycle(R, cycle, pos, iteration):
    """Visualiza la red residual resaltando un ciclo negativo detectado."""
    plt.figure(figsize=(14, 8))
    
    cycle_edges = list(zip(cycle, cycle[1:]))
    
    # Dibujar nodos
    nx.draw_networkx_nodes(R, pos, node_color='lightgrey', node_size=2000, edgecolors='black')
    nx.draw_networkx_labels(R, pos, font_size=12, font_weight='bold')
    
    # Dibujar arcos normales
    f_edges = [(u, v) for u, v, d in R.edges(data=True) if d['type'] == 'forward' and (u, v) not in cycle_edges]
    b_edges = [(u, v) for u, v, d in R.edges(data=True) if d['type'] == 'backward' and (u, v) not in cycle_edges]
    
    nx.draw_networkx_edges(R, pos, edgelist=f_edges, edge_color='green', width=1.0, alpha=0.3,
                           arrows=True, arrowsize=20, connectionstyle='arc3, rad=0.1')
    nx.draw_networkx_edges(R, pos, edgelist=b_edges, edge_color='orange', width=1.0, alpha=0.3,
                           arrows=True, arrowsize=20, connectionstyle='arc3, rad=0.2')
    
    # Resaltar el ciclo negativo en ROJO
    nx.draw_networkx_edges(R, pos, edgelist=cycle_edges, edge_color='red', width=4.0, 
                           arrows=True, arrowsize=40, connectionstyle='arc3, rad=0.15', arrowstyle='-|>')
    
    cycle_cost = sum(R[u][v]['weight'] for u, v in cycle_edges)
    plt.title(f"CICLO NEGATIVO DETECTADO (Iteración {iteration})\nCosto del Ciclo: {cycle_cost} | Resaltado en Rojo")
    plt.axis('off')
    filename = OUTPUT_CYCLE_IMAGE_TEMPLATE.format(iteration=iteration)
    plt.savefig(filename)
    print(f"⚠ Ciclo negativo guardado en: {filename}")

def find_negative_cycle_universal(R):
    """Detecta un ciclo negativo en cualquier parte de la red residual."""
    try:
        if nx.negative_edge_cycle(R, weight='weight'):
            for node in R.nodes():
                try:
                    cycle = nx.find_negative_cycle(R, source=node, weight='weight')
                    return cycle
                except (nx.NetworkXUnfeasible, nx.NetworkXNoPath, nx.NodeNotFound):
                    continue
        return None
    except Exception:
        return None

def visualize_residual_network(G, pos, title, filename):
    """Genera la visualización de la red residual."""
    R = build_residual_network(G)
    plt.figure(figsize=(14, 8))
    
    f_edges = [(u, v) for u, v, d in R.edges(data=True) if d['type'] == 'forward']
    b_edges = [(u, v) for u, v, d in R.edges(data=True) if d['type'] == 'backward']
    
    nx.draw_networkx_nodes(R, pos, node_color='lightgrey', node_size=2000, edgecolors='black')
    nx.draw_networkx_labels(R, pos, font_size=12, font_weight='bold')
    
    nx.draw_networkx_edges(R, pos, edgelist=f_edges, edge_color='green', width=2.0, 
                           arrows=True, arrowsize=35, connectionstyle='arc3, rad=0.1', label='Forward',
                           arrowstyle='-|>', min_target_margin=25)
    nx.draw_networkx_edges(R, pos, edgelist=b_edges, edge_color='orange', width=2.0, 
                           arrows=True, arrowsize=35, connectionstyle='arc3, rad=0.2', label='Backward',
                           arrowstyle='-|>', min_target_margin=25)
    
    labels = { (u, v): f"w:{int(d['weight'])}\nr:{int(d['capacity'])}" for u, v, d in R.edges(data=True) }
    
    for (u, v), label in labels.items():
        x1, y1 = pos[u]
        x2, y2 = pos[v]
        rad = 0.1 if R[u][v]['type'] == 'forward' else 0.2
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        dx, dy = x2 - x1, y2 - y1
        length = (dx**2 + dy**2)**0.5
        if length > 0:
            norm_x, norm_y = -dy / length, dx / length
            mx += norm_x * rad * 0.5
            my += norm_y * rad * 0.5
        
        plt.text(mx, my, label, fontsize=7, color='darkgreen' if R[u][v]['type'] == 'forward' else 'darkorange',
                 horizontalalignment='center', verticalalignment='center',
                 bbox=dict(facecolor='white', alpha=0.6, edgecolor='none', pad=1))

    plt.title(title)
    plt.axis('off')
    plt.savefig(filename)

def solve_cycle_canceling(demand=180):
    print(f"--- Iniciando Algoritmo Cycle Canceling (Demanda: {demand}) ---")
    G = load_graph()
    if not G: return
    
    pos = {'1': (0, 0), '2': (1, 1), '4': (1, -1), '3': (2, 0.5), '5': (2, -0.5), '6': (3, 0)}
    start_time = time.time()
    
    # 1. Encontrar flujo factible inicial
    get_feasible_flow(G, demand)
    
    iteration = 0
    cycle_visualized = False
    
    while True:
        iteration += 1
        R = build_residual_network(G)
        cycle = find_negative_cycle_universal(R)
        
        if not cycle:
            print(f"No se encontraron más ciclos negativos tras {iteration-1} iteraciones.")
            break
            
        # Visualizar cada ciclo que encontramos
        visualize_cycle(R, cycle, pos, iteration)
            
        cycle_edges = list(zip(cycle, cycle[1:]))
        delta = min(R[u][v]['capacity'] for u, v in cycle_edges)
        
        cycle_cost = sum(R[u][v]['weight'] for u, v in cycle_edges)
        print(f"Iteración {iteration}: Ciclo {cycle} (Costo: {cycle_cost}, Delta: {delta})")
        
        for u, v in cycle_edges:
            etype = R[u][v]['type']
            if etype == 'forward':
                G[u][v]['flow'] += delta
            else: # backward
                G[v][u]['flow'] -= delta

    end_time = time.time()
    
    # Reportar resultados
    total_cost = sum(d['flow'] * d['weight'] for u, v, d in G.edges(data=True))
    print(f"\n--- Resultados Finales ---")
    print(f"Costo Total: {total_cost:.2f}")
    
    # Visualizaciones Finales
    visualize_residual_network(G, pos, "Red Residual Final (Sin Ciclos Negativos)", OUTPUT_RESIDUAL_IMAGE)
    print(f"✓ Red residual guardada en: {OUTPUT_RESIDUAL_IMAGE}")
    
    # Gráfica de solución (flujos)
    plt.figure(figsize=(14, 7))
    edge_colors = ['blue' if d['flow'] > 0.001 else '#DDDDDD' for u, v, d in G.edges(data=True)]
    edge_widths = [1.5 + (d['flow'] / demand) * 5 if d['flow'] > 0.001 else 0.8 for u, v, d in G.edges(data=True)]
    nx.draw_networkx_nodes(G, pos, node_color='lightgreen', node_size=2500, edgecolors='black')
    nx.draw_networkx_labels(G, pos, font_size=14, font_weight='bold')
    nx.draw_networkx_edges(G, pos, edge_color=edge_colors, width=edge_widths, 
                           arrows=True, arrowsize=40, min_target_margin=30, arrowstyle='-|>')
    labels = { (u, v): f"C:{int(d['capacity'])}-{int(d['flow'])}={int(d['capacity']-d['flow'])}\n$c_{{ij}}$:{int(d['weight'])}" 
              for u, v, d in G.edges(data=True) if d['flow'] > 0.001 }
    nx.draw_networkx_edge_labels(G, pos, edge_labels=labels, font_size=8, font_color='blue')
    plt.title(f"Visualización Final (Klein) | Costo: {total_cost:.2f}")
    plt.axis('off')
    plt.savefig(OUTPUT_IMAGE)
    print(f"✓ Gráfica final guardada en: {OUTPUT_IMAGE}")

if __name__ == "__main__":
    solve_cycle_canceling(180)
