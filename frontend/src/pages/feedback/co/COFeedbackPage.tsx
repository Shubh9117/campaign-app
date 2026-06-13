import React, { useState } from 'react';
import {
  Box,
  Grid,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Card,
  CardContent,
  CardHeader,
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
} from '@mui/material';
import { GetApp, Add } from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { useGetCOAttainmentQuery } from '@/api/analyticsApi';
import PageHeader from '@/components/common/PageHeader';
import COAttainmentBar from '@/components/charts/COAttainmentBar';
import { formatPercent } from '@/utils/formatters';
import { ACADEMIC_YEARS } from '@/utils/constants';
import { FeedbackType } from '@/types';
import FeedbackModulePage from '../FeedbackModulePage';

const COFeedbackPage: React.FC = () => {
  const navigate = useNavigate();
  const [subjectId, setSubjectId] = useState('');
  const [academicYear, setAcademicYear] = useState('2024-25');

  const { data: coData, isLoading } = useGetCOAttainmentQuery(
    { subject_id: subjectId, academic_year: academicYear },
    { skip: !subjectId }
  );

  return (
    <Box>
      <PageHeader
        title="CO Feedback"
        subtitle="Course Outcome feedback with attainment analysis"
        breadcrumbs={[{ label: 'Dashboard', path: '/' }, { label: 'CO Feedback' }]}
        action={
          <Box sx={{ display: 'flex', gap: 1 }}>
            <Button variant="outlined" startIcon={<GetApp />}>Export</Button>
            <Button variant="contained" startIcon={<Add />} onClick={() => navigate('/campaigns/new')}>
              New Campaign
            </Button>
          </Box>
        }
      />

      {/* Attainment Analysis */}
      <Card sx={{ mb: 3 }}>
        <CardHeader
          title="CO Attainment Analysis"
          titleTypographyProps={{ variant: 'subtitle1', fontWeight: 700 }}
          subheader="Select subject to view attainment"
        />
        <CardContent>
          <Grid container spacing={2} sx={{ mb: 3 }}>
            <Grid item xs={12} sm={4}>
              <FormControl fullWidth size="small">
                <InputLabel>Subject</InputLabel>
                <Select value={subjectId} label="Subject" onChange={(e) => setSubjectId(e.target.value)}>
                  <MenuItem value="">Select Subject</MenuItem>
                  <MenuItem value="cs401">CS401 - Data Structures</MenuItem>
                  <MenuItem value="cs402">CS402 - Algorithms</MenuItem>
                  <MenuItem value="cs403">CS403 - DBMS</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} sm={4}>
              <FormControl fullWidth size="small">
                <InputLabel>Academic Year</InputLabel>
                <Select value={academicYear} label="Academic Year" onChange={(e) => setAcademicYear(e.target.value)}>
                  {ACADEMIC_YEARS.map((y) => <MenuItem key={y} value={y}>{y}</MenuItem>)}
                </Select>
              </FormControl>
            </Grid>
          </Grid>

          {!subjectId ? (
            <Alert severity="info">Select a subject to view CO attainment analysis</Alert>
          ) : isLoading ? (
            <Box sx={{ display: 'flex', justifyContent: 'center', py: 4 }}><CircularProgress /></Box>
          ) : coData && coData.length > 0 ? (
            <Box>
              <COAttainmentBar data={coData} target={60} height={300} />

              <TableContainer sx={{ mt: 3 }}>
                <Table size="small">
                  <TableHead>
                    <TableRow sx={{ '& th': { fontWeight: 700, bgcolor: '#f8fafc' } }}>
                      <TableCell>CO</TableCell>
                      <TableCell>Description</TableCell>
                      <TableCell align="right">Avg Score</TableCell>
                      <TableCell align="right">Attainment %</TableCell>
                      <TableCell align="right">Target</TableCell>
                      <TableCell align="center">Status</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {coData.map((co) => (
                      <TableRow key={co.co_id} hover>
                        <TableCell sx={{ fontWeight: 700 }}>{co.co_code}</TableCell>
                        <TableCell sx={{ maxWidth: 300 }}>{co.description}</TableCell>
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
            </Box>
          ) : (
            <Alert severity="warning">No attainment data available for selected subject</Alert>
          )}
        </CardContent>
      </Card>

      <FeedbackModulePage feedbackType={FeedbackType.COURSE_EXIT} />
    </Box>
  );
};

export default COFeedbackPage;
