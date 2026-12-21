import type { DailyAverage, PaginatedReadings, Reading } from '../types';

const API_URL = (import.meta.env.VITE_API_URL || 'http://localhost:8000/api').replace(/\/$/, '');
const query = (sensorId: string, from: string, to: string) => { const p = new URLSearchParams({ sensor_id: sensorId }); if (from) p.set('fecha_inicial', from); if (to) p.set('fecha_final', to); return p; };
async function get<T>(path: string, params: URLSearchParams): Promise<T> { const response = await fetch(`${API_URL}${path}?${params}`); if (!response.ok) throw new Error(`La API respondió ${response.status}`); return response.json() as Promise<T>; }
export const api = {
  latest: (sensorId: string) => get<Reading | null>('/lecturas/ultima', query(sensorId, '', '')),
  readings: (sensorId: string, from: string, to: string, page: number, pageSize = 10, snapshotId?: number) => { const p = query(sensorId, from, to); p.set('page', String(page)); p.set('page_size', String(pageSize)); if (snapshotId !== undefined) p.set('snapshot_id', String(snapshotId)); return get<PaginatedReadings>('/lecturas', p); },
  averages: (sensorId: string, from: string, to: string, snapshotId?: number) => { const p = query(sensorId, from, to); if (snapshotId !== undefined) p.set('snapshot_id', String(snapshotId)); return get<DailyAverage[]>('/lecturas/promedios', p); },
};
