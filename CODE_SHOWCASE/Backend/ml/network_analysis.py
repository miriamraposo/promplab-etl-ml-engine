
#Extracto de codigo de Analisis de Redes

import pandas as pd
import networkx as nx
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class NetworkAnalysisService:
    """
    Servicio de Análisis de Grafos (Graph Theory).
    
    Capacidades:
    - Construcción de grafos dirigidos y no dirigidos desde DataFrames.
    - Detección de influencers (PageRank, Centralidad).
    - Optimización de rendimiento para grafos masivos.
    """

    def analyze_graph(
        self, 
        df: pd.DataFrame, 
        source_col: str, 
        target_col: str, 
        directed: bool = True
        ) -> Dict[str, Any]:

        """
        Ejecuta un análisis topológico de la red.
        
        Algoritmos aplicados:
        1. Degree Centrality: Conectividad directa.
        2. Betweenness Centrality: Puentes de información (cuellos de botella).
        3. PageRank: Importancia relativa (algoritmo de Google).
        """
        try:
            # Validación de integridad de datos
            if df is None or df.empty:
                return {"success": False, "error": "Dataset vacío."}
            
            # Construcción del Grafo (NetworkX)
            graph_type = nx.DiGraph() if directed else nx.Graph()
            G = nx.from_pandas_edgelist(df, source=source_col, target=target_col, create_using=graph_type)

            logger.info(f"🕸️ Analizando grafo con {G.number_of_nodes()} nodos y {G.number_of_edges()} aristas.")

            # --- SAFETY CIRCUIT BREAKER ---
            # Protección de memoria RAM: Si el grafo es gigante, evitamos algoritmos O(N^3)
            MAX_NODES = 5000
            if G.number_of_nodes() > MAX_NODES:
                return {
                    "success": False, 
                    "error": f"Grafo demasiado grande ({G.number_of_nodes()} nodos). Límite seguro: {MAX_NODES}."
                }

            # Cálculo de Métricas de Influencia
            pagerank = nx.pagerank(G)
            degree_centrality = nx.degree_centrality(G)
            betweenness = nx.betweenness_centrality(G)

            # Identificación de Top Influencers
            top_nodes = sorted(pagerank.items(), key=lambda x: x[1], reverse=True)[:5]
            top_influencers = [{"node": n, "score": round(s, 4)} for n, s in top_nodes]

            # Serialización para visualización (Frontend)
            return {
                "success": True,
                "data": {
                    "summary": {
                        "nodes": G.number_of_nodes(),
                        "edges": G.number_of_edges(),
                        "top_influencers": top_influencers
                    },
                    "graph_topology": {
                        "nodes": [{"id": str(n)} for n in G.nodes()],
                        "edges": [{"source": str(u), "target": str(v)} for u, v in G.edges()]
                    },
                    "metrics": {
                        "pagerank": pagerank,
                        "betweenness": betweenness
                    }
                }
            }

        except Exception as e:
            logger.error(f"Error en análisis de redes: {e}")
            return {"success": False, "error": str(e)}