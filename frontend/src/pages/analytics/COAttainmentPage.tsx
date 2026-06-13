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
  Typography,
} from '@mui/material';
import { GetApp } from '@mui/icons-material';
import { useGetCOAttainmentQuery } from '@/api/analyticsApi';
import PageHeader from '@/components/common/PageHeader';
import COAttainmentBar from '@/components/charts/COAttainmentBar';
import AttainmentHeatmap from '@/components/charts/AttainmentHeatmap';
import { formatPercent } from '@/utils/formatters';
import { ACADEMIC_YEARS } from '@/utils/constants';

const COAttainmentPage: React.FC = () => {
  const [subject, setSubject] = useState('cs401');
  const [academicYear, setAcademicYear] = useState('2024-25');

  const { data: coData, isLoading } = useGetCOAttainmentQuery({ subject_id: subject, academic_year: academicYear });

  const coCodes = coData?.map((c) => c.co_code) || [];
  const poCodes = ['PO1', 'PO2', 'PO3', 'PO4', 'PO5', 'PO6', 'PO7', 'PO8', 'PO9', 'PO10', 'PO11', 'PO12'];

  // Mock CO-PO mapping data
  const heatmapData = coCodes.flatMap((co, ci) =>
    poCodes.map((po, pi) => ({
      co_code: co,
      po_code: po,
      strength: ([3, 2, 1, 0][((ci + pi) % 4)] as 0 | 1 | 2 | 3),
    }))
  );

  return (
    <Box>
      <PageHeader
        title="CO Attainment"
        subtitle="Course Outcome attainment analysis"
        breadcrumbs={[
          { label: 'Dashboard', path: '/' },
          { label: 'Analytics', path: '/analytics' },
          { label: 'CO Attainment' },
        ]}
        action={<Button variant="outlined" startIcon={<GetApp />}>Export</Button>}
      />

      <Grid container spacing={2} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={4} md={3}>
          <FormControl fullWidth size="small">
            <InputLabel>Subject</InputLabel>
            <Select value={subject} label="Subject" onChange={(e) => setSubject(e.target.value)}>
              <MenuItem value="cs401">CS401 - Data Structures</MenuItem>
              <MenuItem value="cs402">CS402 - Algorithms</MenuItem>
              <MenuItem value="cs403">CS403 - DBMS</MenuItem>
              <MenuItem value="cs404">CS404 - Operating Systems</MenuItem>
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
      ) : (
        <Grid container spacing={3}>
          <Grid item xs={12}>
            <Card>
              <CardHeader
                title="CO Attainment Bar Chart"
                titleTypographyProps={{ variant: 'subtitle1', fontWeight: 700 }}
                subheader={`Target: 60% | ${subject.toUpperCase()}`}
              />
              <CardContent>
                {coData && coData.length > 0 ? (
                  <COAttainmentBar data={coData} target={60} height={300} />
                ) : (
                  <Alert severity="info">No attainment data for selected subject</Alert>
                )}
              </CardContent>
            </Card>
          </Grid>

          {coData && coData.length > 0 && (
            <>
              <Grid item xs={12}>
                <Card>
                  <CardHeader
                    title="CO-PO Mapping Heatmap"
                    titleTypographyProps={{ variant: 'subtitle1', fontWeight: 700 }}
                    subheader="Correlation strength: 1=Low, 2=Medium, 3=High"
                  />
                  <CardContent>
                    <AttainmentHeatmap
                      data={heatmapData}
                      co_codes={coCodes}
                      po_codes={poCodes}
                    />
                  </CardContent>
                </Card>
              </Grid>

              <Grid item xs={12}>
                <Card>
                  <CardHeader
                    title="Attainment Table"
                    titleTypographyProps={{ variant: 'subtitle1', fontWeight: 700 }}
                    subheader="NBA format"
                  />
                  <CardContent>
                    <TableContainer>
                      <Table size="small">
                        <TableHead>
                          <TableRow sx={{ '& th': { fontWeight: 700, bgcolor: '#f8fafc' } }}>
                            <TableCell>CO Code</TableCell>
                            <TableCell>Description</TableCell>
                            <TableCell align="right">Avg Score (out of 5)</TableCell>
                            <TableCell align="right">Attainment %</TableCell>
                            <TableCell align="right">Target %</TableCell>
                            <TableCell align="center">Status</TableCell>
                          </TableRow>
                        </TableHead>
                        <TableBody>
                          {coData.map((co) => (
                            <TableRow key={co.co_id} hover>
                              <TableCell sx={{ fontWeight: 700 }}>{co.co_code}</TableCell>
                              <TableCell>{co.description}</TableCell>
                              <TableCell align="right">{co.avg_score.toFixed(2)}</TableCell>
                              <TableCell
                                align="right"
                                sx={{ fontWeight: 700, color: co.is_attained ? 'success.main' : 'error.main' }}
                              >
                                {formatPercent(co.attainment_pct)}
                              </TableCell>
                              <TableCell align="right">{co.target}%</TableCell>
                              <TableCell align="center">
                                <Chip
                                  label={co.is_attained ? 'Attained' : 'Not Attained'}
                                  size="small"
                                  color={co.is_attained ? 'success' : 'error'}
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
            </>
          )}
        </Grid>
      )}
    </Box>
  );
};

export default COAttainmentPage;
