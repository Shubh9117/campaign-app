import React from 'react';
import {
  Grid,
  Card,
  CardContent,
  CardHeader,
  Box,
  Typography,
  Button,
  CircularProgress,
  Alert,
  Divider,
  List,
  ListItem,
  ListItemText,
  ListItemSecondaryAction,
  Chip,
} from '@mui/material';
import { Campaign, School, People, TrendingUp, Add } from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { useGetDashboardQuery } from '@/api/analyticsApi';
import { useAuth } from '@/hooks/useAuth';
import StatCard from '@/components/common/StatCard';
import COAttainmentBar from '@/components/charts/COAttainmentBar';
import { formatPercent } from '@/utils/formatters';

const HODDashboard: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useAuth();
  const { data, isLoading, isError } = useGetDashboardQuery();

  if (isLoading) {
    return <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}><CircularProgress /></Box>;
  }

  if (isError) {
    return <Alert severity="error">Failed to load dashboard data.</Alert>;
  }

  const stats = data?.stats ?? {
    total_campaigns: 0, active_campaigns: 0, total_responses: 0,
    avg_response_rate: 0, attained_pos: 0, total_pos: 0, avg_co_attainment: 0,
  };

  const mockCOData = [
    { co_id: '1', co_code: 'CO1', description: 'Apply fundamental knowledge', avg_score: 3.2, attainment_pct: 72, target: 60, is_attained: true, response_count: 45 },
    { co_id: '2', co_code: 'CO2', description: 'Analyze engineering problems', avg_score: 2.9, attainment_pct: 58, target: 60, is_attained: false, response_count: 45 },
    { co_id: '3', co_code: 'CO3', description: 'Design solutions', avg_score: 3.5, attainment_pct: 78, target: 60, is_attained: true, response_count: 42 },
    { co_id: '4', co_code: 'CO4', description: 'Use modern tools', avg_score: 3.1, attainment_pct: 65, target: 60, is_attained: true, response_count: 43 },
    { co_id: '5', co_code: 'CO5', description: 'Communicate effectively', avg_score: 2.7, attainment_pct: 54, target: 60, is_attained: false, response_count: 44 },
  ];

  return (
    <Box>
      <Box sx={{ display: 'flex', gap: 1.5, mb: 3 }}>
        <Button variant="contained" startIcon={<Add />} onClick={() => navigate('/campaigns/new')}>
          New Campaign
        </Button>
        <Button variant="outlined" onClick={() => navigate('/analytics/co-attainment')}>
          CO Attainment
        </Button>
      </Box>

      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Department Campaigns"
            value={stats.total_campaigns}
            icon={<Campaign />}
            iconColor="#1565c0"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Active Campaigns"
            value={stats.active_campaigns}
            icon={<TrendingUp />}
            iconColor="#2e7d32"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Avg CO Attainment"
            value={formatPercent(stats.avg_co_attainment)}
            icon={<School />}
            iconColor="#e65100"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Total Responses"
            value={stats.total_responses}
            icon={<People />}
            iconColor="#6a1b9a"
          />
        </Grid>
      </Grid>

      <Grid container spacing={3}>
        <Grid item xs={12} md={8}>
          <Card>
            <CardHeader
              title="CO Attainment Summary"
              titleTypographyProps={{ variant: 'subtitle1', fontWeight: 700 }}
              action={
                <Button size="small" onClick={() => navigate('/analytics/co-attainment')}>
                  Full View
                </Button>
              }
            />
            <CardContent>
              <COAttainmentBar data={mockCOData} target={60} height={280} />
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={4}>
          <Card sx={{ height: '100%' }}>
            <CardHeader
              title="Campaign Status"
              titleTypographyProps={{ variant: 'subtitle1', fontWeight: 700 }}
            />
            <CardContent sx={{ p: 0 }}>
              <List dense>
                {[
                  { label: 'Active', count: stats.active_campaigns, color: 'success' },
                  { label: 'Draft', count: Math.max(0, stats.total_campaigns - stats.active_campaigns - 2), color: 'default' },
                  { label: 'Closed', count: 2, color: 'error' },
                ].map((item) => (
                  <React.Fragment key={item.label}>
                    <ListItem>
                      <ListItemText primary={item.label} />
                      <ListItemSecondaryAction>
                        <Chip
                          label={item.count}
                          size="small"
                          color={item.color as 'success' | 'default' | 'error'}
                        />
                      </ListItemSecondaryAction>
                    </ListItem>
                    <Divider component="li" />
                  </React.Fragment>
                ))}
              </List>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
};

export default HODDashboard;
