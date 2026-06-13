import React from 'react';
import { Outlet } from 'react-router-dom';
import { Box, AppBar, Toolbar, Typography, Container, Divider } from '@mui/material';
import { BubbleChart } from '@mui/icons-material';

export const PublicLayout: React.FC = () => {
  return (
    <Box sx={{ minHeight: '100vh', display: 'flex', flexDirection: 'column', bgcolor: '#f5f7fa' }}>
      <AppBar position="static" color="primary" elevation={1}>
        <Toolbar>
          <BubbleChart sx={{ mr: 1, fontSize: 28 }} />
          <Typography variant="h6" fontWeight={700}>
            AccrediFlow
          </Typography>
        </Toolbar>
      </AppBar>

      <Container maxWidth="md" sx={{ flexGrow: 1, py: 4 }}>
        <Outlet />
      </Container>

      <Box component="footer" sx={{ py: 2, bgcolor: 'white', borderTop: '1px solid', borderColor: 'divider' }}>
        <Typography variant="caption" color="text.secondary" align="center" display="block">
          © 2024 AccrediFlow — Secure Feedback Platform
        </Typography>
      </Box>
    </Box>
  );
};

export default PublicLayout;
