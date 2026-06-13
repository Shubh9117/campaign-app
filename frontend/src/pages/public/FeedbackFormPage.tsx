import React, { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Box,
  Typography,
  CircularProgress,
  Paper,
  Alert,
} from '@mui/material';
import { useGetPublicFormQuery, useSubmitFormMutation } from '@/api/publicApi';
import FormRenderer from '@/components/feedback/form-renderer/FormRenderer';
import ThankYouPage from './ThankYouPage';
import TokenExpiredPage from './TokenExpiredPage';
import { FeedbackAnswer } from '@/types';
import toast from 'react-hot-toast';

const FeedbackFormPage: React.FC = () => {
  const { token } = useParams<{ token: string }>();
  const [submitted, setSubmitted] = useState(false);

  const { data: formData, isLoading, isError } = useGetPublicFormQuery(token!);
  const [submitForm, { isLoading: submitting }] = useSubmitFormMutation();

  const handleSubmit = async (answers: FeedbackAnswer[]) => {
    try {
      await submitForm({
        token: token!,
        data: { answers },
      }).unwrap();
      setSubmitted(true);
    } catch (err: unknown) {
      const apiErr = err as { data?: { detail?: string } };
      toast.error(apiErr?.data?.detail || 'Failed to submit. Please try again.');
    }
  };

  if (isLoading) {
    return (
      <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', py: 10, gap: 2 }}>
        <CircularProgress />
        <Typography color="text.secondary">Loading feedback form...</Typography>
      </Box>
    );
  }

  if (isError || !formData) {
    return <TokenExpiredPage reason="invalid" />;
  }

  if (!formData.is_valid) {
    return <TokenExpiredPage reason={formData.error || 'invalid'} />;
  }

  if (submitted) {
    return (
      <ThankYouPage
        message={formData.settings?.thank_you_message || 'Thank you for your feedback!'}
      />
    );
  }

  return (
    <Box>
      <Paper
        elevation={0}
        sx={{
          p: 3,
          mb: 3,
          border: '1px solid',
          borderColor: 'divider',
          borderRadius: 2,
          bgcolor: 'background.paper',
        }}
      >
        <Typography variant="h5" fontWeight={700} gutterBottom>
          {formData.campaign_title}
        </Typography>
        {formData.institution_name && (
          <Typography variant="body2" color="text.secondary">
            {formData.institution_name}
          </Typography>
        )}
      </Paper>

      <FormRenderer
        sections={formData.sections}
        onSubmit={handleSubmit}
        isSubmitting={submitting}
        campaignTitle=""
      />
    </Box>
  );
};

export default FeedbackFormPage;
