import React, { useState, useEffect } from 'react';
import { supabase } from '../supabaseClient';
import { Box, Typography, Button, CircularProgress } from '@mui/material';
import ClusteringControlPanel from '../components/dashboard/ClusteringControlPanel';
import ClusteringResultsModal from '../components/dashboard/ClusteringResultsModal';

/**
 * 🧩 ClusteringWorkbench - Laboratorio de Segmentación No Supervisada
 * -------------------------------------------------------------------
 * Entorno de trabajo para descubrir patrones ocultos en los datos (Clustering).
 * 
 * Funcionalidades Clave:
 * - Selección de Algoritmo (K-Means / DBSCAN).
 * - Asistente de Hiperparámetros (Método del Codo para K, KNN-Distance para Epsilon).
 * - Visualización de Resultados (Scatter Plot PCA 2D).
 * - Persistencia de Modelos.
 */
export default function ClusteringWorkbench() {
    const { datasetId } = useParams();
    
    // Estado del Análisis
    const [clusteringResult, setClusteringResult] = useState(null);
    const [isAnalyzing, setIsAnalyzing] = useState(false);
    const [suggestedParams, setSuggestedParams] = useState(null);

    // ========================================================================
    // 1️⃣ ASISTENTE DE HIPERPARÁMETROS (AutoML)
    // ========================================================================
    // Llama al backend para calcular métricas que ayuden a elegir K o Epsilon.
    useEffect(() => {
        const fetchSuggestions = async () => {
            const response = await fetch(`${import.meta.env.VITE_API_URL}/api/datasets/${datasetId}/suggest-clustering-params`);
            const result = await response.json();
            
            if (result.success) {
                // El backend devuelve sugerencias basadas en Silueta o Codo
                setSuggestedParams(result.suggestions);
            }
        };
        fetchSuggestions();
    }, [datasetId]);

    // ========================================================================
    // 2️⃣ EJECUCIÓN DEL ANÁLISIS (Backend: ml/clustering_service.py)
    // ========================================================================
    const handleRunAnalysis = async (config) => {
        setIsAnalyzing(true);
        try {
            const { algorithm, parameters } = config;
            
            const response = await fetch(`${import.meta.env.VITE_API_URL}/api/datasets/${datasetId}/run-clustering-analysis`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ algorithm, parameters })
            });
            
            const result = await response.json();
            
            if (result.success) {
                // El resultado incluye etiquetas, centroides y coordenadas PCA para graficar
                setClusteringResult(result);
            }
        } finally {
            setIsAnalyzing(false);
        }
    };

    // ========================================================================
    // 3️⃣ PERSISTENCIA DEL MODELO
    // ========================================================================
    const handleSaveModel = async (metadata) => {
        // Guarda el modelo serializado (joblib) y los nombres de los clústeres
        await fetch(`${import.meta.env.VITE_API_URL}/api/datasets/${datasetId}/train-clustering-model`, {
            method: 'POST',
            body: JSON.stringify(metadata)
        });
    };

    // ========================================================================
    // RENDERIZADO (Layout Principal)
    // ========================================================================
    return (
        <Box sx={{ display: 'flex', height: '100vh', p: 2, gap: 2 }}>
            
            {/* Panel Izquierdo: Visualización de Datos + Clusters */}
            <Box sx={{ flex: 2 }}>
                {/* Componente que pinta la tabla y colorea las filas según el clúster asignado */}
                <TablePreview 
                    data={clusteringResult ? mergeDataWithClusters(originalData, clusteringResult) : originalData} 
                />
            </Box>

            {/* Panel Derecho: Configuración y Control */}
            <Box sx={{ flex: 1 }}>
                <ClusteringControlPanel 
                    onRunAnalysis={handleRunAnalysis}
                    isAnalyzing={isAnalyzing}
                    suggestions={suggestedParams} // Pasamos las sugerencias de la IA/AutoML
                />
            </Box>

            {/* Modal de Resultados Detallados (Métricas: Silueta, Inercia) */}
            {clusteringResult && (
                <ClusteringResultsModal 
                    results={clusteringResult}
                    onSave={handleSaveModel}
                />
            )}
        </Box>
    );
}