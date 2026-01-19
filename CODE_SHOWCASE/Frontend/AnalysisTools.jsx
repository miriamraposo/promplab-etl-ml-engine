import React, { useState, useEffect, useRef, useMemo } from 'react';
import { 
    LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, 
    ResponsiveContainer, Area 
} from 'recharts';
import ForceGraph2D from 'react-force-graph-2d'; // 📦 Librería real de grafos
import { Box, Typography, Button, TextField, Select, MenuItem, Paper, Grid, Switch, FormControlLabel } from '@mui/material';

/**
 * 🔬 AnalysisTools - Suite de Analítica Avanzada
 * ----------------------------------------------
 * Este archivo demuestra versatilidad técnica integrando tres paradigmas diferentes:
 * 1. Series Temporales (Predicción).
 * 2. Simulación Numérica (Sensibilidad).
 * 3. Teoría de Grafos (Visualización de Redes).
 */

// ============================================================================
// 1️⃣ SERIES TEMPORALES (Forecasting Lab)
// ============================================================================
export const TimeSeriesForecaster = ({ data, onRunForecast }) => {
    const [model, setModel] = useState('ARIMA');
    const [periods, setPeriods] = useState(30);

    return (
        <Paper sx={{ p: 3, mb: 4 }}>
            <Typography variant="h6" gutterBottom>Laboratorio de Pronósticos (Time Series)</Typography>
            
            <Box sx={{ display: 'flex', gap: 2, mb: 3 }}>
                <Select value={model} onChange={(e) => setModel(e.target.value)} size="small">
                    <MenuItem value="ARIMA">ARIMA (Clásico)</MenuItem>
                    <MenuItem value="Holt-Winters">Holt-Winters (Estacional)</MenuItem>
                    <MenuItem value="XGBoost">XGBoost (ML Temporal)</MenuItem>
                </Select>
                <TextField 
                    label="Horizonte (días)" 
                    type="number" 
                    size="small" 
                    value={periods} 
                    onChange={(e) => setPeriods(e.target.value)} 
                />
                <Button variant="contained" onClick={() => onRunForecast(model, periods)}>
                    Generar Pronóstico
                </Button>
            </Box>

            <div style={{ height: 350, width: '100%' }}>
                <ResponsiveContainer>
                    <LineChart data={data} margin={{ top: 5, right: 20, left: -10, bottom: 5 }}>
                        <defs>
                            <linearGradient id="confidenceArea" x1="0" y1="0" x2="0" y2="1">
                                <stop offset="5%" stopColor="#1976d2" stopOpacity={0.2}/>
                                <stop offset="95%" stopColor="#1976d2" stopOpacity={0}/>
                            </linearGradient>
                        </defs>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="ds" />
                        <YAxis />
                        <Tooltip />
                        <Legend />
                        <Line type="monotone" dataKey="y" name="Histórico" stroke="#82ca9d" strokeWidth={2} dot={false} />
                        <Line type="monotone" dataKey="yhat" name="Predicción" stroke="#1976d2" strokeWidth={2} dot={false} />
                        <Area type="monotone" dataKey="yhat_upper" stroke="none" fill="url(#confidenceArea)" />
                        <Area type="monotone" dataKey="yhat_lower" stroke="none" fill="url(#confidenceArea)" />
                    </LineChart>
                </ResponsiveContainer>
            </div>
        </Paper>
    );
};

// ============================================================================
// 2️⃣ ANÁLISIS DE SENSIBILIDAD (What-If Simulation)
// ============================================================================
export const SensitivitySimulator = ({ model }) => {
    return (
        <Paper sx={{ p: 3, mb: 4 }}>
            <Typography variant="h6">Simulador de Escenarios (Ceteris Paribus)</Typography>
            <Typography variant="body2" color="textSecondary" paragraph>
                Analiza cómo varía la predicción al modificar una variable mientras las demás permanecen constantes.
            </Typography>
            
            <div style={{ height: 300, width: '100%', marginTop: 20 }}>
                <ResponsiveContainer>
                    <LineChart data={model?.simulationResults || []}>
                        <XAxis dataKey="feature_value" />
                        <YAxis label={{ value: 'Predicción', angle: -90, position: 'insideLeft' }} />
                        <Tooltip />
                        <Line type="monotone" dataKey="prediction" stroke="#8884d8" strokeWidth={3} dot />
                    </LineChart>
                </ResponsiveContainer>
            </div>
        </Paper>
    );
};

// ============================================================================
// 3️⃣ ANÁLISIS DE REDES (Network Explorer) - ¡ACTUALIZADO! 🕸️
// ============================================================================
export const NetworkExplorer = ({ graphData, metrics, onAnalyze }) => {
    const fgRef = useRef();
    const [directed, setDirected] = useState(true);

    // Auto-focus cuando cargan los datos
    useEffect(() => {
        if (fgRef.current && graphData) {
            fgRef.current.zoomToFit(400);
        }
    }, [graphData]);

    return (
        <Paper sx={{ p: 3 }}>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 2 }}>
                <Typography variant="h6">Topología de Redes (Network Science)</Typography>
                <FormControlLabel 
                    control={<Switch checked={directed} onChange={(e) => setDirected(e.target.checked)} />} 
                    label="Grafo Dirigido" 
                />
                <Button variant="outlined" onClick={() => onAnalyze(directed)}>
                    Ejecutar PageRank
                </Button>
            </Box>
            
            <Grid container spacing={2}>
                {/* Panel de Métricas */}
                <Grid item xs={12} md={3}>
                    <Box sx={{ p: 2, border: '1px solid #eee', borderRadius: 2, height: '100%' }}>
                        <Typography variant="subtitle2" color="primary" gutterBottom>
                            Top Influencers (PageRank)
                        </Typography>
                        {metrics?.top_nodes?.length > 0 ? (
                            metrics.top_nodes.map((node, i) => (
                                <Box key={i} sx={{ display: 'flex', justifyContent: 'space-between', my: 1, borderBottom: '1px dashed #eee' }}>
                                    <Typography variant="body2" fontWeight="bold">{node.id}</Typography>
                                    <Typography variant="caption">{node.score.toFixed(4)}</Typography>
                                </Box>
                            ))
                        ) : (
                            <Typography variant="caption" color="textSecondary">Sin datos procesados</Typography>
                        )}
                        
                        <Box sx={{ mt: 3 }}>
                            <Typography variant="caption" display="block">Nodos: {metrics?.total_nodes || 0}</Typography>
                            <Typography variant="caption" display="block">Aristas: {metrics?.total_edges || 0}</Typography>
                        </Box>
                    </Box>
                </Grid>

                {/* Área de Visualización (Force Graph Real) */}
                <Grid item xs={12} md={9}>
                    <Box sx={{ 
                        height: 400, 
                        border: '1px solid #ccc', 
                        borderRadius: 2, 
                        overflow: 'hidden',
                        position: 'relative' 
                    }}>
                        {graphData ? (
                            <ForceGraph2D
                                ref={fgRef}
                                width={800} // En producción usaríamos useResizeDetector
                                height={400}
                                graphData={graphData}
                                nodeLabel="id"
                                nodeAutoColorBy="group"
                                linkDirectionalArrowLength={directed ? 6 : 0}
                                linkDirectionalArrowRelPos={1}
                                onNodeClick={(node) => {
                                    fgRef.current.centerAt(node.x, node.y, 1000);
                                    fgRef.current.zoom(8, 500);
                                }}
                            />
                        ) : (
                            <Box sx={{ display: 'flex', height: '100%', alignItems: 'center', justifyContent: 'center' }}>
                                <Typography color="textSecondary">Configura columnas Origen/Destino para visualizar</Typography>
                            </Box>
                        )}
                    </Box>
                </Grid>
            </Grid>
        </Paper>
    );
};