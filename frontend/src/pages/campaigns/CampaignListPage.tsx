import React, { useState } from 'react';
import {
  Box,
  Grid,
  TextField,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Button,
  IconButton,
  Tooltip,
  Chip,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogContentText,
  DialogActions,
  CircularProgress,
  Alert,
  Fab,
} from '@mui/material';
import {
  Add,
  Visibility,
  Edit,
  Send,
  Pause,
  Close,
  Delete,
  Search,
  PlayArrow,
  Refresh,
} from '@mui/icons-material';
import { GridColDef, GridRenderCellParams } from '@mui/x-data-grid';
import { useNavigate } from 'react-router-dom';
import {
  useListCampaignsQuery,
  useDeleteCampaignMutation,
  usePublishCampaignMutation,
  usePauseCampaignMutation,
  useCloseCampaignMutation,
} from '@/api/campaignsApi';
import PageHeader from '@/components/common/PageHeader';
import DataTable from '@/components/common/DataTable';
import StatusChip from '@/components/common/StatusChip';
import ResponseRateBar from '@/components/common/ResponseRateBar';
import { usePagination } from '@/hooks/usePagination';
import { useDebounce } from '@/hooks/useDebounce';
import { Campaign, CampaignStatus, FeedbackType } from '@/types';
import { FEEDBACK_TYPE_LABELS, ACADEMIC_YEARS } from '@/utils/constants';
import { formatDate } from '@/utils/formatters';
import toast from 'react-hot-toast';

const CampaignListPage: React.FC = () => {
  const navigate = useNavigate();
  const { paginationModel, onPaginationModelChange } = usePagination(0, 20);

  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState<string>('');
  const [typeFilter, setTypeFilter] = useState<string>('');
  const [yearFilter, setYearFilter] = useState<string>('');
  const [deleteTarget, setDeleteTarget] = useState<string | null>(null);

  const debouncedSearch = useDebounce(search, 300);

  const { data, isLoading, isError, refetch } = useListCampaignsQuery({
    page: paginationModel.page + 1,
    per_page: paginationModel.pageSize,
    search: debouncedSearch || undefined,
    status: statusFilter as CampaignStatus || undefined,
    feedback_type: typeFilter as FeedbackType || undefined,
    academic_year: yearFilter || undefined,
  });

  const [deleteCampaign, { isLoading: isDeleting }] = useDeleteCampaignMutation();
  const [publishCampaign] = usePublishCampaignMutation();
  const [pauseCampaign] = usePauseCampaignMutation();
  const [closeCampaign] = useCloseCampaignMutation();

  const handlePublish = async (id: string) => {
    try {
      await publishCampaign(id).unwrap();
      toast.success('Campaign published!');
    } catch {
      toast.error('Failed to publish campaign');
    }
  };

  const handlePause = async (id: string) => {
    try {
      await pauseCampaign(id).unwrap();
      toast.success('Campaign paused');
    } catch {
      toast.error('Failed to pause campaign');
    }
  };

  const handleClose = async (id: string) => {
    try {
      await closeCampaign(id).unwrap();
      toast.success('Campaign closed');
    } catch {
      toast.error('Failed to close campaign');
    }
  };

  const handleDelete = async () => {
    if (!deleteTarget) return;
    try {
      await deleteCampaign(deleteTarget).unwrap();
      toast.success('Campaign deleted');
    } catch {
      toast.error('Failed to delete campaign');
    } finally {
      setDeleteTarget(null);
    }
  };

  const columns: GridColDef[] = [
    {
      field: 'title',
      headerName: 'Campaign Title',
      flex: 2,
      minWidth: 200,
      renderCell: (params: GridRenderCellParams<Campaign>) => (
        <Box
          sx={{ cursor: 'pointer', color: 'primary.main', fontWeight: 500 }}
          onClick={() => navigate(`/campaigns/${params.row.id}`)}
        >
          {params.value}
        </Box>
      ),
    },
    {
      field: 'feedback_type',
      headerName: 'Type',
      flex: 1,
      minWidth: 140,
      renderCell: (params: GridRenderCellParams<Campaign>) => (
        <Chip
          label={FEEDBACK_TYPE_LABELS[params.value as FeedbackType] || params.value}
          size="small"
          color="primary"
          variant="outlined"
          sx={{ fontSize: '0.7rem' }}
        />
      ),
    },
    {
      field: 'status',
      headerName: 'Status',
      width: 110,
      renderCell: (params: GridRenderCellParams<Campaign>) => (
        <StatusChip status={params.value as CampaignStatus} />
      ),
    },
    {
      field: 'stats',
      headerName: 'Response Rate',
      flex: 1,
      minWidth: 150,
      sortable: false,
      renderCell: (params: GridRenderCellParams<Campaign>) => {
        const stats = params.row.stats;
        if (!stats) return <Box sx={{ color: 'text.secondary', fontSize: '0.8rem' }}>No data</Box>;
        return (
          <ResponseRateBar
            submitted={stats.submitted}
            total={stats.total_tokens}
          />
        );
      },
    },
    {
      field: 'academic_year',
      headerName: 'Year',
      width: 90,
    },
    {
      field: 'created_at',
      headerName: 'Created',
      width: 110,
      renderCell: (params: GridRenderCellParams<Campaign>) => (
        <Box sx={{ fontSize: '0.8125rem', color: 'text.secondary' }}>
          {formatDate(params.value as string)}
        </Box>
      ),
    },
    {
      field: 'actions',
      headerName: 'Actions',
      width: 180,
      sortable: false,
      renderCell: (params: GridRenderCellParams<Campaign>) => {
        const { id, status } = params.row;
        return (
          <Box sx={{ display: 'flex', gap: 0.5 }}>
            <Tooltip title="View">
              <IconButton size="small" onClick={() => navigate(`/campaigns/${id}`)}>
                <Visibility fontSize="small" />
              </IconButton>
            </Tooltip>
            {status === CampaignStatus.DRAFT && (
              <>
                <Tooltip title="Edit">
                  <IconButton size="small" onClick={() => navigate(`/campaigns/${id}/edit`)}>
                    <Edit fontSize="small" />
                  </IconButton>
                </Tooltip>
                <Tooltip title="Publish">
                  <IconButton size="small" color="success" onClick={() => handlePublish(id)}>
                    <PlayArrow fontSize="small" />
                  </IconButton>
                </Tooltip>
              </>
            )}
            {status === CampaignStatus.ACTIVE && (
              <>
                <Tooltip title="Distribute">
                  <IconButton size="small" color="primary" onClick={() => navigate(`/campaigns/${id}?tab=tokens`)}>
                    <Send fontSize="small" />
                  </IconButton>
                </Tooltip>
                <Tooltip title="Pause">
                  <IconButton size="small" color="warning" onClick={() => handlePause(id)}>
                    <Pause fontSize="small" />
                  </IconButton>
                </Tooltip>
                <Tooltip title="Close">
                  <IconButton size="small" color="error" onClick={() => handleClose(id)}>
                    <Close fontSize="small" />
                  </IconButton>
                </Tooltip>
              </>
            )}
            {(status === CampaignStatus.DRAFT || status === CampaignStatus.ARCHIVED) && (
              <Tooltip title="Delete">
                <IconButton size="small" color="error" onClick={() => setDeleteTarget(id)}>
                  <Delete fontSize="small" />
                </IconButton>
              </Tooltip>
            )}
          </Box>
        );
      },
    },
  ];

  if (isError) {
    return (
      <Box>
        <PageHeader title="Campaigns" />
        <Alert
          severity="error"
          action={<Button onClick={() => refetch()}>Retry</Button>}
        >
          Failed to load campaigns
        </Alert>
      </Box>
    );
  }

  return (
    <Box>
      <PageHeader
        title="Campaigns"
        subtitle="Manage all your feedback campaigns"
        breadcrumbs={[{ label: 'Dashboard', path: '/' }, { label: 'Campaigns' }]}
        action={
          <Button
            variant="contained"
            startIcon={<Add />}
            onClick={() => navigate('/campaigns/new')}
          >
            New Campaign
          </Button>
        }
      />

      {/* Filters */}
      <Grid container spacing={2} sx={{ mb: 2 }}>
        <Grid item xs={12} sm={6} md={3}>
          <TextField
            size="small"
            placeholder="Search campaigns..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            fullWidth
            InputProps={{ startAdornment: <Search sx={{ mr: 1, color: 'text.secondary', fontSize: 20 }} /> }}
          />
        </Grid>
        <Grid item xs={6} sm={3} md={2}>
          <FormControl size="small" fullWidth>
            <InputLabel>Status</InputLabel>
            <Select
              value={statusFilter}
              label="Status"
              onChange={(e) => setStatusFilter(e.target.value)}
            >
              <MenuItem value="">All</MenuItem>
              {Object.values(CampaignStatus).map((s) => (
                <MenuItem key={s} value={s}>{s.charAt(0).toUpperCase() + s.slice(1)}</MenuItem>
              ))}
            </Select>
          </FormControl>
        </Grid>
        <Grid item xs={6} sm={3} md={3}>
          <FormControl size="small" fullWidth>
            <InputLabel>Feedback Type</InputLabel>
            <Select
              value={typeFilter}
              label="Feedback Type"
              onChange={(e) => setTypeFilter(e.target.value)}
            >
              <MenuItem value="">All Types</MenuItem>
              {Object.values(FeedbackType).map((t) => (
                <MenuItem key={t} value={t}>{FEEDBACK_TYPE_LABELS[t]}</MenuItem>
              ))}
            </Select>
          </FormControl>
        </Grid>
        <Grid item xs={6} sm={3} md={2}>
          <FormControl size="small" fullWidth>
            <InputLabel>Academic Year</InputLabel>
            <Select
              value={yearFilter}
              label="Academic Year"
              onChange={(e) => setYearFilter(e.target.value)}
            >
              <MenuItem value="">All Years</MenuItem>
              {ACADEMIC_YEARS.map((y) => (
                <MenuItem key={y} value={y}>{y}</MenuItem>
              ))}
            </Select>
          </FormControl>
        </Grid>
        <Grid item xs={6} sm={3} md={2}>
          <Tooltip title="Refresh">
            <IconButton onClick={() => refetch()}>
              <Refresh />
            </IconButton>
          </Tooltip>
        </Grid>
      </Grid>

      <DataTable
        rows={(data?.items || []) as unknown as Record<string, unknown>[]}
        columns={columns}
        loading={isLoading}
        rowCount={data?.meta?.total}
        paginationModel={paginationModel}
        onPaginationModelChange={onPaginationModelChange}
        getRowId={(row) => row['id'] as string}
        emptyMessage="No campaigns found. Create your first campaign to get started."
      />

      {/* Delete Confirm Dialog */}
      <Dialog open={!!deleteTarget} onClose={() => setDeleteTarget(null)}>
        <DialogTitle>Delete Campaign</DialogTitle>
        <DialogContent>
          <DialogContentText>
            Are you sure you want to delete this campaign? This action cannot be undone.
          </DialogContentText>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDeleteTarget(null)}>Cancel</Button>
          <Button
            onClick={handleDelete}
            color="error"
            variant="contained"
            disabled={isDeleting}
            startIcon={isDeleting ? <CircularProgress size={16} /> : <Delete />}
          >
            Delete
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default CampaignListPage;
