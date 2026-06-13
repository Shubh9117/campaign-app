import React, { useState } from 'react';
import { useParams, useNavigate, useSearchParams } from 'react-router-dom';
import {
  Box,
  Grid,
  Card,
  CardContent,
  CardHeader,
  Tabs,
  Tab,
  Typography,
  Button,
  Chip,
  CircularProgress,
  Alert,
  Table,
  TableHead,
  TableBody,
  TableRow,
  TableCell,
  Divider,
  ButtonGroup,
  Paper,
} from '@mui/material';
import {
  PlayArrow,
  Pause,
  Close,
  Send,
  Edit,
  GetApp,
  AutoAwesome,
  Refresh,
} from '@mui/icons-material';
import {
  useGetCampaignQuery,
  usePublishCampaignMutation,
  usePauseCampaignMutation,
  useCloseCampaignMutation,
  useListResponsesQuery,
  useListTokensQuery,
  useSendRemindersMutation,
} from '@/api/campaignsApi';
import { useGetAIInsightsQuery, useGenerateAIInsightsMutation } from '@/api/analyticsApi';
import PageHeader from '@/components/common/PageHeader';
import StatusChip from '@/components/common/StatusChip';
import StatCard from '@/components/common/StatCard';
import COAttainmentBar from '@/components/charts/COAttainmentBar';
import DataTable from '@/components/common/DataTable';
import { GridColDef, GridRenderCellParams } from '@mui/x-data-grid';
import { CampaignStatus, FeedbackToken } from '@/types';
import { FEEDBACK_TYPE_LABELS } from '@/utils/constants';
import { formatDate, formatDateTime, formatPercent } from '@/utils/formatters';
import toast from 'react-hot-toast';

interface TabPanelProps {
  children?: React.ReactNode;
  index: number;
  value: number;
}

const TabPanel: React.FC<TabPanelProps> = ({ children, value, index }) => (
  <Box hidden={value !== index} sx={{ pt: 2 }}>
    {value === index && children}
  </Box>
);

const CampaignDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const initialTab = searchParams.get('tab') === 'tokens' ? 2 : 0;

  const [tab, setTab] = useState(initialTab);

  const { data: campaign, isLoading, isError, refetch } = useGetCampaignQuery(id!);
  const { data: responsesData, isLoading: responsesLoading } = useListResponsesQuery(
    { campaignId: id!, page: 1, per_page: 50 },
    { skip: tab !== 1 }
  );
  const { data: tokensData, isLoading: tokensLoading } = useListTokensQuery(
    { campaignId: id!, page: 1, per_page: 50 },
    { skip: tab !== 2 }
  );
  const { data: insights } = useGetAIInsightsQuery(
    { campaign_id: id },
    { skip: tab !== 4 }
  );

  const [publishCampaign] = usePublishCampaignMutation();
  const [pauseCampaign] = usePauseCampaignMutation();
  const [closeCampaign] = useCloseCampaignMutation();
  const [sendReminders] = useSendRemindersMutation();
  const [generateInsights, { isLoading: generatingInsights }] = useGenerateAIInsightsMutation();

  const handlePublish = async () => {
    try {
      await publishCampaign(id!).unwrap();
      toast.success('Campaign published!');
    } catch {
      toast.error('Failed to publish');
    }
  };

  const handlePause = async () => {
    try {
      await pauseCampaign(id!).unwrap();
      toast.success('Campaign paused');
    } catch {
      toast.error('Failed to pause');
    }
  };

  const handleClose = async () => {
    try {
      await closeCampaign(id!).unwrap();
      toast.success('Campaign closed');
    } catch {
      toast.error('Failed to close');
    }
  };

  const handleSendReminders = async () => {
    try {
      const result = await sendReminders({ campaignId: id! }).unwrap();
      toast.success(`${result.sent} reminders sent`);
    } catch {
      toast.error('Failed to send reminders');
    }
  };

  const handleGenerateInsights = async () => {
    try {
      await generateInsights({ campaign_id: id! }).unwrap();
      toast.success('AI insights generated!');
    } catch {
      toast.error('Failed to generate insights');
    }
  };

  const tokenColumns: GridColDef[] = [
    { field: 'respondent_name', headerName: 'Name', flex: 1, minWidth: 150 },
    { field: 'respondent_email', headerName: 'Email', flex: 1.5, minWidth: 200 },
    {
      field: 'status',
      headerName: 'Status',
      width: 110,
      renderCell: (params: GridRenderCellParams<FeedbackToken>) => {
        const colorMap: Record<string, string> = { submitted: 'success', pending: 'warning', expired: 'error' };
        return (
          <Chip
            label={params.value}
            size="small"
            color={(colorMap[params.value as string] || 'default') as 'success' | 'warning' | 'error' | 'default'}
          />
        );
      },
    },
    {
      field: 'submitted_at',
      headerName: 'Submitted At',
      width: 160,
      renderCell: (p) => p.value ? formatDateTime(p.value as string) : '-',
    },
    {
      field: 'expires_at',
      headerName: 'Expires',
      width: 130,
      renderCell: (p) => formatDate(p.value as string),
    },
  ];

  if (isLoading) {
    return <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}><CircularProgress /></Box>;
  }

  if (isError || !campaign) {
    return (
      <Box>
        <PageHeader title="Campaign" />
        <Alert severity="error" action={<Button onClick={() => refetch()}>Retry</Button>}>
          Failed to load campaign
        </Alert>
      </Box>
    );
  }

  const { stats } = campaign;

  const mockCOData = [
    { co_id: '1', co_code: 'CO1', description: 'Apply fundamentals', avg_score: 3.4, attainment_pct: 76, target: 60, is_attained: true, response_count: stats?.submitted || 0 },
    { co_id: '2', co_code: 'CO2', description: 'Analyze problems', avg_score: 3.1, attainment_pct: 62, target: 60, is_attained: true, response_count: stats?.submitted || 0 },
    { co_id: '3', co_code: 'CO3', description: 'Design solutions', avg_score: 2.8, attainment_pct: 55, target: 60, is_attained: false, response_count: stats?.submitted || 0 },
  ];

  return (
    <Box>
      <PageHeader
        title={campaign.title}
        subtitle={FEEDBACK_TYPE_LABELS[campaign.feedback_type]}
        breadcrumbs={[
          { label: 'Dashboard', path: '/' },
          { label: 'Campaigns', path: '/campaigns' },
          { label: campaign.title },
        ]}
        action={
          <Box sx={{ display: 'flex', gap: 1 }}>
            {campaign.status === CampaignStatus.DRAFT && (
              <>
                <Button variant="outlined" startIcon={<Edit />} onClick={() => navigate(`/campaigns/${id}/edit`)}>
                  Edit
                </Button>
                <Button variant="contained" color="success" startIcon={<PlayArrow />} onClick={handlePublish}>
                  Publish
                </Button>
              </>
            )}
            {campaign.status === CampaignStatus.ACTIVE && (
              <>
                <Button variant="outlined" startIcon={<Send />} onClick={() => navigate(`/campaigns/${id}/distribute`)}>
                  Distribute
                </Button>
                <ButtonGroup variant="outlined" size="small">
                  <Button startIcon={<Pause />} onClick={handlePause}>Pause</Button>
                  <Button startIcon={<Close />} color="error" onClick={handleClose}>Close</Button>
                </ButtonGroup>
              </>
            )}
            {campaign.status === CampaignStatus.PAUSED && (
              <Button variant="contained" startIcon={<PlayArrow />} onClick={handlePublish}>
                Resume
              </Button>
            )}
          </Box>
        }
      />

      {/* Status + basic info */}
      <Box sx={{ display: 'flex', gap: 2, mb: 3, alignItems: 'center', flexWrap: 'wrap' }}>
        <StatusChip status={campaign.status} size="medium" />
        <Chip label={`AY: ${campaign.academic_year}`} size="small" variant="outlined" />
        {campaign.semester && <Chip label={`Semester ${campaign.semester}`} size="small" variant="outlined" />}
        {campaign.close_date && (
          <Chip
            label={`Closes: ${formatDate(campaign.close_date)}`}
            size="small"
            variant="outlined"
            color="warning"
          />
        )}
      </Box>

      {/* Stats */}
      {stats && (
        <Grid container spacing={2} sx={{ mb: 3 }}>
          <Grid item xs={6} sm={3}>
            <StatCard title="Total Tokens" value={stats.total_tokens} icon={<Send />} iconColor="#1565c0" />
          </Grid>
          <Grid item xs={6} sm={3}>
            <StatCard title="Submitted" value={stats.submitted} icon={<Refresh />} iconColor="#2e7d32" />
          </Grid>
          <Grid item xs={6} sm={3}>
            <StatCard title="Pending" value={stats.pending} icon={<Pause />} iconColor="#e65100" />
          </Grid>
          <Grid item xs={6} sm={3}>
            <StatCard
              title="Response Rate"
              value={formatPercent(stats.response_rate)}
              icon={<PlayArrow />}
              iconColor="#6a1b9a"
            />
          </Grid>
        </Grid>
      )}

      {/* Tabs */}
      <Paper elevation={0} sx={{ border: '1px solid', borderColor: 'divider', borderRadius: 2 }}>
        <Box sx={{ borderBottom: 1, borderColor: 'divider', px: 2 }}>
          <Tabs value={tab} onChange={(_, v) => setTab(v)} variant="scrollable" scrollButtons="auto">
            <Tab label="Overview" />
            <Tab label="Responses" />
            <Tab label="Tokens" />
            <Tab label="Analytics" />
            <Tab label="AI Insights" />
          </Tabs>
        </Box>

        <Box sx={{ p: 3 }}>
          {/* Overview Tab */}
          <TabPanel value={tab} index={0}>
            <Grid container spacing={3}>
              <Grid item xs={12} md={6}>
                <Typography variant="subtitle2" fontWeight={700} gutterBottom>Campaign Settings</Typography>
                <Table size="small">
                  <TableBody>
                    {[
                      ['Campaign ID', campaign.id],
                      ['Feedback Type', FEEDBACK_TYPE_LABELS[campaign.feedback_type]],
                      ['Status', campaign.status],
                      ['Academic Year', campaign.academic_year],
                      ['Semester', campaign.semester?.toString() || '-'],
                      ['Close Date', campaign.close_date ? formatDate(campaign.close_date) : 'Not set'],
                      ['Created', formatDateTime(campaign.created_at)],
                      ['Last Updated', formatDateTime(campaign.updated_at)],
                    ].map(([label, value]) => (
                      <TableRow key={label}>
                        <TableCell sx={{ fontWeight: 600, borderBottom: 'none', py: 0.5 }}>{label}</TableCell>
                        <TableCell sx={{ borderBottom: 'none', py: 0.5, color: 'text.secondary' }}>{value}</TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </Grid>
              <Grid item xs={12} md={6}>
                <Typography variant="subtitle2" fontWeight={700} gutterBottom>Response Summary</Typography>
                {stats && (
                  <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
                    {[
                      { label: 'Total Invites', value: stats.total_tokens },
                      { label: 'Submitted', value: stats.submitted },
                      { label: 'Pending', value: stats.pending },
                      { label: 'Expired', value: stats.expired },
                      { label: 'Response Rate', value: `${stats.response_rate.toFixed(1)}%` },
                    ].map(({ label, value }) => (
                      <Box key={label} sx={{ display: 'flex', justifyContent: 'space-between', py: 0.5, borderBottom: '1px solid', borderColor: 'divider' }}>
                        <Typography variant="body2" color="text.secondary">{label}</Typography>
                        <Typography variant="body2" fontWeight={600}>{value}</Typography>
                      </Box>
                    ))}
                  </Box>
                )}
              </Grid>
            </Grid>
          </TabPanel>

          {/* Responses Tab */}
          <TabPanel value={tab} index={1}>
            <Box sx={{ display: 'flex', justifyContent: 'flex-end', mb: 2 }}>
              <Button startIcon={<GetApp />} variant="outlined" size="small">
                Export CSV
              </Button>
            </Box>
            {responsesLoading ? (
              <Box sx={{ display: 'flex', justifyContent: 'center', py: 4 }}><CircularProgress /></Box>
            ) : (
              <DataTable
                rows={(responsesData?.items || []) as unknown as Record<string, unknown>[]}
                columns={[
                  { field: 'id', headerName: 'Response ID', width: 120 },
                  { field: 'respondent_name', headerName: 'Name', flex: 1 },
                  { field: 'respondent_email', headerName: 'Email', flex: 1.5 },
                  {
                    field: 'submitted_at',
                    headerName: 'Submitted',
                    width: 160,
                    renderCell: (p) => formatDateTime(p.value as string),
                  },
                ]}
                getRowId={(row) => row['id'] as string}
                emptyMessage="No responses yet"
              />
            )}
          </TabPanel>

          {/* Tokens Tab */}
          <TabPanel value={tab} index={2}>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 2, flexWrap: 'wrap', gap: 1 }}>
              <Typography variant="body2" color="text.secondary">
                {tokensData?.meta?.total || 0} total tokens
              </Typography>
              <Box sx={{ display: 'flex', gap: 1 }}>
                <Button
                  startIcon={<Send />}
                  variant="outlined"
                  size="small"
                  onClick={handleSendReminders}
                >
                  Send Reminders
                </Button>
                <Button startIcon={<GetApp />} variant="outlined" size="small">
                  Export
                </Button>
              </Box>
            </Box>
            {tokensLoading ? (
              <Box sx={{ display: 'flex', justifyContent: 'center', py: 4 }}><CircularProgress /></Box>
            ) : (
              <DataTable
                rows={(tokensData?.items || []) as unknown as Record<string, unknown>[]}
                columns={tokenColumns}
                getRowId={(row) => row['token_id'] as string}
                emptyMessage="No tokens generated yet. Distribute the campaign to create tokens."
              />
            )}
          </TabPanel>

          {/* Analytics Tab */}
          <TabPanel value={tab} index={3}>
            <Grid container spacing={3}>
              <Grid item xs={12}>
                <Typography variant="subtitle2" fontWeight={700} gutterBottom>
                  CO Attainment Analysis
                </Typography>
                {campaign.stats?.submitted > 0 ? (
                  <COAttainmentBar data={mockCOData} target={60} height={300} />
                ) : (
                  <Alert severity="info">
                    Analytics will be available once responses are collected.
                  </Alert>
                )}
              </Grid>
            </Grid>
          </TabPanel>

          {/* AI Insights Tab */}
          <TabPanel value={tab} index={4}>
            <Box sx={{ display: 'flex', justifyContent: 'flex-end', mb: 2 }}>
              <Button
                variant="contained"
                startIcon={generatingInsights ? <CircularProgress size={16} color="inherit" /> : <AutoAwesome />}
                onClick={handleGenerateInsights}
                disabled={generatingInsights || !campaign.stats?.submitted}
              >
                {generatingInsights ? 'Generating...' : 'Generate AI Insights'}
              </Button>
            </Box>

            {!campaign.stats?.submitted ? (
              <Alert severity="info">Collect responses first to generate AI insights.</Alert>
            ) : insights && insights.length > 0 ? (
              <Grid container spacing={3}>
                {insights.map((insight) => (
                  <Grid item xs={12} key={insight.id}>
                    <Card variant="outlined">
                      <CardHeader
                        title="AI Analysis"
                        subheader={formatDateTime(insight.generated_at)}
                        titleTypographyProps={{ variant: 'subtitle1', fontWeight: 700 }}
                      />
                      <CardContent>
                        <Typography variant="body2" sx={{ mb: 2 }}>{insight.summary}</Typography>
                        <Divider sx={{ mb: 2 }} />
                        <Typography variant="subtitle2" gutterBottom>Key Findings</Typography>
                        <Box component="ul" sx={{ pl: 2, mb: 2 }}>
                          {insight.key_findings.map((f, i) => (
                            <Typography key={i} component="li" variant="body2" sx={{ mb: 0.5 }}>{f}</Typography>
                          ))}
                        </Box>
                        <Typography variant="subtitle2" gutterBottom>Recommendations</Typography>
                        <Box component="ul" sx={{ pl: 2 }}>
                          {insight.recommendations.map((r, i) => (
                            <Typography key={i} component="li" variant="body2" sx={{ mb: 0.5 }}>{r}</Typography>
                          ))}
                        </Box>
                      </CardContent>
                    </Card>
                  </Grid>
                ))}
              </Grid>
            ) : (
              <Alert severity="warning">No insights generated yet. Click "Generate AI Insights" to analyze responses.</Alert>
            )}
          </TabPanel>
        </Box>
      </Paper>
    </Box>
  );
};

export default CampaignDetailPage;
