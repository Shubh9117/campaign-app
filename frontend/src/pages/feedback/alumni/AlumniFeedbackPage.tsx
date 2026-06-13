import React, { useState } from 'react';
import {
  Box,
  Button,
  Card,
  CardContent,
  CardHeader,
  Grid,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Typography,
  Alert,
} from '@mui/material';
import { Upload, GetApp, Add, People } from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import PageHeader from '@/components/common/PageHeader';
import StatCard from '@/components/common/StatCard';
import FeedbackModulePage from '../FeedbackModulePage';
import { FeedbackType } from '@/types';
import { ACADEMIC_YEARS } from '@/utils/constants';

const AlumniFeedbackPage: React.FC = () => {
  const navigate = useNavigate();
  const [batch, setBatch] = useState('2020-24');
  const [uploading, setUploading] = useState(false);

  const handleCSVImport = () => {
    const input = document.createElement('input');
    input.type = 'file';
    input.accept = '.csv';
    input.onchange = (e) => {
      const file = (e.target as HTMLInputElement).files?.[0];
      if (file) {
        setUploading(true);
        setTimeout(() => {
          setUploading(false);
          alert(`Imported alumni from ${file.name}`);
        }, 1500);
      }
    };
    input.click();
  };

  return (
    <Box>
      <PageHeader
        title="Alumni Feedback"
        subtitle="Collect and analyze feedback from alumni"
        breadcrumbs={[{ label: 'Dashboard', path: '/' }, { label: 'Alumni Feedback' }]}
        action={
          <Box sx={{ display: 'flex', gap: 1 }}>
            <Button
              variant="outlined"
              startIcon={<Upload />}
              onClick={handleCSVImport}
              disabled={uploading}
            >
              {uploading ? 'Importing...' : 'Import CSV'}
            </Button>
            <Button variant="outlined" startIcon={<GetApp />}>Export</Button>
            <Button variant="contained" startIcon={<Add />} onClick={() => navigate('/campaigns/new')}>
              New Campaign
            </Button>
          </Box>
        }
      />

      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={4}>
          <StatCard
            title="Total Alumni"
            value="1,248"
            icon={<People />}
            iconColor="#1565c0"
            subtitle="Registered in database"
          />
        </Grid>
        <Grid item xs={12} sm={4}>
          <StatCard
            title="Responded (2024-25)"
            value="312"
            icon={<People />}
            iconColor="#2e7d32"
            subtitle="25% response rate"
          />
        </Grid>
        <Grid item xs={12} sm={4}>
          <StatCard
            title="Avg Satisfaction"
            value="4.1/5"
            icon={<People />}
            iconColor="#e65100"
          />
        </Grid>
      </Grid>

      <Card sx={{ mb: 3 }}>
        <CardHeader
          title="Batch Selector"
          titleTypographyProps={{ variant: 'subtitle1', fontWeight: 700 }}
        />
        <CardContent>
          <Grid container spacing={2} alignItems="center">
            <Grid item xs={12} sm={4}>
              <FormControl fullWidth size="small">
                <InputLabel>Graduation Batch</InputLabel>
                <Select value={batch} label="Graduation Batch" onChange={(e) => setBatch(e.target.value)}>
                  {['2020-24', '2019-23', '2018-22', '2017-21', '2016-20'].map((b) => (
                    <MenuItem key={b} value={b}>{b}</MenuItem>
                  ))}
                </Select>
              </FormControl>
            </Grid>
            <Grid item>
              <Button variant="outlined" size="small">Filter by Batch</Button>
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      <Alert severity="info" sx={{ mb: 3 }}>
        <strong>CSV Import Format:</strong> The CSV file should have columns: name, email, batch_year, program, department
      </Alert>

      <FeedbackModulePage feedbackType={FeedbackType.ALUMNI} />
    </Box>
  );
};

export default AlumniFeedbackPage;
