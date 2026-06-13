import React from 'react';
import {
  Card,
  CardContent,
  Box,
  Typography,
  Avatar,
  Chip,
} from '@mui/material';
import { TrendingUp, TrendingDown, TrendingFlat } from '@mui/icons-material';
import { alpha } from '@mui/material/styles';

interface StatCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  icon: React.ReactNode;
  iconColor?: string;
  trend?: number; // positive = up, negative = down
  trendLabel?: string;
  loading?: boolean;
}

export const StatCard: React.FC<StatCardProps> = ({
  title,
  value,
  subtitle,
  icon,
  iconColor = '#1565c0',
  trend,
  trendLabel,
}) => {
  const getTrendIcon = () => {
    if (trend === undefined || trend === 0) return <TrendingFlat fontSize="small" />;
    return trend > 0 ? <TrendingUp fontSize="small" /> : <TrendingDown fontSize="small" />;
  };

  const getTrendColor = () => {
    if (trend === undefined || trend === 0) return 'default';
    return trend > 0 ? 'success' : 'error';
  };

  return (
    <Card sx={{ height: '100%' }}>
      <CardContent sx={{ p: 3 }}>
        <Box sx={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between' }}>
          <Box sx={{ flexGrow: 1 }}>
            <Typography variant="body2" color="text.secondary" fontWeight={500} gutterBottom>
              {title}
            </Typography>
            <Typography variant="h4" fontWeight={700} color="text.primary" sx={{ lineHeight: 1.2, mb: 0.5 }}>
              {value}
            </Typography>
            {subtitle && (
              <Typography variant="caption" color="text.secondary">
                {subtitle}
              </Typography>
            )}
            {trend !== undefined && (
              <Box sx={{ mt: 1 }}>
                <Chip
                  size="small"
                  icon={getTrendIcon()}
                  label={trendLabel || `${Math.abs(trend)}%`}
                  color={getTrendColor() as 'default' | 'success' | 'error'}
                  variant="outlined"
                  sx={{ fontSize: '0.7rem', height: 22 }}
                />
              </Box>
            )}
          </Box>
          <Avatar
            sx={{
              bgcolor: alpha(iconColor, 0.12),
              color: iconColor,
              width: 52,
              height: 52,
              ml: 2,
            }}
          >
            {icon}
          </Avatar>
        </Box>
      </CardContent>
    </Card>
  );
};

export default StatCard;
