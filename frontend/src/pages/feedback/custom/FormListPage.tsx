import React from 'react';
import {
  Box,
  Grid,
  Card,
  CardContent,
  CardActions,
  Typography,
  Button,
  Chip,
  IconButton,
  Tooltip,
  CircularProgress,
  Alert,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogContentText,
  DialogActions,
} from '@mui/material';
import {
  Add,
  Edit,
  Visibility,
  Delete,
  ContentCopy,
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { useListFormsQuery, useDeleteFormMutation, useCreateFormMutation } from '@/api/customBuilderApi';
import PageHeader from '@/components/common/PageHeader';
import { formatDate, estimateCompletionTime } from '@/utils/formatters';
import toast from 'react-hot-toast';
import { useState } from 'react';

const FormListPage: React.FC = () => {
  const navigate = useNavigate();
  const { data, isLoading, isError } = useListFormsQuery({});
  const [deleteForm] = useDeleteFormMutation();
  const [createForm, { isLoading: creating }] = useCreateFormMutation();
  const [deleteTarget, setDeleteTarget] = useState<string | null>(null);

  const handleCreate = async () => {
    try {
      const form = await createForm({ name: 'Untitled Form' }).unwrap();
      navigate(`/custom-builder/${form.id}`);
    } catch {
      toast.error('Failed to create form');
    }
  };

  const handleDelete = async () => {
    if (!deleteTarget) return;
    try {
      await deleteForm(deleteTarget).unwrap();
      toast.success('Form deleted');
    } catch {
      toast.error('Failed to delete form');
    } finally {
      setDeleteTarget(null);
    }
  };

  const forms = data?.items || [];

  return (
    <Box>
      <PageHeader
        title="Custom Form Builder"
        subtitle="Create and manage custom feedback forms"
        breadcrumbs={[{ label: 'Dashboard', path: '/' }, { label: 'Custom Builder' }]}
        action={
          <Button
            variant="contained"
            startIcon={creating ? <CircularProgress size={16} color="inherit" /> : <Add />}
            onClick={handleCreate}
            disabled={creating}
          >
            New Form
          </Button>
        }
      />

      {isLoading ? (
        <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}><CircularProgress /></Box>
      ) : isError ? (
        <Alert severity="error">Failed to load forms</Alert>
      ) : forms.length === 0 ? (
        <Card>
          <CardContent sx={{ textAlign: 'center', py: 6 }}>
            <Typography variant="h6" color="text.secondary" gutterBottom>
              No custom forms yet
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
              Create your first custom form with the drag-and-drop builder.
            </Typography>
            <Button variant="contained" startIcon={<Add />} onClick={handleCreate}>
              Create First Form
            </Button>
          </CardContent>
        </Card>
      ) : (
        <Grid container spacing={3}>
          {forms.map((form) => (
            <Grid item xs={12} sm={6} md={4} key={form.id}>
              <Card sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
                <CardContent sx={{ flexGrow: 1 }}>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                    <Chip
                      label={form.status}
                      size="small"
                      color={form.status === 'published' ? 'success' : 'default'}
                    />
                    <Typography variant="caption" color="text.secondary">
                      {formatDate(form.updated_at)}
                    </Typography>
                  </Box>
                  <Typography variant="subtitle1" fontWeight={700} gutterBottom noWrap>
                    {form.name}
                  </Typography>
                  {form.description && (
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
                      {form.description}
                    </Typography>
                  )}
                  <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                    <Chip
                      label={`${form.question_count} questions`}
                      size="small"
                      variant="outlined"
                    />
                    <Chip
                      label={`${form.sections.length} sections`}
                      size="small"
                      variant="outlined"
                    />
                    <Chip
                      label={estimateCompletionTime(form.question_count)}
                      size="small"
                      variant="outlined"
                    />
                  </Box>
                </CardContent>
                <CardActions sx={{ px: 2, pb: 2, gap: 0.5 }}>
                  <Button
                    size="small"
                    startIcon={<Edit />}
                    onClick={() => navigate(`/custom-builder/${form.id}`)}
                  >
                    Edit
                  </Button>
                  <Button
                    size="small"
                    startIcon={<Visibility />}
                    onClick={() => navigate(`/custom-builder/${form.id}/preview`)}
                  >
                    Preview
                  </Button>
                  <Box sx={{ flexGrow: 1 }} />
                  <Tooltip title="Delete">
                    <IconButton
                      size="small"
                      color="error"
                      onClick={() => setDeleteTarget(form.id)}
                    >
                      <Delete fontSize="small" />
                    </IconButton>
                  </Tooltip>
                </CardActions>
              </Card>
            </Grid>
          ))}
        </Grid>
      )}

      <Dialog open={!!deleteTarget} onClose={() => setDeleteTarget(null)}>
        <DialogTitle>Delete Form</DialogTitle>
        <DialogContent>
          <DialogContentText>
            Are you sure you want to delete this form? This action cannot be undone.
          </DialogContentText>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDeleteTarget(null)}>Cancel</Button>
          <Button onClick={handleDelete} color="error" variant="contained">Delete</Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default FormListPage;
