import React from 'react';
import { Chip, ChipProps } from '@mui/material';
import { CampaignStatus } from '@/types';
import { CAMPAIGN_STATUS_LABELS } from '@/utils/constants';

interface StatusChipProps {
  status: CampaignStatus;
  size?: ChipProps['size'];
}

const statusConfig: Record<CampaignStatus, { color: ChipProps['color']; bgcolor: string; textColor: string }> = {
  [CampaignStatus.DRAFT]: { color: 'default', bgcolor: '#f1f5f9', textColor: '#64748b' },
  [CampaignStatus.SCHEDULED]: { color: 'info', bgcolor: '#e1f0f8', textColor: '#0277bd' },
  [CampaignStatus.ACTIVE]: { color: 'success', bgcolor: '#e8f5e9', textColor: '#2e7d32' },
  [CampaignStatus.PAUSED]: { color: 'warning', bgcolor: '#fff3e0', textColor: '#e65100' },
  [CampaignStatus.CLOSED]: { color: 'error', bgcolor: '#ffebee', textColor: '#c62828' },
  [CampaignStatus.ARCHIVED]: { color: 'default', bgcolor: '#eceff1', textColor: '#78909c' },
};

export const StatusChip: React.FC<StatusChipProps> = ({ status, size = 'small' }) => {
  const config = statusConfig[status];
  return (
    <Chip
      label={CAMPAIGN_STATUS_LABELS[status]}
      size={size}
      sx={{
        bgcolor: config.bgcolor,
        color: config.textColor,
        fontWeight: 600,
        fontSize: size === 'small' ? '0.7rem' : '0.8rem',
        border: 'none',
      }}
    />
  );
};

export default StatusChip;
