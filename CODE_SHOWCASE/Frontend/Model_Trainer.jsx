import React, { useState, useEffect } from 'react';
import { supabase } from '../supabaseClient';
import { Box, Typography, Button, Select, MenuItem, Checkbox, Chip } from '@mui/material';

/**
 * 🤖 ModelTrainerUI - Interfaz de AutoML No-Code
 * ----------------------------------------------
 * Permite a usuarios de negocio entrenar modelos predictivos sin escribir código.
 * 
 * Flujo de Usuario:
 * 1. Selección del Objetivo (Target Column).
 * 2. Análisis Automático del Problema (Clasificación vs Regresión).
 * 3. Selección de Features (con sugerencias de importancia).
 * 4. Configuración de Hiperparámetros y Entrenamiento.
 */
export default function ModelTrainerUI() {
    const { datasetId } = useParams();
    
    // Estado del Experimento
    const [targetColumn, setTargetColumn] = useState('');
    const [problemType, setProblemType] = useState(null); // 'classification' | 'regression'
    const [featureImportance, setFeatureImportance] = useState({});
    const [selectedFeatures, setSelectedFeatures] = useState([]);
    const [trainingResults, setTrainingResults] = useState(null);

    // ========================================================================
    // 1️⃣ ANÁLISIS AUTOMÁTICO DEL TARGET (Backend: intelligence/analyzer.py)
    // ========================================================================
    const handleTargetColumnSelect = async (column) => {
        setTargetColumn(column);
        
        // El backend analiza la cardinalidad y tipo de dato para sugerir el problema
        const response = await fetch(`${import.meta.env.VITE_API_URL}/api/datasets/${datasetId}/analyze-problem`, {
            method: 'POST',
            body: JSON.stringify({ target_column: column })
        });
        
        const result = await response.json();
        setProblemType(result.data.suggested_problem_type);
        setFeatureImportance(result.data.feature_importance);
        
        // Pre-seleccionar features con alta importancia (> 0.05)
        const smartSelection = Object.keys(result.data.feature_importance)
            .filter(feat => result.data.feature_importance[feat] > 0.05);
        setSelectedFeatures(smartSelection);
    };

    // ========================================================================
    // 2️⃣ ENTRENAMIENTO DEL MODELO (Backend: ml/predictive_engine.py)
    // ========================================================================
    const handleTrainModel = async () => {
        const payload = {
            target_col: targetColumn,
            model_name: "XGBoost", // Default de alto rendimiento
            features: selectedFeatures,
            problem_type: problemType,
            use_smote: problemType === 'classification', // Balanceo automático
            use_cv: true // Validación Cruzada siempre activa
        };

        const response = await fetch(`${import.meta.env.VITE_API_URL}/api/datasets/${datasetId}/train-model`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const result = await response.json();
        setTrainingResults(result.metrics);
    };

    // ========================================================================
    // RENDERIZADO SIMPLIFICADO (UI)
    // ========================================================================
    return (
  <Box sx={{ p: 4 }}>
    <Typography variant="h4" gutterBottom>
      Entrenador de Modelos Inteligente
    </Typography>

    {/* Paso 1: Selección de Objetivo */}
    <FormControl fullWidth sx={{ mb: 3 }}>
      <InputLabel>Columna Objetivo</InputLabel>
      <Select
        value={targetColumn}
        label="Columna Objetivo"
        onChange={(e) => handleTargetColumnSelect(e.target.value)}
      >
        {allColumns.map((col) => (
          <MenuItem key={col.name} value={col.name}>
            {col.name}
          </MenuItem>
        ))}
      </Select>
    </FormControl>

    {problemType && (
      <Chip
        label={`Problema Detectado: ${problemType.toUpperCase()}`}
        color="primary"
        sx={{ mb: 3 }}
      />
    )}

    {/* Paso 2: Selección de Features con Importancia */}
    <Box>
      <Typography variant="h6" gutterBottom>
        Selección de Variables Predictoras
      </Typography>
      {Object.entries(featureImportance)
        .sort(([, a], [, b]) => b - a) // orden descendente por importancia
        .map(([feature, score]) => {
          const categoricalInfo = categoricalFeatures.find(f => f.name === feature);
          const isCategorical = !!categoricalInfo;
          const isSelected = selectedFeatures.includes(feature);

          return (
            <Paper
              key={feature}
              sx={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                p: 1.5,
                mb: 1.5,
                backgroundColor: isSelected ? 'background.paper' : 'action.hover',
                borderLeft: '4px solid',
                borderColor: isSelected ? 'primary.main' : 'divider',
                transition: 'all 0.3s',
              }}
            >
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <Checkbox
                  checked={isSelected}
                  onChange={(e) => handleFeatureSelectionChange(feature, e.target.checked)}
                />
                {isCategorical ? (
                  <TextFieldsIcon fontSize="small" color="action" />
                ) : (
                  <TagIcon fontSize="small" color="action" />
                )}
                <Typography fontWeight="bold">{feature}</Typography>
              </Box>

              <Chip
                label={`Importancia: ${score.toFixed(2)}`}
                size="small"
                color={getImportanceChipColor(score)}
              />
            </Paper>
          );
        })}
    </Box>

    {/* Acción Final */}
    <Button
      variant="contained"
      size="large"
      fullWidth
      sx={{ mt: 4 }}
      onClick={handleExperiment}
      disabled={loading || selectedFeatures.length === 0 || !targetColumn}
    >
      {loading ? 'Entrenando...' : 'Entrenar Modelo (AutoML)'}
    </Button>

    {/* Resultados (Métricas) */}
    {trainingResults && (
      <Box sx={{ mt: 4, p: 2, bgcolor: '#f5f5f5', borderRadius: 2 }}>
        <Typography variant="h6" gutterBottom>
          Resultados del Entrenamiento
        </Typography>
        <pre>{JSON.stringify(trainingResults, null, 2)}</pre>
      </Box>
    )}
  </Box>
);
}