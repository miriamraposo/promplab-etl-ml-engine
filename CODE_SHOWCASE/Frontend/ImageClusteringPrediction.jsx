import React, { useState } from 'react';
import { Box, Typography, Button, CircularProgress, Paper, Alert, Grid, Chip, IconButton, Tooltip } from '@mui/material';
import DatasetSelectorModal from './DatasetSelectorModal';
import ConfidenceHelpPopover from './ConfidenceHelpPopover';
import AnalyticsIcon from '@mui/icons-material/Analytics';
import HelpOutlineIcon from '@mui/icons-material/HelpOutline';
import InsightsIcon from '@mui/icons-material/Insights';

/**
 * 🔮 PredictVisionBatch - Inferencia por Lote (Visión)
 * ---------------------------------------------------
 * Extracto que muestra:
 * - Manejo de estado con useState
 * - UX y educación al usuario con Popover
 * - Renderizado adaptativo de resultados visuales
 */
export default function PredictVisionBatchDemo({ modelId }) {
  const [selectedDataset, setSelectedDataset] = useState(null);
  const [predictions, setPredictions] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [helpAnchorEl, setHelpAnchorEl] = useState(null);
  const isHelpOpen = Boolean(helpAnchorEl);

  // === Selección de dataset ===
  const handleDatasetSelected = (dataset) => {
    setSelectedDataset({ id: dataset.id, name: dataset.file_name || dataset.datasetName });
    setPredictions(null);
    setError(null);
  };

  // === Ejecutar predicción ===
  const handlePredict = async () => {
    if (!selectedDataset) return;
    setLoading(true);
    setError(null);
    setPredictions(null);

    try {
      // Llamada al backend y actualización de estado
      // (resumido para portfolio)
      const result = await fakeApiCall(selectedDataset.id);
      setPredictions(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Paper sx={{ p: 3, display: 'flex', flexDirection: 'column', gap: 3 }}>
      <Typography variant="h6">Aplicar Modelo a un Nuevo Dataset de Imágenes</Typography>

      {/* Selección de Dataset */}
      <Paper variant="outlined" sx={{ p: 2, display: 'flex', justifyContent: 'space-between' }}>
        <Typography>{selectedDataset ? `Dataset: ${selectedDataset.name}` : 'Ningún dataset seleccionado'}</Typography>
        <Button variant="contained" startIcon={<AnalyticsIcon />} onClick={() => setModalOpen(true)}>
          Seleccionar Dataset
        </Button>
      </Paper>

      {/* Botón de predicción */}
      <Button
        variant="contained"
        onClick={handlePredict}
        disabled={!selectedDataset || loading}
        startIcon={loading && <CircularProgress size={20} />}
      >
        {loading ? "Generando Predicciones..." : "Generar Predicciones"}
      </Button>

      {error && <Alert severity="error">{error}</Alert>}

      {/* Resultados */}
      {predictions && (
        <Box>
          <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
            <Typography variant="h5">Resultados</Typography>
            <Tooltip title="Entender los resultados">
              <IconButton onClick={(e) => setHelpAnchorEl(e.currentTarget)} size="small">
                <HelpOutlineIcon />
              </IconButton>
            </Tooltip>
          </Box>

          <Grid container spacing={2}>
            {predictions.map((pred, i) => (
              <Grid key={i} item xs={12} sm={6} md={4} lg={3}>
                <Paper variant="outlined">
                  <img src={pred.image_url} alt="" style={{ width: '100%', height: 200, objectFit: 'cover' }} />
                  <Box p={1} textAlign="center">
                    <Typography fontWeight="bold">{pred.predicted_class}</Typography>
                    <Chip icon={<InsightsIcon />} label={`Confianza: ${(pred.confidence*100).toFixed(1)}%`} size="small" />
                  </Box>
                </Paper>
              </Grid>
            ))}
          </Grid>
        </Box>
      )}

      {/* Modales */}
      <DatasetSelectorModal
        open={isModalOpen}
        onClose={() => setModalOpen(false)}
        onDatasetSelect={handleDatasetSelected}
      />
      <ConfidenceHelpPopover
        open={isHelpOpen}
        anchorEl={helpAnchorEl}
        onClose={() => setHelpAnchorEl(null)}
      />
    </Paper>
  );
}
