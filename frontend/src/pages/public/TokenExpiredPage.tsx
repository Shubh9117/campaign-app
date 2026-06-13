import React from 'react';
import {
  Box,
  Typography,
  Paper,
  Button,
} from '@mui/material';
import { ErrorOutline, AccessTime, CheckCircle, Block } from '@mui/icons-material';

type ErrorReason = 'expired' | 'already_submitted' | 'invalid';

interface TokenExpiredPageProps {
  reason?: ErrorReason;
}

const errorConfig: Record<ErrorReason, {
  icon: React.ReactNode;
  color: string;
  bgColor: string;
  title: string;
  message: string;
}> = {
  expired: {
    icon: <AccessTime sx={{ fontSize: 48, color: '#e65100' }} />,
    color: '#e65100',
    bgColor: '#fff3e0',
    title: 'Link Expired',
    message: 'This feedback link has expired. Please contact your institution for a new link.',
  },
  already_submitted: {
    icon: <CheckCircle sx={{ fontSize: 48, color: '#2e7d32' }} />,
    color: '#2e7d32',
    bgColor: '#e8f5e9',
    title: 'Already Submitted',
    message: 'You have already submitted feedback for this campaign. Thank you for your response!',
  },
  invalid: {
    icon: <Block sx={{ fontSize: 48, color: '#c62828' }} />,
    color: '#c62828',
    bgColor: '#ffebee',
    title: 'Invalid Link',
    message: 'This feedback link is invalid or does not exist. Please check the URL and try again.',
  },
};

const TokenExpiredPage: React.FC<TokenExpiredPageProps> = ({ reason = 'invalid' }) => {
  const config = errorConfig[reason] || errorConfig.invalid;

  return (
    <Box
      sx={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        minHeight: '60vh',
      }}
    >
      <Paper
        elevation={0}
        sx={{
          border: '1px solid',
          borderColor: 'divider',
          borderRadius: 3,
          p: 5,
          textAlign: 'center',
          maxWidth: 440,
          width: '100%',
        }}
      >
        <Box
          sx={{
            width: 80,
            height: 80,
            borderRadius: '50%',
            bgcolor: config.bgColor,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            mx: 'auto',
            mb: 3,
          }}
        >
          {config.icon}
        </Box>

        <Typography variant="h5" fontWeight={700} gutterBottom sx={{ color: config.color }}>
          {config.title}
        </Typography>

        <Typography variant="body1" color="text.secondary" sx={{ lineHeight: 1.8 }}>
          {config.message}
        </Typography>
      </Paper>
    </Box>
  );
};

export default TokenExpiredPage;
