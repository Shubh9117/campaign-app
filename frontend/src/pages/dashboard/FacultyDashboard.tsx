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
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
} from '@mui/material';
import { Campaign, School, TrendingUp, Add } from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { useGetDashboardQuery } from '@/api/analyticsApi';
import StatCard from '@/components/common/StatCard';
import COAttainmentBar from '@/components/charts/COAttainmentBar';
import { formatPercent } from '@/utils/formatters';

const FacultyDashboard: React.FC = () => {
  const navigate = useNavigate();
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
    { co_id: '1', co_code: 'CO1', description: 'Apply fundamentals', avg_score: 3.4, attainment_pct: 76, target: 60, is_attained: true, response_count: 30 },
    { co_id: '2', co_code: 'CO2', description: 'Problem analysis', avg_score: 3.1, attainment_pct: 62, target: 60, is_attained: true, response_count: 30 },
    { co_id: '3', co_code: 'CO3', description: 'Design solutions', avg_score: 2.8, attainment_pct: 55, target: 60, is_attained: false, response_count: 28 },
  ];

  const myCampaigns = [
    { id: '1', title: 'CO Feedback - Advanced Algorithms', status: 'Active', responses: '28/35', rate: 80 },
    { id: '2', title: 'CO Feedback - Data Structures', status: 'Closed', responses: '42/45', rate: 93 },
    { id: '3', title: 'Exit Survey - S6 Students', status: 'Draft', responses: '0/0', rate: 0 },
  ];

  return (
    <Box>
      <Box sx={{ display: 'flex', gap: 1.5, mb: 3 }}>
        <Button variant="contained" startIcon={<Add />} onClick={() => navigate('/campaigns/new')}>
          New Campaign
        </Button>
      </Box>

      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={6} md={4}>
          <StatCard
            title="My Campaigns"
            value={stats.total_campaigns}
            icon={<Campaign />}
            iconColor="#1565c0"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={4}>
          <StatCard
            title="Avg CO Attainment"
            value={formatPercent(stats.avg_co_attainment)}
            icon={<School />}
            iconColor="#e65100"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={4}>
          <StatCard
            title="Avg Response Rate"
            value={formatPercent(stats.avg_response_rate)}
            icon={<TrendingUp />}
            iconColor="#2e7d32"
          />
        </Grid>
      </Grid>

      <Grid container spacing={3}>
        <Grid item xs={12} md={7}>
          <Card>
            <CardHeader
              title="My CO Attainment"
              titleTypographyProps={{ variant: 'subtitle1', fontWeight: 700 }}
            />
            <CardContent>
              <COAttainmentBar data={mockCOData} target={60} height={250} />
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={5}>
          <Card>
            <CardHeader
              title="My Campaigns"
              titleTypographyProps={{ variant: 'subtitle1', fontWeight: 700 }}
              action={
                <Button size="small" onClick={() => navigate('/campaigns')}>View All</Button>
              }
            />
            <CardContent sx={{ p: 0 }}>
              <Table size="small">
                <TableHead>
                  <TableRow sx={{ '& th': { fontWeight: 700, bgcolor: '#f8fafc' } }}>
                    <TableCell>Title</TableCell>
                    <TableCell align="right">Responses</TableCell>
                    <TableCell align="right">Rate</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {myCampaigns.map((c) => (
                    <TableRow key={c.id} hover sx={{ cursor: 'pointer' }} onClick={() => navigate(`/campaigns/${c.id}`)}>
                      <TableCell>
                        <Typography variant="body2" noWrap sx={{ maxWidth: 180 }}>{c.title}</Typography>
                      </TableCell>
                      <TableCell align="right">
                        <Typography variant="caption">{c.responses}</Typography>
                      </TableCell>
                      <TableCell align="right">
                        <Typography
                          variant="caption"
                          fontWeight={600}
                          color={c.rate >= 60 ? 'success.main' : c.rate > 0 ? 'warning.main' : 'text.secondary'}
                        >
                          {c.rate > 0 ? `${c.rate}%` : '-'}
                        </Typography>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
};

export default FacultyDashboard;
