import React from 'react';
import {
  Box,
  Typography,
  Tooltip,
  Paper,
} from '@mui/material';
import { getCellHeatmapColor } from '@/utils/formatters';

interface HeatmapCell {
  co_code: string;
  po_code: string;
  strength: 0 | 1 | 2 | 3;
}

interface AttainmentHeatmapProps {
  data: HeatmapCell[];
  co_codes: string[];
  po_codes: string[];
}

const strengthLabels: Record<0 | 1 | 2 | 3, string> = {
  0: 'No relation',
  1: 'Low (1)',
  2: 'Medium (2)',
  3: 'High (3)',
};

export const AttainmentHeatmap: React.FC<AttainmentHeatmapProps> = ({
  data,
  co_codes,
  po_codes,
}) => {
  const getCellStrength = (co: string, po: string): 0 | 1 | 2 | 3 => {
    const cell = data.find((d) => d.co_code === co && d.po_code === po);
    return (cell?.strength ?? 0) as 0 | 1 | 2 | 3;
  };

  return (
    <Box sx={{ overflowX: 'auto' }}>
      <Box sx={{ minWidth: 500 }}>
        {/* Header row */}
        <Box sx={{ display: 'flex', mb: 0.5 }}>
          <Box sx={{ width: 80, flexShrink: 0 }} />
          {po_codes.map((po) => (
            <Box
              key={po}
              sx={{
                flex: 1,
                minWidth: 44,
                textAlign: 'center',
                px: 0.5,
              }}
            >
              <Typography variant="caption" fontWeight={700} color="text.secondary">
                {po}
              </Typography>
            </Box>
          ))}
        </Box>

        {/* Data rows */}
        {co_codes.map((co) => (
          <Box key={co} sx={{ display: 'flex', mb: 0.5, alignItems: 'center' }}>
            <Box sx={{ width: 80, flexShrink: 0, pr: 1 }}>
              <Typography variant="caption" fontWeight={600}>
                {co}
              </Typography>
            </Box>
            {po_codes.map((po) => {
              const strength = getCellStrength(co, po);
              const bgColor = getCellHeatmapColor(strength);
              return (
                <Tooltip
                  key={`${co}-${po}`}
                  title={`${co} → ${po}: ${strengthLabels[strength]}`}
                  placement="top"
                >
                  <Box
                    sx={{
                      flex: 1,
                      minWidth: 44,
                      height: 36,
                      bgcolor: bgColor,
                      border: '1px solid',
                      borderColor: 'divider',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      cursor: strength > 0 ? 'pointer' : 'default',
                      transition: 'transform 0.1s',
                      '&:hover': strength > 0 ? { transform: 'scale(1.1)', zIndex: 1 } : {},
                    }}
                  >
                    {strength > 0 && (
                      <Typography
                        variant="caption"
                        fontWeight={700}
                        sx={{ color: strength === 3 ? 'white' : '#1565c0' }}
                      >
                        {strength}
                      </Typography>
                    )}
                  </Box>
                </Tooltip>
              );
            })}
          </Box>
        ))}

        {/* Legend */}
        <Box sx={{ display: 'flex', gap: 2, mt: 2, flexWrap: 'wrap' }}>
          {([0, 1, 2, 3] as const).map((s) => (
            <Box key={s} sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
              <Box
                sx={{
                  width: 20,
                  height: 20,
                  bgcolor: getCellHeatmapColor(s),
                  border: '1px solid',
                  borderColor: 'divider',
                  borderRadius: 0.5,
                }}
              />
              <Typography variant="caption" color="text.secondary">
                {strengthLabels[s]}
              </Typography>
            </Box>
          ))}
        </Box>
      </Box>
    </Box>
  );
};

export default AttainmentHeatmap;
