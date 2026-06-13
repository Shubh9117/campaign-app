import React from 'react';
import { Box, LinearProgress, Typography, Tooltip } from '@mui/material';

interface ResponseRateBarProps {
  submitted: number;
  total: number;
  showLabel?: boolean;
}

export const ResponseRateBar: React.FC<ResponseRateBarProps> = ({
  submitted,
  total,
  showLabel = true,
}) => {
  const percent = total > 0 ? Math.round((submitted / total) * 100) : 0;

  const getColor = (): 'error' | 'warning' | 'success' | 'primary' => {
    if (percent >= 75) return 'success';
    if (percent >= 50) return 'primary';
    if (percent >= 25) return 'warning';
    return 'error';
  };

  return (
    <Tooltip title={`${submitted} of ${total} responses (${percent}%)`}>
      <Box sx={{ minWidth: 100 }}>
        {showLabel && (
          <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 0.5 }}>
            <Typography variant="caption" color="text.secondary">
              {submitted}/{total}
            </Typography>
            <Typography variant="caption" fontWeight={600} color={`${getColor()}.main`}>
              {percent}%
            </Typography>
          </Box>
        )}
        <LinearProgress
          variant="determinate"
          value={percent}
          color={getColor()}
          sx={{ height: 6, borderRadius: 3 }}
        />
      </Box>
    </Tooltip>
  );
};

export default ResponseRateBar;
