import React from 'react';
import {
  Box,
  Typography,
  Paper,
  Button,
} from '@mui/material';
import { CheckCircle } from '@mui/icons-material';

interface ThankYouPageProps {
  message?: string;
}

const ThankYouPage: React.FC<ThankYouPageProps> = ({
  message = 'Thank you for your valuable feedback!',
}) => {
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
          maxWidth: 480,
          width: '100%',
        }}
      >
        <Box
          sx={{
            width: 80,
            height: 80,
            borderRadius: '50%',
            bgcolor: '#e8f5e9',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            mx: 'auto',
            mb: 3,
          }}
        >
          <CheckCircle sx={{ fontSize: 48, color: 'success.main' }} />
        </Box>

        <Typography variant="h5" fontWeight={700} gutterBottom color="success.main">
          Submitted Successfully!
        </Typography>

        <Typography variant="body1" color="text.secondary" sx={{ mb: 3, lineHeight: 1.8 }}>
          {message}
        </Typography>

        <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
          Your feedback has been recorded and will help improve our programs.
        </Typography>

        <Typography variant="caption" color="text.secondary">
          You may close this window.
        </Typography>
      </Paper>
    </Box>
  );
};

export default ThankYouPage;
