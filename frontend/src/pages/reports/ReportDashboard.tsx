import React, { useState } from 'react';
import {
  Box,
  Grid,
  Card,
  CardContent,
  CardHeader,
  CardActions,
  Button,
  Typography,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  CircularProgress,
  LinearProgress,
  Alert,
  Chip,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
} from '@mui/material';
import {
  PictureAsPdf,
  TableChart,
  Description,
  School,
  People,
  AutoAwesome,
  GetApp,
  History,
} from '@mui/icons-material';
import { useGenerateReportMutation, useGetReportHistoryQuery } from '@/api/reportsApi';
import PageHeader from '@/components/common/PageHeader';
import { formatDateTime } from '@/utils/formatters';
import { ACADEMIC_YEARS } from '@/utils/constants';
import toast from 'react-hot-toast';

const ReportDashboard: React.FC = () => {
  const [academicYear, setAcademicYear] = useState('2024-25');
  const [program, setProgram] = useState('btech-cse');
  const [generatingType, setGeneratingType] = useState<string | null>(null);
  const [progress, setProgress] = useState(0);

  const { data: history, isLoading: historyLoading } = useGetReportHistoryQuery({});
  const [generateReport] = useGenerateReportMutation();

  const handleGenerate = async (
    reportType: 'nba_sar' | 'naac_ssr' | 'campaign_summary',
    format: 'pdf' | 'excel' = 'pdf'
  ) => {
    setGeneratingType(reportType);
    setProgress(0);

    // Simulate progress
    const interval = setInterval(() => {
      setProgress((prev) => {
        if (prev >= 90) {
          clearInterval(interval);
          return prev;
        }
        return prev + 10;
      });
    }, 500);

    try {
      const result = await generateReport({
        report_type: reportType,
        academic_year: academicYear,
        program_id: program,
        format,
      }).unwrap();
      clearInterval(interval);
      setProgress(100);
      setTimeout(() => {
        setGeneratingType(null);
        setProgress(0);
      }, 1000);
      toast.success('Report generated! Ready for download.');
    } catch {
      clearInterval(interval);
      setGeneratingType(null);
      setProgress(0);
      toast.error('Failed to generate report');
    }
  };

  const reportCards = [
    {
      type: 'nba_sar' as const,
      title: 'NBA SAR Report',
      subtitle: 'Self Assessment Report for NBA accreditation',
      description: 'Comprehensive CO/PO attainment data, quality parameters, and program performance metrics in NBA format.',
      icon: <School sx={{ fontSize: 40, color: '#1565c0' }} />,
      color: '#e3f2fd',
    },
    {
      type: 'naac_ssr' as const,
      title: 'NAAC SSR Criterion 1.4',
      subtitle: 'Student Satisfaction Survey Report',
      description: 'Student feedback analysis for NAAC Self Study Report Criterion 1.4 - Feedback System.',
      icon: <People sx={{ fontSize: 40, color: '#e65100' }} />,
      color: '#fff3e0',
    },
    {
      type: 'campaign_summary' as const,
      title: 'Campaign Summary Report',
      subtitle: 'Consolidated feedback analytics',
      description: 'Summary of all feedback campaigns, response rates, and key metrics for selected period.',
      icon: <Description sx={{ fontSize: 40, color: '#2e7d32' }} />,
      color: '#e8f5e9',
    },
  ];

  return (
    <Box>
      <PageHeader
        title="Reports"
        subtitle="Generate accreditation reports and analytics exports"
        breadcrumbs={[{ label: 'Dashboard', path: '/' }, { label: 'Reports' }]}
      />

      <Grid container spacing={2} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={4} md={3}>
          <FormControl fullWidth size="small">
            <InputLabel>Academic Year</InputLabel>
            <Select value={academicYear} label="Academic Year" onChange={(e) => setAcademicYear(e.target.value)}>
              {ACADEMIC_YEARS.map((y) => <MenuItem key={y} value={y}>{y}</MenuItem>)}
            </Select>
          </FormControl>
        </Grid>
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
      </Grid>

      {/* Report Cards */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        {reportCards.map((card) => (
          <Grid item xs={12} md={4} key={card.type}>
            <Card sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
              <Box sx={{ bgcolor: card.color, p: 2.5, display: 'flex', alignItems: 'center', gap: 2 }}>
                {card.icon}
                <Box>
                  <Typography variant="subtitle1" fontWeight={700}>{card.title}</Typography>
                  <Typography variant="caption" color="text.secondary">{card.subtitle}</Typography>
                </Box>
              </Box>
              <CardContent sx={{ flexGrow: 1 }}>
                <Typography variant="body2" color="text.secondary">
                  {card.description}
                </Typography>
                {generatingType === card.type && (
                  <Box sx={{ mt: 2 }}>
                    <LinearProgress variant="determinate" value={progress} sx={{ mb: 0.5 }} />
                    <Typography variant="caption" color="text.secondary">
                      Generating... {progress}%
                    </Typography>
                  </Box>
                )}
              </CardContent>
              <CardActions sx={{ px: 2, pb: 2, gap: 1 }}>
                <Button
                  variant="contained"
                  size="small"
                  startIcon={
                    generatingType === card.type
                      ? <CircularProgress size={14} color="inherit" />
                      : <PictureAsPdf />
                  }
                  onClick={() => handleGenerate(card.type, 'pdf')}
                  disabled={!!generatingType}
                >
                  PDF
                </Button>
                <Button
                  variant="outlined"
                  size="small"
                  startIcon={<TableChart />}
                  onClick={() => handleGenerate(card.type, 'excel')}
                  disabled={!!generatingType}
                >
                  Excel
                </Button>
              </CardActions>
            </Card>
          </Grid>
        ))}
      </Grid>

      {/* Report History */}
      <Card>
        <CardHeader
          title="Report History"
          titleTypographyProps={{ variant: 'subtitle1', fontWeight: 700 }}
          avatar={<History color="action" />}
        />
        <CardContent>
          {historyLoading ? (
            <Box sx={{ display: 'flex', justifyContent: 'center', py: 4 }}><CircularProgress /></Box>
          ) : !history || history.length === 0 ? (
            <Alert severity="info">No reports generated yet</Alert>
          ) : (
            <TableContainer>
              <Table size="small">
                <TableHead>
                  <TableRow sx={{ '& th': { fontWeight: 700, bgcolor: '#f8fafc' } }}>
                    <TableCell>Report Type</TableCell>
                    <TableCell>Generated At</TableCell>
                    <TableCell align="center">Status</TableCell>
                    <TableCell align="right">Action</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {history.map((r) => (
                    <TableRow key={r.id} hover>
                      <TableCell sx={{ fontWeight: 500 }}>
                        {r.report_type.replace('_', ' ').toUpperCase()}
                      </TableCell>
                      <TableCell>{formatDateTime(r.generated_at)}</TableCell>
                      <TableCell align="center">
                        <Chip
                          label={r.status}
                          size="small"
                          color={r.status === 'ready' ? 'success' : r.status === 'failed' ? 'error' : 'warning'}
                        />
                      </TableCell>
                      <TableCell align="right">
                        {r.status === 'ready' && r.file_url && (
                          <Button
                            size="small"
                            startIcon={<GetApp />}
                            href={r.file_url}
                            target="_blank"
                          >
                            Download
                          </Button>
                        )}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          )}
        </CardContent>
      </Card>
    </Box>
  );
};

export default ReportDashboard;
