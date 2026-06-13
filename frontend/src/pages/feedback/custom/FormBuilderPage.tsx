import React, { useState, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Box,
  Grid,
  Paper,
  Typography,
  TextField,
  Button,
  IconButton,
  Tooltip,
  CircularProgress,
  Alert,
  Divider,
  Chip,
  AppBar,
  Toolbar,
} from '@mui/material';
import {
  Save,
  Visibility,
  Publish,
  Add,
  ArrowBack,
  ContentCopy,
} from '@mui/icons-material';
import {
  useGetFormQuery,
  useUpdateFormMutation,
  useAddSectionMutation,
  useUpdateSectionMutation,
  useDeleteSectionMutation,
  useAddQuestionMutation,
  useUpdateQuestionMutation,
  useDeleteQuestionMutation,
  usePublishFormMutation,
} from '@/api/customBuilderApi';
import QuestionPalette from '@/components/feedback/builder/QuestionPalette';
import FormBuilderCanvas from '@/components/feedback/builder/FormBuilderCanvas';
import QuestionEditor from '@/components/feedback/builder/QuestionEditor';
import { Question, QuestionType, Section } from '@/types';
import { estimateCompletionTime } from '@/utils/formatters';
import toast from 'react-hot-toast';

const FormBuilderPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();

  const { data: form, isLoading, isError } = useGetFormQuery(id!);
  const [updateForm] = useUpdateFormMutation();
  const [addSection] = useAddSectionMutation();
  const [updateSection] = useUpdateSectionMutation();
  const [deleteSection] = useDeleteSectionMutation();
  const [addQuestion] = useAddQuestionMutation();
  const [updateQuestion] = useUpdateQuestionMutation();
  const [deleteQuestion] = useDeleteQuestionMutation();
  const [publishForm, { isLoading: publishing }] = usePublishFormMutation();

  const [selectedQuestionId, setSelectedQuestionId] = useState<string | null>(null);
  const [selectedSectionId, setSelectedSectionId] = useState<string | null>(null);
  const [dragType, setDragType] = useState<QuestionType | null>(null);
  const [formTitle, setFormTitle] = useState('');
  const [saving, setSaving] = useState(false);

  React.useEffect(() => {
    if (form) setFormTitle(form.name);
  }, [form?.name]);

  const getSelectedQuestion = (): Question | null => {
    if (!selectedQuestionId || !form) return null;
    for (const section of form.sections) {
      const q = section.questions.find((q) => q.question_id === selectedQuestionId);
      if (q) return q;
    }
    return null;
  };

  const totalQuestions = form?.sections.reduce((sum, s) => sum + s.questions.length, 0) || 0;
  const totalSections = form?.sections.length || 0;

  const handleAddSection = async () => {
    try {
      await addSection({
        formId: id!,
        data: { title: `Section ${totalSections + 1}`, order: totalSections },
      }).unwrap();
      toast.success('Section added');
    } catch {
      toast.error('Failed to add section');
    }
  };

  const handleAddQuestion = async (sectionId: string, type: QuestionType) => {
    try {
      await addQuestion({
        formId: id!,
        sectionId,
        data: {
          type,
          text: `New ${type.replace('_', ' ')} question`,
          is_required: false,
          is_co_mapped: false,
          is_po_mapped: false,
        },
      }).unwrap();
    } catch {
      toast.error('Failed to add question');
    }
  };

  const handleDeleteQuestion = async (sectionId: string, questionId: string) => {
    try {
      await deleteQuestion({ formId: id!, sectionId, questionId }).unwrap();
      if (selectedQuestionId === questionId) setSelectedQuestionId(null);
    } catch {
      toast.error('Failed to delete question');
    }
  };

  const handleDeleteSection = async (sectionId: string) => {
    try {
      await deleteSection({ formId: id!, sectionId }).unwrap();
    } catch {
      toast.error('Failed to delete section');
    }
  };

  const handleUpdateSectionTitle = async (sectionId: string, title: string) => {
    try {
      await updateSection({ formId: id!, sectionId, data: { title } }).unwrap();
    } catch {
      toast.error('Failed to update section');
    }
  };

  const handleQuestionChange = async (updated: Partial<Question>) => {
    if (!selectedQuestionId || !selectedSectionId) return;
    try {
      await updateQuestion({
        formId: id!,
        sectionId: selectedSectionId,
        questionId: selectedQuestionId,
        data: updated,
      }).unwrap();
    } catch {
      toast.error('Failed to update question');
    }
  };

  const handleSave = async () => {
    setSaving(true);
    try {
      await updateForm({ id: id!, data: { name: formTitle } }).unwrap();
      toast.success('Form saved!');
    } catch {
      toast.error('Failed to save');
    } finally {
      setSaving(false);
    }
  };

  const handlePublish = async () => {
    try {
      await publishForm(id!).unwrap();
      toast.success('Form published!');
      navigate('/custom-builder');
    } catch {
      toast.error('Failed to publish');
    }
  };

  if (isLoading) {
    return <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}><CircularProgress /></Box>;
  }

  if (isError || !form) {
    return <Alert severity="error">Failed to load form</Alert>;
  }

  const selectedQuestion = getSelectedQuestion();

  return (
    <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
      {/* Toolbar */}
      <Paper
        elevation={0}
        sx={{
          display: 'flex',
          alignItems: 'center',
          gap: 2,
          p: 1.5,
          mb: 2,
          border: '1px solid',
          borderColor: 'divider',
          borderRadius: 2,
          flexWrap: 'wrap',
        }}
      >
        <Tooltip title="Back to Forms">
          <IconButton size="small" onClick={() => navigate('/custom-builder')}>
            <ArrowBack />
          </IconButton>
        </Tooltip>
        <TextField
          value={formTitle}
          onChange={(e) => setFormTitle(e.target.value)}
          onBlur={handleSave}
          variant="standard"
          sx={{ '& input': { fontSize: '1rem', fontWeight: 700 }, minWidth: 200, maxWidth: 400 }}
        />
        <Chip
          label={form.status === 'published' ? 'Published' : 'Draft'}
          size="small"
          color={form.status === 'published' ? 'success' : 'default'}
        />
        <Box sx={{ flexGrow: 1 }} />
        <Button
          size="small"
          startIcon={<Visibility />}
          onClick={() => navigate(`/custom-builder/${id}/preview`)}
        >
          Preview
        </Button>
        <Button
          size="small"
          variant="outlined"
          startIcon={saving ? <CircularProgress size={14} /> : <Save />}
          onClick={handleSave}
          disabled={saving}
        >
          Save
        </Button>
        <Button
          size="small"
          variant="contained"
          startIcon={publishing ? <CircularProgress size={14} color="inherit" /> : <Publish />}
          onClick={handlePublish}
          disabled={publishing || form.status === 'published'}
          color="success"
        >
          Publish
        </Button>
      </Paper>

      {/* Main Builder Grid */}
      <Grid container spacing={2} sx={{ flexGrow: 1 }}>
        {/* Left: Question Palette */}
        <Grid item xs={12} md={2.5}>
          <QuestionPalette
            onDragStart={(type) => setDragType(type)}
            onAddQuestion={(type) => {
              if (form.sections.length > 0) {
                handleAddQuestion(form.sections[0].section_id, type);
              } else {
                toast('Add a section first');
              }
            }}
          />
        </Grid>

        {/* Center: Canvas */}
        <Grid item xs={12} md={6.5}>
          <Box sx={{ display: 'flex', justifyContent: 'flex-end', mb: 1 }}>
            <Button
              variant="contained"
              size="small"
              startIcon={<Add />}
              onClick={handleAddSection}
            >
              Add Section
            </Button>
          </Box>

          <FormBuilderCanvas
            sections={form.sections}
            selectedQuestionId={selectedQuestionId}
            onSelectQuestion={(qId, sId) => {
              setSelectedQuestionId(qId);
              setSelectedSectionId(sId);
            }}
            onAddQuestion={handleAddQuestion}
            onDeleteQuestion={handleDeleteQuestion}
            onDeleteSection={handleDeleteSection}
            onUpdateSectionTitle={handleUpdateSectionTitle}
            onDrop={(sectionId, type) => {
              setDragType(null);
              handleAddQuestion(sectionId, type);
            }}
            dragType={dragType}
          />
        </Grid>

        {/* Right: Properties */}
        <Grid item xs={12} md={3}>
          {selectedQuestion ? (
            <QuestionEditor
              question={selectedQuestion}
              onChange={handleQuestionChange}
            />
          ) : (
            <Paper
              elevation={0}
              sx={{
                border: '1px solid',
                borderColor: 'divider',
                borderRadius: 2,
                p: 3,
                textAlign: 'center',
                color: 'text.secondary',
              }}
            >
              <Typography variant="body2" gutterBottom>
                Click a question to edit its properties
              </Typography>
              <Typography variant="caption" color="text.secondary">
                Or drag question types from the left panel
              </Typography>
            </Paper>
          )}
        </Grid>
      </Grid>

      {/* Bottom Bar */}
      <Paper
        elevation={0}
        sx={{
          display: 'flex',
          gap: 3,
          p: 1.5,
          mt: 2,
          border: '1px solid',
          borderColor: 'divider',
          borderRadius: 2,
        }}
      >
        <Typography variant="caption" color="text.secondary">
          <strong>{totalSections}</strong> sections
        </Typography>
        <Typography variant="caption" color="text.secondary">
          <strong>{totalQuestions}</strong> questions
        </Typography>
        <Typography variant="caption" color="text.secondary">
          Est. completion: <strong>{estimateCompletionTime(totalQuestions)}</strong>
        </Typography>
      </Paper>
    </Box>
  );
};

export default FormBuilderPage;
