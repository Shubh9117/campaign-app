import React from 'react';
import { Outlet } from 'react-router-dom';
import {
  Box,
  Grid,
  Typography,
  Paper,
  useTheme,
  useMediaQuery,
} from '@mui/material';
import { BubbleChart, CheckCircle } from '@mui/icons-material';

const features = [
  'NBA & NAAC compliant feedback management',
  'Automated CO/PO attainment calculation',
  'AI-powered insights and analysis',
  'Multi-type feedback campaigns',
  'Real-time analytics dashboard',
];

export const AuthLayout: React.FC = () => {
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('md'));

  return (
    <Box
      sx={{
        minHeight: '100vh',
        display: 'flex',
        backgroundColor: '#f5f7fa',
      }}
    >
      <Grid container sx={{ minHeight: '100vh' }}>
        {/* Left Side - Branding */}
        {!isMobile && (
          <Grid
            item
            md={6}
            sx={{
              background: `linear-gradient(135deg, ${theme.palette.primary.dark} 0%, ${theme.palette.primary.main} 60%, #1976d2 100%)`,
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'center',
              alignItems: 'flex-start',
              p: 6,
              color: 'white',
              position: 'relative',
              overflow: 'hidden',
            }}
          >
            {/* Background decoration */}
            <Box
              sx={{
                position: 'absolute',
                top: -80,
                right: -80,
                width: 300,
                height: 300,
                borderRadius: '50%',
                bgcolor: 'rgba(255,255,255,0.05)',
              }}
            />
            <Box
              sx={{
                position: 'absolute',
                bottom: -100,
                left: -60,
                width: 400,
                height: 400,
                borderRadius: '50%',
                bgcolor: 'rgba(255,255,255,0.04)',
              }}
            />

            <Box sx={{ position: 'relative', zIndex: 1 }}>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 4 }}>
                <BubbleChart sx={{ fontSize: 48, mr: 2 }} />
                <Typography variant="h3" fontWeight={800}>
                  AccrediFlow
                </Typography>
              </Box>

              <Typography variant="h5" sx={{ mb: 2, opacity: 0.95 }}>
                Accreditation Feedback Management
              </Typography>
              <Typography variant="body1" sx={{ mb: 4, opacity: 0.8, maxWidth: 420, lineHeight: 1.8 }}>
                Streamline your NBA and NAAC accreditation process with intelligent feedback
                collection, automated attainment calculation, and comprehensive analytics.
              </Typography>

              <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1.5 }}>
                {features.map((feature) => (
                  <Box key={feature} sx={{ display: 'flex', alignItems: 'center', gap: 1.5 }}>
                    <CheckCircle sx={{ fontSize: 20, color: '#a5d6a7' }} />
                    <Typography variant="body2" sx={{ opacity: 0.9 }}>
                      {feature}
                    </Typography>
                  </Box>
                ))}
              </Box>

              <Typography variant="caption" sx={{ mt: 6, opacity: 0.6, display: 'block' }}>
                Compliant with AICTE/UGC guidelines
              </Typography>
            </Box>
          </Grid>
        )}

        {/* Right Side - Form */}
        <Grid
          item
          xs={12}
          md={6}
          sx={{
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'center',
            alignItems: 'center',
            p: { xs: 2, sm: 4 },
          }}
        >
          {isMobile && (
            <Box sx={{ display: 'flex', alignItems: 'center', mb: 4 }}>
              <BubbleChart sx={{ fontSize: 32, mr: 1, color: 'primary.main' }} />
              <Typography variant="h5" fontWeight={700} color="primary.main">
                AccrediFlow
              </Typography>
            </Box>
          )}
          <Paper
            elevation={0}
            sx={{
              width: '100%',
              maxWidth: 440,
              p: { xs: 3, sm: 4 },
              borderRadius: 3,
              border: '1px solid',
              borderColor: 'divider',
            }}
          >
            <Outlet />
          </Paper>
          <Typography variant="caption" color="text.secondary" sx={{ mt: 3, textAlign: 'center' }}>
            © 2024 AccrediFlow. All rights reserved.
          </Typography>
        </Grid>
      </Grid>
    </Box>
  );
};

export default AuthLayout;
