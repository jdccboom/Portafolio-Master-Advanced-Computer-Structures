import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Alert, Box, Button, Card, Chip, CircularProgress, Container, FormControl, Grid, IconButton, InputLabel, MenuItem, Pagination, Select, Stack, TextField, Toolbar, Typography } from '@mui/material';
import RefreshRoundedIcon from '@mui/icons-material/RefreshRounded'; import CloudQueueRoundedIcon from '@mui/icons-material/CloudQueueRounded'; import DeviceThermostatRoundedIcon from '@mui/icons-material/DeviceThermostatRounded'; import OpacityRoundedIcon from '@mui/icons-material/OpacityRounded'; import AccessTimeRoundedIcon from '@mui/icons-material/AccessTimeRounded';
import { api } from './services/api'; import type { DailyAverage, PaginatedReadings, Reading } from './types'; import { MetricCard } from './components/MetricCard'; import { TrendChart } from './components/TrendChart'; import { ReadingsTable } from './components/ReadingsTable';
const defaultSensor = import.meta.env.VITE_DEFAULT_SENSOR_ID || 'ESP32-DHT22-01'; const intervalMs = Number(import.meta.env.VITE_REFRESH_INTERVAL_MS || 60000); const dateText = (v?: string) => v ? new Intl.DateTimeFormat('es-CO', { dateStyle: 'medium', timeStyle: 'short', timeZone: 'America/Bogota' }).format(new Date(v)) : '—';
export default function App() { const [sensor, setSensor] = useState(defaultSensor); const [from, setFrom] = useState(''); const [to, setTo] = useState(''); const [latest, setLatest] = useState<Reading | null>(null); const [table, setTable] = useState<PaginatedReadings>({ items: [], total: 0, page: 1, page_size: 10, pages: 0 }); const [averages, setAverages] = useState<DailyAverage[]>([]); const [loading, setLoading] = useState(true); const [error, setError] = useState('');
 const requestSequence = useRef(0);
 const activePage = useRef<{ key: string; page: number; snapshotId?: number; total: number } | null>(null);
 const key = JSON.stringify([sensor, from, to]);
 const load = useCallback(async (page = 1, refresh = true) => {
   const requestId = ++requestSequence.current;
   setLoading(true); setError('');
   const previous = activePage.current;
   const sameQuery = previous?.key === key;
   if (!sameQuery) {
     setLatest(null); setTable({ items: [], total: 0, page: 1, page_size: 10, pages: 0 }); setAverages([]);
   }
   const watermark = !refresh && sameQuery ? previous?.snapshotId : undefined;
   try {
     const [l, r] = await Promise.all([
       api.latest(sensor), api.readings(sensor, from, to, page, 10, watermark),
     ]);
     if (requestId !== requestSequence.current) return;
     if (watermark !== undefined && (r.snapshot_id !== watermark || r.total !== previous?.total)) {
       throw new Error('Las mediciones del periodo cambiaron. Actualiza los datos para iniciar otra consulta.');
     }
     const a = await api.averages(sensor, from, to, r.snapshot_id);
     if (requestId !== requestSequence.current) return;
     activePage.current = { key, page: r.page, snapshotId: r.snapshot_id, total: r.total };
     setLatest(l); setTable(r); setAverages(a);
   } catch (e) {
     if (requestId === requestSequence.current) setError(e instanceof Error ? e.message : 'No fue posible conectar con la API.');
   } finally {
     if (requestId === requestSequence.current) setLoading(false);
   }
 }, [sensor, from, to, key]);
 useEffect(() => {
   void load();
   const timer = window.setInterval(() => {
     const current = activePage.current;
     if (current?.key === key && current.page > 1) void load(current.page, false);
     else void load();
   }, intervalMs);
   return () => { window.clearInterval(timer); ++requestSequence.current; };
 }, [load, key]);
 const historical = useMemo(() => table.items.slice().sort((a, b) => +new Date(a.measured_at) - +new Date(b.measured_at)).map((r) => ({ label: new Intl.DateTimeFormat('es-CO', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit', timeZone: 'America/Bogota' }).format(new Date(r.measured_at)), temperature: r.temperature, humidity: r.humidity })), [table.items]); const daily = averages.map((a) => ({ label: a.date.slice(5), temperature: a.temperature, humidity: a.humidity }));
 return <Box sx={{ minHeight: '100vh', bgcolor: '#f5f8fc' }}><Box sx={{ bgcolor: '#081b33', color: 'white' }}><Container maxWidth="xl"><Toolbar disableGutters sx={{ py: 1.2, gap: 1.5 }}><CloudQueueRoundedIcon sx={{ color: '#46d6b5', fontSize: 32 }} /><Typography variant="h6" fontWeight={800} sx={{ flexGrow: 1 }}>WeatherPulse <Typography component="span" variant="body2" sx={{ color: '#9cb0c8' }}>· estación meteorológica</Typography></Typography><Chip label="Lectura pública" size="small" sx={{ color: '#a8f4df', bgcolor: '#123c4b' }} /></Toolbar></Container></Box><Container maxWidth="xl" sx={{ py: 4 }}><Stack direction={{ xs: 'column', md: 'row' }} alignItems={{ md: 'center' }} justifyContent="space-between" gap={2} mb={3}><Box><Typography variant="h4" fontWeight={850}>Resumen de estación</Typography><Typography color="text.secondary">Monitoreo en tiempo real y comportamiento histórico.</Typography></Box><Stack direction="row" gap={1} alignItems="center"><FormControl size="small" sx={{ minWidth: 190, bgcolor: 'white' }}><InputLabel>Dispositivo</InputLabel><Select value={sensor} label="Dispositivo" onChange={(e) => setSensor(e.target.value)}><MenuItem value={defaultSensor}>{defaultSensor}</MenuItem><MenuItem value="ESP32-DHT22-02">ESP32-DHT22-02</MenuItem></Select></FormControl><IconButton onClick={() => void load()} aria-label="Actualizar" sx={{ bgcolor: 'white' }}><RefreshRoundedIcon /></IconButton></Stack></Stack><Card sx={{ p: 2, mb: 3, border: '1px solid #e7edf5' }}><Stack direction={{ xs: 'column', md: 'row' }} gap={2} alignItems={{ md: 'center' }}><TextField type="date" label="Fecha inicial" value={from} onChange={(e) => setFrom(e.target.value)} InputLabelProps={{ shrink: true }} size="small" /><TextField type="date" label="Fecha final" value={to} onChange={(e) => setTo(e.target.value)} InputLabelProps={{ shrink: true }} size="small" /><Button variant="contained" onClick={() => void load()} startIcon={<RefreshRoundedIcon />}>Actualizar datos</Button><Button onClick={() => { setFrom(''); setTo(''); }}>Limpiar filtros</Button><Typography variant="caption" color="text.secondary" sx={{ ml: 'auto' }}>Actualización automática: {intervalMs / 1000}s</Typography></Stack><Typography variant="caption" color="text.secondary" display="block" mt={1}>Fechas de filtro y promedios en UTC. Horas de las mediciones: Colombia (UTC−5).</Typography></Card>{error && <Alert severity="error" sx={{ mb: 3 }} action={<Button color="inherit" size="small" onClick={() => void load()}>Reintentar</Button>}>{error}</Alert>}{loading && !latest ? <Stack alignItems="center" py={8}><CircularProgress /><Typography color="text.secondary" mt={2}>Consultando lecturas…</Typography></Stack> : <><Grid container spacing={2} mb={3}><Grid item xs={12} sm={6} md={3}><MetricCard label="Temperatura actual" value={latest ? latest.temperature.toFixed(1) : '—'} unit="°C" icon={<DeviceThermostatRoundedIcon />} accent="#ef8354" /></Grid><Grid item xs={12} sm={6} md={3}><MetricCard label="Humedad relativa" value={latest ? latest.humidity.toFixed(1) : '—'} unit="%" icon={<OpacityRoundedIcon />} accent="#3284c7" /></Grid><Grid item xs={12} sm={6} md={3}><MetricCard label="Última lectura" value={latest ? dateText(latest.measured_at) : 'Sin datos'} icon={<AccessTimeRoundedIcon />} accent="#7457d9" /></Grid><Grid item xs={12} sm={6} md={3}><MetricCard label="Dispositivo" value={sensor} icon={<CloudQueueRoundedIcon />} accent="#1ca786" /></Grid></Grid>{!latest && <Alert severity="info" sx={{ mb: 3 }}>No existen lecturas para el dispositivo y rango seleccionados.</Alert>}<Grid container spacing={2} mb={3}><Grid item xs={12} lg={6}><TrendChart title="Evolución de temperatura (página actual)" data={historical} dataKey="temperature" color="#ef8354" unit=" °C" /></Grid><Grid item xs={12} lg={6}><TrendChart title="Evolución de humedad (página actual)" data={historical} dataKey="humidity" color="#3284c7" unit=" %" /></Grid><Grid item xs={12}><TrendChart title="Promedios diarios (UTC)" data={daily} dataKey="temperature" color="#7457d9" unit=" °C" dual /></Grid></Grid><Card sx={{ p: 2, border: '1px solid #e7edf5' }}><Stack direction="row" justifyContent="space-between" alignItems="center" mb={1}><Box><Typography variant="h6" fontWeight={750}>Mediciones históricas</Typography><Typography variant="body2" color="text.secondary">{table.total} registros encontrados</Typography></Box>{loading && <CircularProgress size={22} />}</Stack><ReadingsTable rows={table.items} /><Stack alignItems="center" mt={2}><Pagination count={Math.max(1, table.pages)} page={table.page || 1} onChange={(_, p) => void load(p, false)} color="primary" /></Stack></Card></>}</Container></Box>; }
