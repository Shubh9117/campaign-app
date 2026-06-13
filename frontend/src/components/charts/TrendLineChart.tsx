import React from 'react';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
import { Box, useTheme } from '@mui/material';
import { TrendData } from '@/types';

interface TrendLineChartProps {
  data: TrendData[];
  height?: number;
}

const LINE_COLORS = [
  '#1565c0', '#e65100', '#2e7d32', '#c62828', '#6a1b9a',
  '#00838f', '#f57f17', '#1b5e20', '#880e4f', '#0d47a1',
];

export const TrendLineChart: React.FC<TrendLineChartProps> = ({ data, height = 350 }) => {
  const theme = useTheme();

  if (!data || data.length === 0) {
    return <Box sx={{ height, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>No trend data</Box>;
  }

  // Build flat data by year
  const allYears = Array.from(new Set(data.flatMap((d) => d.data.map((p) => p.year)))).sort();
  const chartData = allYears.map((year) => {
    const entry: Record<string, unknown> = { year };
    data.forEach((series) => {
      const point = series.data.find((p) => p.year === year);
      entry[series.po_code] = point ? parseFloat(point.value.toFixed(1)) : null;
    });
    return entry;
  });

  return (
    <Box sx={{ width: '100%', height }}>
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={chartData} margin={{ top: 10, right: 10, left: 0, bottom: 10 }}>
          <CartesianGrid strokeDasharray="3 3" stroke={theme.palette.divider} />
          <XAxis dataKey="year" tick={{ fontSize: 12 }} />
          <YAxis domain={[0, 100]} tickFormatter={(v) => `${v}%`} tick={{ fontSize: 12 }} />
          <Tooltip
            formatter={(value: number, name: string) => [`${value.toFixed(1)}%`, name]}
          />
          <Legend />
          {data.map((series, index) => (
            <Line
              key={series.po_code}
              type="monotone"
              dataKey={series.po_code}
              name={series.po_code}
              stroke={LINE_COLORS[index % LINE_COLORS.length]}
              strokeWidth={2}
              dot={{ r: 4 }}
              activeDot={{ r: 6 }}
              connectNulls
            />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </Box>
  );
};

export default TrendLineChart;
