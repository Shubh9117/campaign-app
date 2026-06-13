import React from 'react';
import {
  RadialBarChart,
  RadialBar,
  ResponsiveContainer,
  Tooltip,
} from 'recharts';
import { Box, Typography, useTheme } from '@mui/material';

interface ResponseRateGaugeProps {
  rate: number; // 0-100
  size?: number;
}

export const ResponseRateGauge: React.FC<ResponseRateGaugeProps> = ({ rate, size = 200 }) => {
  const theme = useTheme();

  const getColor = () => {
    if (rate >= 75) return theme.palette.success.main;
    if (rate >= 50) return theme.palette.primary.main;
    if (rate >= 25) return theme.palette.warning.main;
    return theme.palette.error.main;
  };

  const data = [
    { name: 'Rate', value: rate, fill: getColor() },
    { name: 'Remaining', value: 100 - rate, fill: theme.palette.grey[200] },
  ];

  return (
    <Box sx={{ position: 'relative', width: size, height: size / 1.2, mx: 'auto' }}>
      <ResponsiveContainer width="100%" height="100%">
        <RadialBarChart
          cx="50%"
          cy="70%"
          innerRadius="60%"
          outerRadius="100%"
          startAngle={180}
          endAngle={0}
          data={data}
        >
          <RadialBar dataKey="value" cornerRadius={4} />
          <Tooltip formatter={(value: number, name: string) => [`${value.toFixed(1)}%`, name]} />
        </RadialBarChart>
      </ResponsiveContainer>
      <Box
        sx={{
          position: 'absolute',
          bottom: 0,
          left: '50%',
          transform: 'translateX(-50%)',
          textAlign: 'center',
        }}
      >
        <Typography variant="h4" fontWeight={700} sx={{ color: getColor(), lineHeight: 1 }}>
          {rate.toFixed(0)}%
        </Typography>
        <Typography variant="caption" color="text.secondary">
          Response Rate
        </Typography>
      </Box>
    </Box>
  );
};

export default ResponseRateGauge;
