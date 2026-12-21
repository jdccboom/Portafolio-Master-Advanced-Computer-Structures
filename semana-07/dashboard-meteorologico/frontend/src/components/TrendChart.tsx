import { Card, CardContent, Typography } from '@mui/material';
import { CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';

type Point = { label: string; temperature?: number; humidity?: number };

export function TrendChart({
  title, data, dataKey, color, unit, dual = false
}: {
  title: string;
  data: Point[];
  dataKey: 'temperature' | 'humidity';
  color: string;
  unit: string;
  dual?: boolean;
}) {
  const primaryName = dataKey === 'temperature' ? 'Temperatura' : 'Humedad';
  return (
    <Card sx={{ height: 360, border: '1px solid #e7edf5' }}>
      <CardContent sx={{ height: '100%' }}>
        <Typography variant="h6" fontWeight={750} mb={2}>{title}</Typography>
        <ResponsiveContainer width="100%" height="85%">
          <LineChart data={data} margin={{ top: 4, right: dual ? 0 : 12, left: -12, bottom: 4 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e8edf3" />
            <XAxis dataKey="label" tick={{ fontSize: 11 }} />
            <YAxis yAxisId="primary" unit={unit} tick={{ fontSize: 11 }}
              domain={dataKey === 'humidity' ? [0, 100] : ['auto', 'auto']} />
            {dual && (
              <YAxis yAxisId="humidity" orientation="right" unit=" %"
                domain={[0, 100]} tick={{ fontSize: 11, fill: '#3284c7' }} />
            )}
            <Tooltip formatter={(value, name) => [
              `${value} ${name === 'Humedad' ? '%' : '°C'}`, name
            ]} />
            <Legend />
            <Line name={primaryName} type="monotone" dataKey={dataKey} yAxisId="primary"
              stroke={color} strokeWidth={3} dot={false} />
            {dual && (
              <Line name="Humedad" type="monotone" dataKey="humidity" yAxisId="humidity"
                stroke="#3284c7" strokeWidth={3} dot={false} />
            )}
          </LineChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
}
