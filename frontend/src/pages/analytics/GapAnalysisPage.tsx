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
import { GetApp } from '@mui/icons-material';
import { useGetGapAnalysisQuery } from '@/api/analyticsApi';
import PageHeader from '@/components/common/PageHeader';
import { formatPercent } from '@/utils/formatters';
import { ACADEMIC_YEARS } from '@/utils/constants';

const GapAnalysisPage: React.FC = () => {
  const [program, setProgram] = useState('btech-cse');
  const [academicYear, setAcademicYear] = useState('2024-25');

  const { data: gapData, isLoading } = useGetGapAnalysisQuery({ program_id: program, academic_year: academicYear });
  const items = gapData || [];
  const sorted = [...items].sort((a, b) => b.gap - a.gap);

  return (
    <Box>
      <PageHeader
        title="Gap Analysis"
        subtitle="Identify COs and POs below attainment target"
        breadcrumbs={[
          { label: 'Dashboard', path: '/' },
          { label: 'Analytics', path: '/analytics' },
          { label: 'Gap Analysis' },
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
      ) : sorted.length === 0 ? (
        <Alert severity="success">
          All COs and POs are meeting their attainment targets!
        </Alert>
      ) : (
        <Card>
          <CardHeader
            title={`Gap Analysis — ${sorted.length} items below target`}
            titleTypographyProps={{ variant: 'subtitle1', fontWeight: 700 }}
            subheader="Sorted by gap size (largest first)"
          />
          <CardContent>
            <TableContainer>
              <Table size="small">
                <TableHead>
                  <TableRow sx={{ '& th': { fontWeight: 700, bgcolor: '#f8fafc' } }}>
                    <TableCell>Code</TableCell>
                    <TableCell>Type</TableCell>
                    <TableCell>Title</TableCell>
                    <TableCell align="right">Current (%)</TableCell>
                    <TableCell align="right">Target (%)</TableCell>
                    <TableCell align="right">Gap (%)</TableCell>
                    <TableCell sx={{ minWidth: 120 }}>Progress</TableCell>
                    <TableCell align="center">Priority</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {sorted.map((item) => {
                    const progress = Math.min(100, (item.current / item.target) * 100);
                    const priority = item.gap > 15 ? 'High' : item.gap > 8 ? 'Medium' : 'Low';
                    const priorityColor = item.gap > 15 ? 'error' : item.gap > 8 ? 'warning' : 'default';

                    return (
                      <TableRow key={`${item.type}-${item.id}`} hover>
                        <TableCell sx={{ fontWeight: 700 }}>{item.code}</TableCell>
                        <TableCell>
                          <Chip
                            label={item.type}
                            size="small"
                            color={item.type === 'PO' ? 'primary' : 'secondary'}
                            variant="outlined"
                          />
                        </TableCell>
                        <TableCell sx={{ maxWidth: 200 }}>{item.title}</TableCell>
                        <TableCell align="right" sx={{ color: 'error.main', fontWeight: 600 }}>
                          {formatPercent(item.current)}
                        </TableCell>
                        <TableCell align="right">{item.target}%</TableCell>
                        <TableCell align="right" sx={{ color: 'error.main', fontWeight: 700 }}>
                          -{item.gap.toFixed(1)}%
                        </TableCell>
                        <TableCell>
                          <LinearProgress
                            variant="determinate"
                            value={progress}
                            color="error"
                            sx={{ height: 6, borderRadius: 3 }}
                          />
                          <Typography variant="caption" color="text.secondary">
                            {progress.toFixed(0)}% of target
                          </Typography>
                        </TableCell>
                        <TableCell align="center">
                          <Chip
                            label={priority}
                            size="small"
                            color={priorityColor as 'error' | 'warning' | 'default'}
                          />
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

export default GapAnalysisPage;
