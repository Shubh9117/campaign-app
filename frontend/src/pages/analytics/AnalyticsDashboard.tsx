import React, { useState } from 'react';
import {
  Box,
  Grid,
  Card,
  CardContent,
  CardHeader,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Button,
  Typography,
  CircularProgress,
  Alert,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
} from '@mui/material';
import {
  GetApp,
  PictureAsPdf,
  EmojiEvents,
  School,
  People,
  TrendingUp,
} from '@mui/icons-material';
import { useGetDashboardQuery, useGetCOAttainmentQuery, useGetPOAttainmentQuery, useGetTrendsQuery } from '@/api/analyticsApi';
import PageHeader from '@/components/common/PageHeader';
import StatCard from '@/components/common/StatCard';
import POAttainmentRadar from '@/components/charts/POAttainmentRadar';
import COAttainmentBar from '@/components/charts/COAttainmentBar';
import TrendLineChart from '@/components/charts/TrendLineChart';
import { formatPercent } from '@/utils/formatters';
import { ACADEMIC_YEARS } from '@/utils/constants';

const AnalyticsDashboard: React.FC = () => {
  const [program, setProgram] = useState('btech-cse');
  const [academicYear, setAcademicYear] = useState('2024-25');

  const { data: dashboardData, isLoading: dashLoading } = useGetDashboardQuery();
  const { data: poData, isLoading: poLoading } = useGetPOAttainmentQuery({ program_id: program, academic_year: academicYear });
  const { data: coData, isLoading: coLoading } = useGetCOAttainmentQuery({ academic_year: academicYear });
  const { data: trendData } = useGetTrendsQuery({ program_id: program, years: 3 });

  const isLoading = dashLoading || poLoading;

  if (isLoading && !dashboardData) {
    return <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}><CircularProgress /></Box>;
  }

  const stats = dashboardData?.stats;
  const poItems = poData || [];
  const coItems = coData || [];
  const belowTarget = poItems.filter((p) => !p.is_attained);

  return (
    <Box>
      <PageHeader
        title="Analytics"
        subtitle="Comprehensive attainment and feedback analytics"
        breadcrumbs={[{ label: 'Dashboard', path: '/' }, { label: 'Analytics' }]}
        action={
          <Box sx={{ display: 'flex', gap: 1 }}>
            <Button variant="outlined" startIcon={<GetApp />}>Export Excel</Button>
            <Button variant="contained" startIcon={<PictureAsPdf />}>Export PDF</Button>
          </Box>
        }
      />

      {/* Filters */}
      <Grid container spacing={2} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={4} md={3}>
          <FormControl fullWidth size="small">
            <InputLabel>Program</InputLabel>
            <Select value={program} label="Program" onChange={(e) => setProgram(e.target.value)}>
              <MenuItem value="btech-cse">B.Tech CSE</MenuItem>
              <MenuItem value="btech-ece">B.Tech ECE</MenuItem>
              <MenuItem value="btech-mech">B.Tech Mechanical</MenuItem>
              <MenuItem value="mtech-cse">M.Tech CSE</MenuItem>
            </Select>
          </FormControl>
        </Grid>
        <Grid item xs={12} sm={4} md={3}>
          <FormControl fullWidth size="small">
            <InputLabel>Academic Year</InputLabel>
            <Select value={academicYear} label="Academic Year" onChange={(e) => setAcademicYear(e.target.value)}>
              {ACADEMIC_YEARS.map((y) => <MenuItem key={y} value={y}>{y}</MenuItem>)}
            </Select>
          </FormControl>
        </Grid>
      </Grid>

      {/* Summary Stats */}
      {stats && (
        <Grid container spacing={3} sx={{ mb: 3 }}>
          <Grid item xs={12} sm={6} md={3}>
            <StatCard
              title="POs Attained"
              value={`${stats.attained_pos}/${stats.total_pos}`}
              subtitle="Program Outcomes"
              icon={<EmojiEvents />}
              iconColor="#e65100"
            />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <StatCard
              title="Avg CO Attainment"
              value={formatPercent(stats.avg_co_attainment)}
              subtitle="Course Outcomes"
              icon={<School />}
              iconColor="#1565c0"
            />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <StatCard
              title="Avg Response Rate"
              value={formatPercent(stats.avg_response_rate)}
              subtitle="Across campaigns"
              icon={<People />}
              iconColor="#2e7d32"
            />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <StatCard
              title="Total Feedback"
              value={stats.total_responses.toLocaleString()}
              subtitle="All responses"
              icon={<TrendingUp />}
              iconColor="#6a1b9a"
            />
          </Grid>
        </Grid>
      )}

      {/* Charts Row 1 */}
      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} md={6}>
          <Card>
            <CardHeader
              title="PO Attainment Radar"
              titleTypographyProps={{ variant: 'subtitle1', fontWeight: 700 }}
              subheader={`${program.toUpperCase()} | ${academicYear}`}
            />
            <CardContent>
              {poLoading ? (
                <Box sx={{ display: 'flex', justifyContent: 'center', py: 4 }}><CircularProgress /></Box>
              ) : poItems.length > 0 ? (
                <POAttainmentRadar data={poItems} height={320} />
              ) : (
                <Alert severity="info">No PO data available</Alert>
              )}
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card>
            <CardHeader
              title="CO Attainment Overview"
              titleTypographyProps={{ variant: 'subtitle1', fontWeight: 700 }}
            />
            <CardContent>
              {coLoading ? (
                <Box sx={{ display: 'flex', justifyContent: 'center', py: 4 }}><CircularProgress /></Box>
              ) : coItems.length > 0 ? (
                <COAttainmentBar data={coItems} target={60} height={320} />
              ) : (
                <Alert severity="info">No CO data available</Alert>
              )}
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Trend Chart */}
      {trendData && trendData.length > 0 && (
        <Card sx={{ mb: 3 }}>
          <CardHeader
            title="3-Year PO Attainment Trend"
            titleTypographyProps={{ variant: 'subtitle1', fontWeight: 700 }}
          />
          <CardContent>
            <TrendLineChart data={trendData} height={300} />
          </CardContent>
        </Card>
      )}

      {/* Gap Analysis */}
      {belowTarget.length > 0 && (
        <Card>
          <CardHeader
            title="Gap Analysis — POs Below Target"
            titleTypographyProps={{ variant: 'subtitle1', fontWeight: 700 }}
            subheader="Sorted by gap size (largest first)"
          />
          <CardContent>
            <TableContainer>
              <Table size="small">
                <TableHead>
                  <TableRow sx={{ '& th': { fontWeight: 700, bgcolor: '#f8fafc' } }}>
                    <TableCell>PO</TableCell>
                    <TableCell>Title</TableCell>
                    <TableCell align="right">Attainment</TableCell>
                    <TableCell align="right">Target</TableCell>
                    <TableCell align="right">Gap</TableCell>
                    <TableCell align="center">Status</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {belowTarget
                    .sort((a, b) => (a.target - a.final_attainment) - (b.target - b.final_attainment))
                    .map((po) => {
                      const gap = po.target - po.final_attainment;
                      return (
                        <TableRow key={po.po_id} hover>
                          <TableCell sx={{ fontWeight: 700 }}>{po.po_code}</TableCell>
                          <TableCell>{po.po_title}</TableCell>
                          <TableCell align="right" sx={{ color: 'error.main', fontWeight: 600 }}>
                            {formatPercent(po.final_attainment)}
                          </TableCell>
                          <TableCell align="right">{po.target}%</TableCell>
                          <TableCell align="right" sx={{ color: 'error.main', fontWeight: 700 }}>
                            -{gap.toFixed(1)}%
                          </TableCell>
                          <TableCell align="center">
                            <Chip label="Below Target" size="small" color="error" />
                          </TableCell>
                        </TableRow>
                      );
                    })}
                </TableBody>
              </Table>
            </TableContainer>
          </CardContent>
        </Card>
      )}
    </Box>
  );
};

export default AnalyticsDashboard;
