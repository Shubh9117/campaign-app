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
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  CircularProgress,
  Alert,
  LinearProgress,
  Typography,
} from '@mui/material';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  ReferenceLine,
} from 'recharts';
import { GetApp } from '@mui/icons-material';
import { useGetPOAttainmentQuery } from '@/api/analyticsApi';
import PageHeader from '@/components/common/PageHeader';
import POAttainmentRadar from '@/components/charts/POAttainmentRadar';
import { formatPercent } from '@/utils/formatters';
import { ACADEMIC_YEARS } from '@/utils/constants';

const POAttainmentPage: React.FC = () => {
  const [program, setProgram] = useState('btech-cse');
  const [academicYear, setAcademicYear] = useState('2024-25');

  const { data: poData, isLoading } = useGetPOAttainmentQuery({ program_id: program, academic_year: academicYear });
  const items = poData || [];

  const barChartData = items.map((po) => ({
    po_code: po.po_code,
    Direct: parseFloat(po.direct_attainment.toFixed(1)),
    Indirect: parseFloat(po.indirect_attainment.toFixed(1)),
    Final: parseFloat(po.final_attainment.toFixed(1)),
    Target: po.target,
  }));

  return (
    <Box>
      <PageHeader
        title="PO Attainment"
        subtitle="Program Outcome attainment analysis"
        breadcrumbs={[
          { label: 'Dashboard', path: '/' },
          { label: 'Analytics', path: '/analytics' },
          { label: 'PO Attainment' },
        ]}
        action={<Button variant="outlined" startIcon={<GetApp />}>Export</Button>}
      />

      <Grid container spacing={2} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={4} md={3}>
          <FormControl fullWidth size="small">
            <InputLabel>Program</InputLabel>
            <Select value={program} label="Program" onChange={(e) => setProgram(e.target.value)}>
              <MenuItem value="btech-cse">B.Tech CSE</MenuItem>
              <MenuItem value="btech-ece">B.Tech ECE</MenuItem>
              <MenuItem value="btech-mech">B.Tech Mechanical</MenuItem>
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

      {isLoading ? (
        <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}><CircularProgress /></Box>
      ) : items.length === 0 ? (
        <Alert severity="info">No PO attainment data available</Alert>
      ) : (
        <Grid container spacing={3}>
          <Grid item xs={12} md={5}>
            <Card>
              <CardHeader
                title="PO Attainment Radar"
                titleTypographyProps={{ variant: 'subtitle1', fontWeight: 700 }}
              />
              <CardContent>
                <POAttainmentRadar data={items} height={350} />
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} md={7}>
            <Card>
              <CardHeader
                title="Direct vs Indirect Attainment"
                titleTypographyProps={{ variant: 'subtitle1', fontWeight: 700 }}
              />
              <CardContent>
                <Box sx={{ height: 350 }}>
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={barChartData} margin={{ top: 5, right: 10, left: 0, bottom: 20 }}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="po_code" tick={{ fontSize: 11 }} angle={-30} textAnchor="end" height={50} />
                      <YAxis tickFormatter={(v) => `${v}%`} tick={{ fontSize: 11 }} />
                      <Tooltip formatter={(v: number) => `${v.toFixed(1)}%`} />
                      <Legend />
                      <ReferenceLine y={60} stroke="#c62828" strokeDasharray="4 4" label={{ value: 'Target', fill: '#c62828', fontSize: 11 }} />
                      <Bar dataKey="Direct" fill="#1565c0" maxBarSize={20} />
                      <Bar dataKey="Indirect" fill="#42a5f5" maxBarSize={20} />
                      <Bar dataKey="Final" fill="#2e7d32" maxBarSize={20} />
                    </BarChart>
                  </ResponsiveContainer>
                </Box>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12}>
            <Card>
              <CardHeader
                title="PO Attainment Table (NBA Format)"
                titleTypographyProps={{ variant: 'subtitle1', fontWeight: 700 }}
              />
              <CardContent>
                <TableContainer>
                  <Table size="small">
                    <TableHead>
                      <TableRow sx={{ '& th': { fontWeight: 700, bgcolor: '#f8fafc' } }}>
                        <TableCell>PO</TableCell>
                        <TableCell>Title</TableCell>
                        <TableCell align="right">Direct (%)</TableCell>
                        <TableCell align="right">Indirect (%)</TableCell>
                        <TableCell align="right">Final (%)</TableCell>
                        <TableCell align="right">Target (%)</TableCell>
                        <TableCell>Progress</TableCell>
                        <TableCell align="center">Status</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {items.map((po) => (
                        <TableRow key={po.po_id} hover>
                          <TableCell sx={{ fontWeight: 700 }}>{po.po_code}</TableCell>
                          <TableCell sx={{ maxWidth: 200 }}>{po.po_title}</TableCell>
                          <TableCell align="right">{po.direct_attainment.toFixed(1)}</TableCell>
                          <TableCell align="right">{po.indirect_attainment.toFixed(1)}</TableCell>
                          <TableCell
                            align="right"
                            sx={{ fontWeight: 700, color: po.is_attained ? 'success.main' : 'error.main' }}
                          >
                            {po.final_attainment.toFixed(1)}
                          </TableCell>
                          <TableCell align="right">{po.target}</TableCell>
                          <TableCell sx={{ minWidth: 100 }}>
                            <LinearProgress
                              variant="determinate"
                              value={Math.min(100, (po.final_attainment / po.target) * 100)}
                              color={po.is_attained ? 'success' : 'error'}
                              sx={{ height: 6, borderRadius: 3 }}
                            />
                          </TableCell>
                          <TableCell align="center">
                            <Chip
                              label={po.is_attained ? 'Attained' : 'Not Attained'}
                              size="small"
                              color={po.is_attained ? 'success' : 'error'}
                            />
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}
    </Box>
  );
};

export default POAttainmentPage;
