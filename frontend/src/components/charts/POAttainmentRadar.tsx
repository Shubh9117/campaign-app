import React from 'react';
import {
  RadarChart,
  Radar,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  ResponsiveContainer,
  Tooltip,
  Legend,
} from 'recharts';
import { Box, useTheme } from '@mui/material';
import { POAttainment } from '@/types';

interface POAttainmentRadarProps {
  data: POAttainment[];
  height?: number;
  showTarget?: boolean;
}

interface CustomTooltipProps {
  active?: boolean;
  payload?: Array<{ value: number; name: string; payload: { po_code: string; po_title: string } }>;
}

const CustomTooltip: React.FC<CustomTooltipProps> = ({ active, payload }) => {
  if (active && payload && payload.length) {
    const { po_code, po_title } = payload[0].payload;
    return (
      <Box
        sx={{
          bgcolor: 'white',
          border: '1px solid',
          borderColor: 'divider',
          borderRadius: 1,
          p: 1.5,
          boxShadow: 2,
          maxWidth: 200,
        }}
      >
        <strong>{po_code}</strong>: {po_title}
        {payload.map((p) => (
          <Box key={p.name}>
            {p.name}: <strong>{p.value.toFixed(1)}%</strong>
          </Box>
        ))}
      </Box>
    );
  }
  return null;
};

export const POAttainmentRadar: React.FC<POAttainmentRadarProps> = ({
  data,
  height = 350,
  showTarget = true,
}) => {
  const theme = useTheme();

  const chartData = data.map((po) => ({
    po_code: po.po_code,
    po_title: po.po_title,
    final_attainment: parseFloat(po.final_attainment.toFixed(1)),
    target: po.target,
    direct: parseFloat(po.direct_attainment.toFixed(1)),
    indirect: parseFloat(po.indirect_attainment.toFixed(1)),
  }));

  return (
    <Box sx={{ width: '100%', height }}>
      <ResponsiveContainer width="100%" height="100%">
        <RadarChart data={chartData} margin={{ top: 10, right: 30, bottom: 10, left: 30 }}>
          <PolarGrid />
          <PolarAngleAxis dataKey="po_code" tick={{ fontSize: 11 }} />
          <PolarRadiusAxis angle={90} domain={[0, 100]} tick={{ fontSize: 9 }} tickCount={5} />
          <Radar
            name="Final Attainment"
            dataKey="final_attainment"
            stroke={theme.palette.primary.main}
            fill={theme.palette.primary.main}
            fillOpacity={0.25}
            strokeWidth={2}
          />
          {showTarget && (
            <Radar
              name="Target"
              dataKey="target"
              stroke={theme.palette.error.main}
              fill="none"
              strokeWidth={1.5}
              strokeDasharray="5 5"
            />
          )}
          <Tooltip content={<CustomTooltip />} />
          <Legend />
        </RadarChart>
      </ResponsiveContainer>
    </Box>
  );
};

export default POAttainmentRadar;
