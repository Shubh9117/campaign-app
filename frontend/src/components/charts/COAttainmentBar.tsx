import React from 'react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ReferenceLine,
  ResponsiveContainer,
  Cell,
  Legend,
} from 'recharts';
import { Box, Typography, useTheme } from '@mui/material';
import { COAttainment } from '@/types';

interface COAttainmentBarProps {
  data: COAttainment[];
  target?: number;
  height?: number;
  showLegend?: boolean;
}

interface CustomTooltipProps {
  active?: boolean;
  payload?: Array<{ value: number; payload: COAttainment }>;
  label?: string;
}

const CustomTooltip: React.FC<CustomTooltipProps> = ({ active, payload }) => {
  if (active && payload && payload.length) {
    const d = payload[0].payload;
    return (
      <Box
        sx={{
          bgcolor: 'white',
          border: '1px solid',
          borderColor: 'divider',
          borderRadius: 1,
          p: 1.5,
          boxShadow: 2,
        }}
      >
        <Typography variant="subtitle2" fontWeight={700}>{d.co_code}</Typography>
        <Typography variant="caption" color="text.secondary" display="block">{d.description}</Typography>
        <Typography variant="body2">Score: <strong>{d.avg_score.toFixed(2)}</strong></Typography>
        <Typography variant="body2">Attainment: <strong>{d.attainment_pct.toFixed(1)}%</strong></Typography>
        <Typography variant="body2">Target: <strong>{d.target}%</strong></Typography>
        <Typography
          variant="caption"
          sx={{ color: d.is_attained ? 'success.main' : 'error.main', fontWeight: 700 }}
        >
          {d.is_attained ? '✓ Attained' : '✗ Not Attained'}
        </Typography>
      </Box>
    );
  }
  return null;
};

export const COAttainmentBar: React.FC<COAttainmentBarProps> = ({
  data,
  target = 60,
  height = 300,
  showLegend = true,
}) => {
  const theme = useTheme();

  return (
    <Box sx={{ width: '100%', height }}>
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} margin={{ top: 10, right: 10, left: 0, bottom: 20 }}>
          <CartesianGrid strokeDasharray="3 3" stroke={theme.palette.divider} />
          <XAxis
            dataKey="co_code"
            tick={{ fontSize: 12 }}
            angle={-30}
            textAnchor="end"
            height={50}
          />
          <YAxis
            domain={[0, 100]}
            tickFormatter={(v) => `${v}%`}
            tick={{ fontSize: 12 }}
          />
          <Tooltip content={<CustomTooltip />} />
          {showLegend && (
            <Legend
              formatter={(value) => (value === 'attainment_pct' ? 'Attainment %' : value)}
            />
          )}
          <ReferenceLine
            y={target}
            stroke={theme.palette.error.main}
            strokeDasharray="5 5"
            label={{ value: `Target ${target}%`, position: 'right', fill: theme.palette.error.main, fontSize: 11 }}
          />
          <Bar dataKey="attainment_pct" radius={[4, 4, 0, 0]} maxBarSize={48}>
            {data.map((entry, index) => (
              <Cell
                key={`cell-${index}`}
                fill={entry.is_attained ? theme.palette.success.main : theme.palette.error.main}
              />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </Box>
  );
};

export default COAttainmentBar;
