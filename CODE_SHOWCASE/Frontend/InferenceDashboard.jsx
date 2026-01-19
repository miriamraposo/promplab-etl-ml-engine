import React, { useState } from 'react';
import { Box, Typography, Button, CircularProgress, Paper, Alert } from '@mui/material';
import { DataGrid } from '@mui/x-data-grid';
import DatasetSelectorModal from './DatasetSelectorModal';
import HelpPopover from './HelpPopover';

/**
 * 🔮 BatchPrediction - Motor de Inferencia en Lote
 * ------------------------------------------------
 * Fragmento que muestra cómo manejo estado, UX y visualización de resultados.
 */
export default function BatchPredictionDemo({ model }) {
  // === Estado principal ===
  const [selectedDataset, setSelectedDataset] = useState(null);
  const [predictions, setPredictions] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // === Estado del popover educativo ===
  const [helpAnchorEl, setHelpAnchorEl] = useState(null);
  const isHelpOpen = Boolean(helpAnchorEl);

  // === Selección de dataset ===
  const handleDatasetSelected = (dataset) => {
    setSelectedDataset(dataset);
    setPredictions(null); // Limpiamos resultados anteriores
    setError(null);
  };

  // === Ejecución de batch predict ===
  const handlePredict = async () => {
    if (!selectedDataset) {
      setError("Selecciona un dataset primero.");
      return;
    }

    setLoading(true);
    setError(null);
    setPredictions(null);

    try {
      const response = await fetch(
        `${import.meta.env.VITE_API_URL}/api/models/${model.id}/batch-predict`,
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ dataset_id: selectedDataset.datasetId }),
        }
      );
      const result = await response.json();
      if (!result.success) throw new Error(result.error || "Error en la predicción.");

      // Añadimos IDs para DataGrid
      setPredictions(result.data.map((row, idx) => ({ id: idx, ...row })));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  // === Renderizado adaptativo de resultados ===
  const renderResults = () => {
    if (!predictions) return null;

    const columns = Object.keys(predictions[0])
      .filter(k => k !== 'id')
      .map(key => ({ field: key, headerName: key.toUpperCase(), flex: 1 }));

    return (
      <Box sx={{ height: 400, width: '100%' }}>
        <DataGrid rows={predictions} columns={columns} density="compact" />
      </Box>
    );
  };

  return (
    <Paper sx={{ p: 3, display: 'flex', flexDirection: 'column', gap: 3 }}>
      {/* Título */}
      <Typography variant="h5">Aplicar Modelo: {model.modelName}</Typography>

      {/* Paso 1: Selección de dataset */}
      <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
        <Button onClick={() => setHelpAnchorEl(true)}>?</Button>
        <Button variant="outlined" onClick={() => setSelectedDataset({ name: 'Demo Dataset', datasetId: 1 })}>
          Seleccionar Dataset
        </Button>
        <Typography>
          {selectedDataset ? `Seleccionado: ${selectedDataset.name}` : 'Ningún dataset seleccionado'}
        </Typography>
      </Box>

      {/* Paso 2: Ejecutar predicciones */}
      <Button
        variant="contained"
        onClick={handlePredict}
        disabled={!selectedDataset || loading}
        startIcon={loading && <CircularProgress size={20} />}
      >
        {loading ? "Procesando..." : "Generar Predicciones"}
      </Button>

      {/* Mensajes de error */}
      {error && <Alert severity="error">{error}</Alert>}

      {/* Paso 3: Resultados */}
      {renderResults()}

      {/* Popover educativo */}
      <HelpPopover
        open={isHelpOpen}
        anchorEl={helpAnchorEl}
        onClose={() => setHelpAnchorEl(null)}
      />
    </Paper>
  );
}
