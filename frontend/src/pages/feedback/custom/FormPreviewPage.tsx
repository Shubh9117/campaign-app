import React from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Box,
  Button,
  CircularProgress,
  Alert,
  Typography,
  Paper,
  Chip,
} from '@mui/material';
import { ArrowBack } from '@mui/icons-material';
import { usePreviewFormQuery } from '@/api/customBuilderApi';
import FormRenderer from '@/components/feedback/form-renderer/FormRenderer';
import { FeedbackAnswer } from '@/types';
import toast from 'react-hot-toast';

const FormPreviewPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { data: form, isLoading, isError } = usePreviewFormQuery(id!);

  if (isLoading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}>
        <CircularProgress />
      </Box>
    );
  }

  if (isError || !form) {
    return <Alert severity="error">Failed to load form preview</Alert>;
  }

  const handlePreviewSubmit = (answers: FeedbackAnswer[]) => {
    toast.success('Preview mode: form would be submitted with ' + answers.length + ' answers');
    console.log('Preview answers:', answers);
  };

  return (
    <Box>
      <Box sx={{ mb: 3 }}>
        <Button
          startIcon={<ArrowBack />}
          onClick={() => navigate(`/custom-builder/${id}`)}
          sx={{ mb: 2 }}
        >
          Back to Builder
        </Button>

        <Paper
          elevation={0}
          sx={{
            p: 2,
            mb: 3,
            border: '1px solid',
            borderColor: 'warning.main',
            borderRadius: 2,
            bgcolor: '#fff8e1',
            display: 'flex',
            alignItems: 'center',
            gap: 2,
          }}
        >
          <Chip label="PREVIEW MODE" color="warning" size="small" />
          <Typography variant="body2" color="text.secondary">
            This is a preview of how your form will appear to respondents. Submissions will not be saved.
          </Typography>
        </Paper>
      </Box>

      <FormRenderer
        sections={form.sections}
        onSubmit={handlePreviewSubmit}
        readOnly={false}
        campaignTitle={form.name}
      />
    </Box>
  );
};

export default FormPreviewPage;
