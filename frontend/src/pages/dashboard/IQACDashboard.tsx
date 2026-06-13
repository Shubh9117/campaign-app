import React from 'react';
import {
  Grid,
  Card,
  CardContent,
  CardHeader,
  Box,
  Typography,
  Button,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  CircularProgress,
  Alert,
  Chip,
} from '@mui/material';
import {
  Campaign,
  TrendingUp,
  People,
  Assessment,
  Add,
  AutoAwesome,
  PictureAsPdf,
  School,
  EmojiEvents,
} from '@mui/icons-material';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from 'recharts';
import { useNavigate } from 'react-router-dom';
import { useGetDashboardQuery } from '@/api/analyticsApi';
import StatCard from '@/components/common/StatCard';
import StatusChip from '@/components/common/StatusChip';
import POAttainmentRadar from '@/components/charts/POAttainmentRadar';
import { formatPercent, formatDate } from '@/utils/formatters';
import { FEEDBACK_TYPE_LABELS } from '@/utils/constants';
import { FeedbackType, CampaignStatus } from '@/types';

const IQACDashboard: React.FC = () => {
  const navigate = useNavigate();
  const { data, isLoading, isError } = useGetDashboardQuery();

  if (isLoading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}>
        <CircularProgress />
      </Box>
    );
  }

  if (isError) {
    return (
      <Alert severity="error">Failed to load dashboard data. Please try again.</Alert>
    );
  }

  const stats = data?.stats ?? {
    total_campaigns: 0, active_campaigns: 0, total_responses: 0,
    avg_response_rate: 0, attained_pos: 0, total_pos: 0, avg_co_attainment: 0,
  };
  const feedback_summary = data?.feedback_summary ?? [];
  const recent_po_attainment = data?.recent_po_attainment ?? [];
  const response_rate_by_type = data?.response_rate_by_type ?? [];

  const barChartData = response_rate_by_type?.map((item) => ({
    name: FEEDBACK_TYPE_LABELS[item.feedback_type as FeedbackType] || item.feedback_type,
    rate: item.rate,
  })) || [];

  return (
    <Box>
      {/* Quick Actions */}
      <Box sx={{ display: 'flex', gap: 1.5, mb: 3, flexWrap: 'wrap' }}>
        <Button
          variant="contained"
          startIcon={<Add />}
          onClick={() => navigate('/campaigns/new')}
        >
          New Campaign
        </Button>
        <Button
          variant="outlined"
          startIcon={<PictureAsPdf />}
          onClick={() => navigate('/reports')}
        >
          Generate Report
        </Button>
        <Button
          variant="outlined"
          startIcon={<AutoAwesome />}
          onClick={() => navigate('/analytics')}
        >
          AI Insights
        </Button>
      </Box>

      {/* Stat Cards */}
      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={6} lg={3}>
          <StatCard
            title="Total Campaigns"
            value={stats.total_campaigns}
            subtitle="All time"
            icon={<Campaign />}
            iconColor="#1565c0"
            trend={5}
            trendLabel="+5 this month"
          />
        </Grid>
        <Grid item xs={12} sm={6} lg={3}>
          <StatCard
            title="Active Campaigns"
            value={stats.active_campaigns}
            subtitle="Currently running"
            icon={<TrendingUp />}
            iconColor="#2e7d32"
          />
        </Grid>
        <Grid item xs={12} sm={6} lg={3}>
          <StatCard
            title="Avg Response Rate"
            value={formatPercent(stats.avg_response_rate)}
            subtitle="Across all campaigns"
            icon={<People />}
            iconColor="#e65100"
            trend={stats.avg_response_rate >= 60 ? 8 : -3}
          />
        </Grid>
        <Grid item xs={12} sm={6} lg={3}>
          <StatCard
            title="Total Responses"
            value={stats.total_responses.toLocaleString()}
            subtitle="All feedback received"
            icon={<Assessment />}
            iconColor="#6a1b9a"
          />
        </Grid>
      </Grid>

      {/* Charts Row */}
      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} md={7}>
          <Card>
            <CardHeader
              title="Response Rate by Feedback Type"
              titleTypographyProps={{ variant: 'subtitle1', fontWeight: 700 }}
            />
            <CardContent>
              <Box sx={{ height: 280 }}>
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={barChartData} margin={{ top: 5, right: 10, left: 0, bottom: 60 }}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis
                      dataKey="name"
                      tick={{ fontSize: 10 }}
                      angle={-40}
                      textAnchor="end"
                      height={70}
                    />
                    <YAxis tickFormatter={(v) => `${v}%`} tick={{ fontSize: 11 }} />
                    <Tooltip formatter={(v: number) => [`${v.toFixed(1)}%`, 'Response Rate']} />
                    <Bar dataKey="rate" radius={[4, 4, 0, 0]} maxBarSize={36}>
                      {barChartData.map((entry, index) => (
                        <Cell
                          key={index}
                          fill={entry.rate >= 60 ? '#2e7d32' : entry.rate >= 40 ? '#e65100' : '#c62828'}
                        />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={5}>
          <Card sx={{ height: '100%' }}>
            <CardHeader
              title="PO Attainment Overview"
              titleTypographyProps={{ variant: 'subtitle1', fontWeight: 700 }}
              action={
                <Button size="small" onClick={() => navigate('/analytics/po-attainment')}>
                  Details
                </Button>
              }
            />
            <CardContent>
              {recent_po_attainment && recent_po_attainment.length > 0 ? (
                <POAttainmentRadar data={recent_po_attainment} height={280} />
              ) : (
                <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: 280 }}>
                  <Typography color="text.secondary" variant="body2">No attainment data</Typography>
                </Box>
              )}
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Attainment Stats */}
      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={4}>
          <StatCard
            title="POs Attained"
            value={`${stats.attained_pos}/${stats.total_pos}`}
            subtitle="Program Outcomes"
            icon={<EmojiEvents />}
            iconColor="#f57c00"
          />
        </Grid>
        <Grid item xs={12} sm={4}>
          <StatCard
            title="Avg CO Attainment"
            value={formatPercent(stats.avg_co_attainment)}
            subtitle="Course Outcomes"
            icon={<School />}
            iconColor="#0277bd"
          />
        </Grid>
        <Grid item xs={12} sm={4}>
          <StatCard
            title="Feedback Types"
            value={feedback_summary?.length ?? 0}
            subtitle="Active modules"
            icon={<Assessment />}
            iconColor="#2e7d32"
          />
        </Grid>
      </Grid>

      {/* Recent Campaigns Table */}
      <Card>
        <CardHeader
          title="Recent Campaigns"
          titleTypographyProps={{ variant: 'subtitle1', fontWeight: 700 }}
          action={
            <Button size="small" onClick={() => navigate('/campaigns')}>
              View All
            </Button>
          }
        />
        <TableContainer>
          <Table size="small">
            <TableHead>
              <TableRow sx={{ '& th': { fontWeight: 700, bgcolor: '#f8fafc' } }}>
                <TableCell>Campaign</TableCell>
                <TableCell>Type</TableCell>
                <TableCell>Status</TableCell>
                <TableCell align="right">Response Rate</TableCell>
                <TableCell align="right">Date</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {feedback_summary && feedback_summary.length > 0 ? (
                feedback_summary.slice(0, 5).map((item, idx) => (
                  <TableRow key={idx} hover>
                    <TableCell>
                      {FEEDBACK_TYPE_LABELS[item.feedback_type as FeedbackType]} Campaign
                    </TableCell>
                    <TableCell>
                      <Chip
                        label={FEEDBACK_TYPE_LABELS[item.feedback_type as FeedbackType]}
                        size="small"
                        color="primary"
                        variant="outlined"
                        sx={{ fontSize: '0.7rem' }}
                      />
                    </TableCell>
                    <TableCell>
                      <StatusChip status={CampaignStatus.ACTIVE} />
                    </TableCell>
                    <TableCell align="right">
                      <Typography
                        variant="body2"
                        fontWeight={600}
                        color={item.avg_response_rate >= 60 ? 'success.main' : 'error.main'}
                      >
                        {formatPercent(item.avg_response_rate)}
                      </Typography>
                    </TableCell>
                    <TableCell align="right">
                      <Typography variant="caption" color="text.secondary">
                        {formatDate(new Date().toISOString())}
                      </Typography>
                    </TableCell>
                  </TableRow>
                ))
              ) : (
                <TableRow>
                  <TableCell colSpan={5} align="center" sx={{ py: 4 }}>
                    <Typography variant="body2" color="text.secondary">
                      No campaigns yet. Create your first campaign.
                    </Typography>
                  </TableCell>
                </TableRow>
              )}
            </TableBody>
          </Table>
        </TableContainer>
      </Card>
    </Box>
  );
};

export default IQACDashboard;
