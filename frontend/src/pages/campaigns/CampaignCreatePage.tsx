import React, { useState } from 'react';
import {
  Box,
  Stepper,
  Step,
  StepLabel,
  Button,
  Typography,
  Grid,
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Card,
  CardContent,
  CardActionArea,
  CircularProgress,
  Alert,
  Chip,
  FormHelperText,
  Paper,
  RadioGroup,
  FormControlLabel,
  Radio,
  Divider,
} from '@mui/material';
import {
  CheckCircle,
  Campaign,
  Description,
  Settings,
  Visibility,
  Done,
  Add,
} from '@mui/icons-material';
import { DatePicker } from '@mui/x-date-pickers/DatePicker';
import { LocalizationProvider } from '@mui/x-date-pickers/LocalizationProvider';
import { AdapterDayjs } from '@mui/x-date-pickers/AdapterDayjs';
import dayjs, { Dayjs } from 'dayjs';
import { useNavigate } from 'react-router-dom';
import { useCreateCampaignMutation } from '@/api/campaignsApi';
import { useListTemplatesQuery } from '@/api/templatesApi';
import PageHeader from '@/components/common/PageHeader';
import { FeedbackType, Template } from '@/types';
import { FEEDBACK_TYPE_LABELS, ACADEMIC_YEARS, SEMESTERS } from '@/utils/constants';
import toast from 'react-hot-toast';

const steps = ['Basic Info', 'Select Template', 'Configure', 'Preview', 'Done'];

interface FormData {
  title: string;
  feedback_type: FeedbackType | '';
  academic_year: string;
  semester: number | '';
  template_id: string;
  subject_id: string;
  program_id: string;
  close_date: Dayjs | null;
  respondent_type: string;
}

const CampaignCreatePage: React.FC = () => {
  const navigate = useNavigate();
  const [activeStep, setActiveStep] = useState(0);
  const [createdCampaignId, setCreatedCampaignId] = useState<string | null>(null);
  const [formData, setFormData] = useState<FormData>({
    title: '',
    feedback_type: '',
    academic_year: '2024-25',
    semester: '',
    template_id: '',
    subject_id: '',
    program_id: '',
    close_date: dayjs().add(30, 'day'),
    respondent_type: 'email_list',
  });
  const [errors, setErrors] = useState<Partial<Record<keyof FormData, string>>>({});

  const { data: templatesData, isLoading: templatesLoading } = useListTemplatesQuery(
    { feedback_type: formData.feedback_type as FeedbackType, per_page: 50 },
    { skip: !formData.feedback_type }
  );

  const [createCampaign, { isLoading: creating }] = useCreateCampaignMutation();

  const validateStep = (step: number): boolean => {
    const newErrors: Partial<Record<keyof FormData, string>> = {};
    if (step === 0) {
      if (!formData.title.trim()) newErrors.title = 'Title is required';
      if (!formData.feedback_type) newErrors.feedback_type = 'Select a feedback type';
      if (!formData.academic_year) newErrors.academic_year = 'Academic year is required';
    }
    if (step === 1) {
      if (!formData.template_id) newErrors.template_id = 'Select a template';
    }
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleNext = () => {
    if (!validateStep(activeStep)) return;
    setActiveStep((s) => s + 1);
  };

  const handleBack = () => setActiveStep((s) => s - 1);

  const handleSubmit = async () => {
    try {
      const result = await createCampaign({
        title: formData.title,
        feedback_type: formData.feedback_type as FeedbackType,
        academic_year: formData.academic_year,
        semester: formData.semester as number || undefined,
        template_id: formData.template_id,
        subject_id: formData.subject_id || undefined,
        program_id: formData.program_id || undefined,
        close_date: formData.close_date?.toISOString() || undefined,
      }).unwrap();
      setCreatedCampaignId(result.id);
      setActiveStep(4);
      toast.success('Campaign created successfully!');
    } catch (err) {
      toast.error('Failed to create campaign');
    }
  };

  const updateField = <K extends keyof FormData>(key: K, value: FormData[K]) => {
    setFormData((prev) => ({ ...prev, [key]: value }));
    if (errors[key]) setErrors((prev) => ({ ...prev, [key]: undefined }));
  };

  const templates = templatesData?.items || [];

  const renderStep = () => {
    switch (activeStep) {
      case 0:
        return (
          <Grid container spacing={3}>
            <Grid item xs={12}>
              <TextField
                label="Campaign Title"
                fullWidth
                required
                value={formData.title}
                onChange={(e) => updateField('title', e.target.value)}
                error={!!errors.title}
                helperText={errors.title}
                placeholder="e.g., CO Feedback - Data Structures - S4 2024-25"
              />
            </Grid>
            <Grid item xs={12} sm={6}>
              <FormControl fullWidth required error={!!errors.feedback_type}>
                <InputLabel>Feedback Type</InputLabel>
                <Select
                  value={formData.feedback_type}
                  label="Feedback Type"
                  onChange={(e) => updateField('feedback_type', e.target.value as FeedbackType)}
                >
                  {Object.values(FeedbackType).map((t) => (
                    <MenuItem key={t} value={t}>{FEEDBACK_TYPE_LABELS[t]}</MenuItem>
                  ))}
                </Select>
                {errors.feedback_type && <FormHelperText>{errors.feedback_type}</FormHelperText>}
              </FormControl>
            </Grid>
            <Grid item xs={12} sm={6}>
              <FormControl fullWidth required>
                <InputLabel>Academic Year</InputLabel>
                <Select
                  value={formData.academic_year}
                  label="Academic Year"
                  onChange={(e) => updateField('academic_year', e.target.value)}
                >
                  {ACADEMIC_YEARS.map((y) => (
                    <MenuItem key={y} value={y}>{y}</MenuItem>
                  ))}
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} sm={6}>
              <FormControl fullWidth>
                <InputLabel>Semester (Optional)</InputLabel>
                <Select
                  value={formData.semester}
                  label="Semester (Optional)"
                  onChange={(e) => updateField('semester', e.target.value as number)}
                >
                  <MenuItem value="">Not applicable</MenuItem>
                  {SEMESTERS.map((s) => (
                    <MenuItem key={s} value={s}>Semester {s}</MenuItem>
                  ))}
                </Select>
              </FormControl>
            </Grid>
          </Grid>
        );

      case 1:
        return (
          <Box>
            <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
              Select a template for your <strong>{formData.feedback_type && FEEDBACK_TYPE_LABELS[formData.feedback_type]}</strong> campaign.
            </Typography>
            {errors.template_id && (
              <Alert severity="error" sx={{ mb: 2 }}>{errors.template_id}</Alert>
            )}
            {templatesLoading ? (
              <Box sx={{ display: 'flex', justifyContent: 'center', py: 4 }}><CircularProgress /></Box>
            ) : templates.length === 0 ? (
              <Alert severity="info">
                No templates available for this feedback type. Create one in the Custom Builder.
              </Alert>
            ) : (
              <Grid container spacing={2}>
                {templates.map((t: Template) => (
                  <Grid item xs={12} sm={6} md={4} key={t.id}>
                    <Card
                      variant="outlined"
                      sx={{
                        cursor: 'pointer',
                        borderColor: formData.template_id === t.id ? 'primary.main' : 'divider',
                        borderWidth: formData.template_id === t.id ? 2 : 1,
                        transition: 'all 0.2s',
                        '&:hover': { borderColor: 'primary.main', boxShadow: 2 },
                      }}
                    >
                      <CardActionArea onClick={() => updateField('template_id', t.id)} sx={{ p: 2 }}>
                        <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                          <Typography variant="subtitle2" fontWeight={700}>{t.name}</Typography>
                          {formData.template_id === t.id && (
                            <CheckCircle color="primary" fontSize="small" />
                          )}
                        </Box>
                        <Typography variant="caption" color="text.secondary" display="block">
                          {t.question_count} questions · {t.sections.length} sections
                        </Typography>
                        {t.is_system && (
                          <Chip label="System" size="small" color="primary" sx={{ mt: 1, fontSize: '0.65rem' }} />
                        )}
                      </CardActionArea>
                    </Card>
                  </Grid>
                ))}
              </Grid>
            )}
          </Box>
        );

      case 2:
        return (
          <Grid container spacing={3}>
            <Grid item xs={12} sm={6}>
              <TextField
                label="Subject ID (Optional)"
                fullWidth
                value={formData.subject_id}
                onChange={(e) => updateField('subject_id', e.target.value)}
                placeholder="e.g., CS401"
                helperText="Required for CO/PO mapped feedback"
              />
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField
                label="Program ID (Optional)"
                fullWidth
                value={formData.program_id}
                onChange={(e) => updateField('program_id', e.target.value)}
                placeholder="e.g., BTECH-CSE"
              />
            </Grid>
            <Grid item xs={12} sm={6}>
              <LocalizationProvider dateAdapter={AdapterDayjs}>
                <DatePicker
                  label="Close Date"
                  value={formData.close_date}
                  onChange={(date) => updateField('close_date', date)}
                  minDate={dayjs().add(1, 'day')}
                  slotProps={{ textField: { fullWidth: true } }}
                />
              </LocalizationProvider>
            </Grid>
            <Grid item xs={12}>
              <Typography variant="subtitle2" fontWeight={600} gutterBottom>
                Respondent Distribution Method
              </Typography>
              <RadioGroup
                value={formData.respondent_type}
                onChange={(e) => updateField('respondent_type', e.target.value)}
              >
                <FormControlLabel value="email_list" control={<Radio />} label="Email List (enter emails manually)" />
                <FormControlLabel value="csv_upload" control={<Radio />} label="CSV Upload" />
                <FormControlLabel value="open_link" control={<Radio />} label="Open Link (shareable URL)" />
                <FormControlLabel value="auto_enroll" control={<Radio />} label="Auto-enroll (from student database)" />
              </RadioGroup>
            </Grid>
          </Grid>
        );

      case 3:
        return (
          <Box>
            <Typography variant="subtitle1" fontWeight={700} gutterBottom>Campaign Preview</Typography>
            <Paper variant="outlined" sx={{ p: 3, mb: 2 }}>
              <Grid container spacing={2}>
                {[
                  ['Title', formData.title],
                  ['Feedback Type', formData.feedback_type && FEEDBACK_TYPE_LABELS[formData.feedback_type]],
                  ['Academic Year', formData.academic_year],
                  ['Semester', formData.semester ? `Semester ${formData.semester}` : 'N/A'],
                  ['Template', templates.find((t) => t.id === formData.template_id)?.name || '-'],
                  ['Close Date', formData.close_date?.format('DD MMM YYYY') || 'Not set'],
                  ['Distribution', formData.respondent_type.replace('_', ' ')],
                ].map(([label, value]) => (
                  <Grid item xs={12} sm={6} key={label}>
                    <Typography variant="caption" color="text.secondary" fontWeight={600}>{label}</Typography>
                    <Typography variant="body2">{value || '-'}</Typography>
                  </Grid>
                ))}
              </Grid>
            </Paper>
            <Alert severity="info">
              The campaign will be created as a <strong>Draft</strong>. You can publish it when ready to start collecting responses.
            </Alert>
          </Box>
        );

      case 4:
        return (
          <Box sx={{ textAlign: 'center', py: 4 }}>
            <CheckCircle sx={{ fontSize: 80, color: 'success.main', mb: 2 }} />
            <Typography variant="h5" fontWeight={700} gutterBottom>Campaign Created!</Typography>
            <Typography variant="body1" color="text.secondary" sx={{ mb: 4 }}>
              Your campaign "<strong>{formData.title}</strong>" has been created as a draft.
            </Typography>
            <Box sx={{ display: 'flex', gap: 2, justifyContent: 'center', flexWrap: 'wrap' }}>
              <Button
                variant="contained"
                startIcon={<Visibility />}
                onClick={() => navigate(`/campaigns/${createdCampaignId}`)}
              >
                View Campaign
              </Button>
              <Button
                variant="outlined"
                startIcon={<Add />}
                onClick={() => {
                  setActiveStep(0);
                  setFormData({
                    title: '',
                    feedback_type: '',
                    academic_year: '2024-25',
                    semester: '',
                    template_id: '',
                    subject_id: '',
                    program_id: '',
                    close_date: dayjs().add(30, 'day'),
                    respondent_type: 'email_list',
                  });
                  setCreatedCampaignId(null);
                }}
              >
                Create Another
              </Button>
              <Button variant="text" onClick={() => navigate('/campaigns')}>
                View All Campaigns
              </Button>
            </Box>
          </Box>
        );

      default:
        return null;
    }
  };

  return (
    <Box>
      <PageHeader
        title="Create New Campaign"
        subtitle="Set up a feedback collection campaign"
        breadcrumbs={[
          { label: 'Dashboard', path: '/' },
          { label: 'Campaigns', path: '/campaigns' },
          { label: 'New Campaign' },
        ]}
      />

      <Paper elevation={0} sx={{ border: '1px solid', borderColor: 'divider', borderRadius: 2, p: 3 }}>
        <Stepper activeStep={activeStep} sx={{ mb: 4 }}>
          {steps.map((label) => (
            <Step key={label}>
              <StepLabel>{label}</StepLabel>
            </Step>
          ))}
        </Stepper>

        {renderStep()}

        {activeStep < 4 && (
          <Box sx={{ display: 'flex', justifyContent: 'space-between', mt: 4, pt: 3, borderTop: '1px solid', borderColor: 'divider' }}>
            <Button
              variant="outlined"
              onClick={activeStep === 0 ? () => navigate('/campaigns') : handleBack}
              disabled={creating}
            >
              {activeStep === 0 ? 'Cancel' : 'Back'}
            </Button>
            {activeStep < 3 ? (
              <Button variant="contained" onClick={handleNext}>
                Next
              </Button>
            ) : (
              <Button
                variant="contained"
                color="success"
                onClick={handleSubmit}
                disabled={creating}
                startIcon={creating ? <CircularProgress size={16} color="inherit" /> : <Done />}
              >
                {creating ? 'Creating...' : 'Create Campaign'}
              </Button>
            )}
          </Box>
        )}
      </Paper>
    </Box>
  );
};

export default CampaignCreatePage;
