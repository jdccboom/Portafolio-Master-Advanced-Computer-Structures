export type Reading = { id: number; sensor_id: string; measured_at: string; temperature: number; humidity: number };
export type DailyAverage = { date: string; temperature: number; humidity: number };
export type PaginatedReadings = { items: Reading[]; total: number; page: number; page_size: number; pages: number; snapshot_id?: number };
