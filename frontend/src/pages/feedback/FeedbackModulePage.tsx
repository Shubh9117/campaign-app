import React from 'react';
import {
  Box,
  Grid,
  Button,
  Card,
  CardContent,
  Typography,
  Chip,
  CircularProgress,
  Alert,
} from '@mui/material';
import { Add, Campaign, People, TrendingUp } from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { useListCampaignsQuery } from '@/api/campaignsApi';
import PageHeader from '@/components/common/PageHeader';
import StatCard from '@/components/common/StatCard';
import StatusChip from '@/components/common/StatusChip';
import ResponseRateBar from '@/components/common/ResponseRateBar';
import { FeedbackType, CampaignStatus } from '@/types';
import { FEEDBACK_TYPE_LABELS } from '@/utils/constants';
import { formatDate } from '@/utils/formatters';

interface FeedbackModulePageProps {
  feedbackType: FeedbackType;
}

const FeedbackModulePage: React.FC<FeedbackModulePageProps> = ({ feedbackType }) => {
  const navigate = useNavigate();

  const { data, isLoading, isError } = useListCampaignsQuery({
    feedback_type: feedbackType,
    per_page: 50,
  });

  const typeName = FEEDBACK_TYPE_LABELS[feedbackType];
  const campaigns = data?.items || [];

  const activeCampaigns = campaigns.filter((c) => c.status === CampaignStatus.ACTIVE);
  const totalResponses = campaigns.reduce((sum, c) => sum + (c.stats?.submitted || 0), 0);
  const avgRate = campaigns.length > 0
    ? campaigns.reduce((sum, c) => sum + (c.stats?.response_rate || 0), 0) / campaigns.length
    : 0;

  return (
    <Box>
      <PageHeader
        title={`${typeName} Feedback`}
        subtitle={`Manage ${typeName} feedback campaigns`}
        breadcrumbs={[
          { label: 'Dashboard', path: '/' },
          { label: typeName },
        ]}
        action={
          <Button
            variant="contained"
            startIcon={<Add />}
            onClick={() => navigate('/campaigns/new', { state: { feedbackType } })}
          >
            New Campaign
          </Button>
        }
      />

      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={4}>
          <StatCard
            title="Total Campaigns"
            value={campaigns.length}
            icon={<Campaign />}
            iconColor="#1565c0"
          />
        </Grid>
        <Grid item xs={12} sm={4}>
          <StatCard
            title="Active Campaigns"
            value={activeCampaigns.length}
            icon={<TrendingUp />}
            iconColor="#2e7d32"
          />
        </Grid>
        <Grid item xs={12} sm={4}>
          <StatCard
            title="Total Responses"
            value={totalResponses}
            icon={<People />}
            iconColor="#e65100"
            subtitle={`Avg ${avgRate.toFixed(0)}% response rate`}
          />
        </Grid>
      </Grid>

      {isLoading ? (
        <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}><CircularProgress /></Box>
      ) : isError ? (
        <Alert severity="error">Failed to load campaigns</Alert>
      ) : campaigns.length === 0 ? (
        <Card>
          <CardContent sx={{ textAlign: 'center', py: 6 }}>
            <Campaign sx={{ fontSize: 64, color: 'text.disabled', mb: 2 }} />
            <Typography variant="h6" color="text.secondary" gutterBottom>
              No {typeName} campaigns yet
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
              Create your first {typeName} feedback campaign to start collecting responses.
            </Typography>
            <Button
              variant="contained"
              startIcon={<Add />}
              onClick={() => navigate('/campaigns/new', { state: { feedbackType } })}
            >
              Create First Campaign
            </Button>
          </CardContent>
        </Card>
      ) : (
        <Grid container spacing={2}>
          {campaigns.map((campaign) => (
            <Grid item xs={12} md={6} lg={4} key={campaign.id}>
              <Card
                sx={{ cursor: 'pointer', transition: 'box-shadow 0.2s', '&:hover': { boxShadow: 4 } }}
                onClick={() => navigate(`/campaigns/${campaign.id}`)}
              >
                <CardContent>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                    <StatusChip status={campaign.status} />
                    <Typography variant="caption" color="text.secondary">
                      {campaign.academic_year}
                    </Typography>
                  </Box>
                  <Typography variant="subtitle2" fontWeight={700} sx={{ mb: 1 }} noWrap>
                    {campaign.title}
                  </Typography>
                  {campaign.stats && (
                    <ResponseRateBar
                      submitted={campaign.stats.submitted}
                      total={campaign.stats.total_tokens}
                    />
                  )}
                  <Typography variant="caption" color="text.secondary" sx={{ mt: 1, display: 'block' }}>
                    Created {formatDate(campaign.created_at)}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>
      )}
    </Box>
  );
};

export default FeedbackModulePage;
