//Muestra de codigo partes del codigo de la pagina de limpieza de datos


import React, { useState, useEffect, useMemo } from 'react';
import { supabase } from '../supabaseClient';
import { useNotification } from '../context/NotificationContext';

// Importación de componentes hijos (resumidos para el showcase)
import DiagnosticCard from '../components/dashboard/DiagnosticCard';
import PipelineBuilder from '../components/dashboard/PipelineBuilder';
import ColumnInspector from '../components/dashboard/ColumnInspector';

/**
 * 🚀 DataPrepPage - Orquestador Principal de Limpieza de Datos
 * ------------------------------------------------------------
 * Este componente maneja el estado global de la sesión de limpieza.
 * Implementa el patrón "Human-in-the-Loop" permitiendo al usuario:
 * 1. Ver un diagnóstico inicial (Estadístico + IA).
 * 2. Entrar en un modo "Sandbox" (Interactivo) para probar cambios.
 * 3. Previsualizar el impacto de las transformaciones en tiempo real.
 * 4. Confirmar y persistir los cambios en el Backend.
 */
export default function DataPrepPage() {
    const { datasetId } = useParams();
    const { showNotification } = useNotification();

    // --- ESTADO: Gestión de Sesión y Datos ---
    const [loadState, setLoadState] = useState({ loading: true, data: null });
    
    // Estado para el modo "Sandbox" (Simulación antes de guardar)
    const [isInteractiveMode, setIsInteractiveMode] = useState(false);
    const [sessionPipeline, setSessionPipeline] = useState([]);     // Pasos acumulados
    const [sessionPreviewData, setSessionPreviewData] = useState(null); // Vista previa en vivo
    
    // Estado para Inteligencia Artificial
    const [suggestions, setSuggestions] = useState({});
    const [isFetchingAiSuggestions, setIsFetchingAiSuggestions] = useState(false);

    // ========================================================================
    // 1️⃣ INTEGRACIÓN CON IA (Backend: intelligence/genai_agent.py)
    // ========================================================================
    const fetchAiSuggestions = async () => {
        setIsFetchingAiSuggestions(true);
        try {
            const { data: { session } } = await supabase.auth.getSession();
            
            // Llamada al endpoint que usa Google Gemini para analizar el esquema
            const url = `${import.meta.env.VITE_API_URL}/api/datasets/${datasetId}/get-cleaning-suggestions?intent=general_analysis&mode=full`; 
            
            const response = await fetch(url, { headers: { 'Authorization': `Bearer ${session.access_token}` } });
            const result = await response.json();

            if (result.success) {
                setSuggestions(buildSuggestionsMap(result.suggestions));
                showNotification("Sugerencias de IA cargadas correctamente", "success");
            }
        } catch (err) {
            showNotification(err.message, "error");
        } finally {
            setIsFetchingAiSuggestions(false);
        }
    };

    // ========================================================================
    // 2️⃣ MODO INTERACTIVO "SANDBOX" (Backend: core/pipeline_engine.py)
    // ========================================================================
    const handleEnterInteractiveMode = async () => {
        // Iniciamos una sesión aislada. No modificamos los datos reales todavía.
        setIsInteractiveMode(true);
        setSessionPreviewData(loadState.data.previewData);
        
        try {
            // Obtenemos un diagnóstico "ligero" para la sesión
            const response = await fetch(`${import.meta.env.VITE_API_URL}/api/datasets/${datasetId}/interactive-session-diagnostics`);
            // ... lógica de seteo ...
        } catch (err) {
            // ... manejo de errores ...
        }
    };

    // ========================================================================
    // 3️⃣ PREVISUALIZACIÓN EN TIEMPO REAL (Feedback Loop)
    // ========================================================================
    const recalculatePreview = async (newPipeline) => {
        // Si el usuario agrega un paso (ej: "Eliminar Nulos"), llamamos al backend
        // para que nos devuelva cómo quedaría la tabla, SIN guardar en disco.
        
        setLoadState(prev => ({ ...prev, loading: true }));
        try {
            const { data: { session } } = await supabase.auth.getSession();
            
            const response = await fetch(`${import.meta.env.VITE_API_URL}/api/datasets/recalculate-pipeline-preview`, {
                method: 'POST',
                headers: { 'Authorization': `Bearer ${session.access_token}`, 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    dataset_id: datasetId,
                    steps: newPipeline // Enviamos el array de pasos acumulados
                })
            });

            const result = await response.json();
            
            // Actualizamos la tabla visual con el resultado temporal
            setSessionPipeline(newPipeline);
            setSessionPreviewData(result.preview_data); 
            
        } finally {
            setLoadState(prev => ({ ...prev, loading: false }));
        }
    };

    // ========================================================================
    // 4️⃣ EJECUCIÓN Y PERSISTENCIA (Commit Transaction)
    // ========================================================================
    const handleSavePipeline = async (steps) => {
        // Cuando el usuario confirma, hacemos efectivos los cambios en el archivo real.
        showNotification("Aplicando transformaciones...", "info");
        
        try {
            const response = await fetch(`${import.meta.env.VITE_API_URL}/api/datasets/${datasetId}/apply-pipeline`, {
                method: "POST",
                // ... headers y body ...
            });
            
            // ... Lógica de actualización de estado global y limpieza de sesión ...
            setIsInteractiveMode(false);
            setSessionPipeline([]);
            
            showNotification("Dataset actualizado exitosamente.", "success");
        } catch (err) {
            showNotification(err.message, "error");
        }
    };

    // ========================================================================
    // RENDERIZADO CONDICIONAL (Gestión de Vistas)
    // ========================================================================
    return (
        <Box sx={{ height: '100vh', display: 'flex', flexDirection: 'column' }}>
            
            {/* Toolbar Principal */}
            <DataToolbar 
                onAiSuggest={fetchAiSuggestions}
                isAiLoading={isFetchingAiSuggestions}
                onEnterInteractive={handleEnterInteractiveMode}
            />

            <Box sx={{ display: 'flex', flexGrow: 1 }}>
                
                {/* Panel Izquierdo: Visualización de Datos */}
                <Box sx={{ flex: 1 }}>
                    <TablePreview 
                        // Si estamos en modo interactivo, mostramos la data "fantasma" (sessionPreviewData)
                        // Si no, mostramos la data real guardada (loadState.data)
                        data={isInteractiveMode ? sessionPreviewData : loadState.data?.previewData}
                        suggestions={suggestions}
                    />
                </Box>

                {/* Panel Derecho: Controles y Diagnóstico */}
                <Box sx={{ width: 400 }}>
                    {isInteractiveMode ? (
                        <PipelineBuilder 
                            pipeline={sessionPipeline}
                            onStepAdd={(step) => recalculatePreview([...sessionPipeline, step])}
                            onSave={() => handleSavePipeline(sessionPipeline)}
                        />
                    ) : (
                        <DiagnosticCard 
                            stats={loadState.data?.diagnostics}
                            suggestions={suggestions}
                        />
                    )}
                </Box>
            </Box>
        </Box>
    );
}