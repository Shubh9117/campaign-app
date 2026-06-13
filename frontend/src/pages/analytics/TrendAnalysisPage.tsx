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
  CircularProgress,
  Alert,
} from '@mui/material';
import { GetApp } from '@mui/icons-material';
import { useGetTrendsQuery } from '@/api/analyticsApi';
import PageHeader from '@/components/common/PageHeader';
import TrendLineChart from '@/components/charts/TrendLineChart';

const TrendAnalysisPage: React.FC = () => {
  const [program, setProgram] = useState('btech-cse');
  const [years, setYears] = useState(3);

  const { data: trendData, isLoading } = useGetTrendsQuery({ program_id: program, years });

  return (
    <Box>
      <PageHeader
        title="Trend Analysis"
        subtitle="Multi-year PO attainment trends"
        breadcrumbs={[
          { label: 'Dashboard', path: '/' },
          { label: 'Analytics', path: '/analytics' },
          { label: 'Trend Analysis' },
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
        <Grid item xs={12} sm={3} md={2}>
          <FormControl fullWidth size="small">
            <InputLabel>Years</InputLabel>
            <Select value={years} label="Years" onChange={(e) => setYears(Number(e.target.value))}>
              <MenuItem value={2}>2 Years</MenuItem>
              <MenuItem value={3}>3 Years</MenuItem>
              <MenuItem value={5}>5 Years</MenuItem>
            </Select>
          </FormControl>
        </Grid>
      </Grid>

      {isLoading ? (
        <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}><CircularProgress /></Box>
      ) : trendData && trendData.length > 0 ? (
        <Card>
          <CardHeader
            title={`PO Attainment Trend — ${program.toUpperCase()} (${years} Years)`}
            titleTypographyProps={{ variant: 'subtitle1', fontWeight: 700 }}
          />
          <CardContent>
            <TrendLineChart data={trendData} height={400} />
          </CardContent>
        </Card>
      ) : (
        <Alert severity="info">No trend data available for selected program and period</Alert>
      )}
    </Box>
  );
};

export default TrendAnalysisPage;
