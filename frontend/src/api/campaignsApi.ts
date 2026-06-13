import { baseApi } from './baseApi';
import {
  Campaign,
  CampaignFilters,
  FeedbackToken,
  FeedbackResponse,
  ListResponse,
  CampaignStats,
} from '@/types';

interface CreateCampaignData {
  title: string;
  feedback_type: string;
  academic_year: string;
  semester?: number;
  template_id: string;
  subject_id?: string;
  program_id?: string;
  close_date?: string;
}

interface DistributeCampaignData {
  type: string;
  emails?: string[];
  send_immediately: boolean;
  send_date?: string;
}

export const campaignsApi = baseApi.injectEndpoints({
  endpoints: (builder) => ({
    listCampaigns: builder.query<ListResponse<Campaign>, CampaignFilters>({
      query: (filters) => ({
        url: '/campaigns',
        params: filters,
      }),
      providesTags: (result) =>
        result
          ? [
              ...result.items.map(({ id }) => ({ type: 'Campaign' as const, id })),
              { type: 'Campaign', id: 'LIST' },
            ]
          : [{ type: 'Campaign', id: 'LIST' }],
    }),
    getCampaign: builder.query<Campaign, string>({
      query: (id) => `/campaigns/${id}`,
      providesTags: (_, __, id) => [{ type: 'Campaign', id }],
    }),
    createCampaign: builder.mutation<Campaign, CreateCampaignData>({
      query: (data) => ({
        url: '/campaigns',
        method: 'POST',
        body: data,
      }),
      invalidatesTags: [{ type: 'Campaign', id: 'LIST' }],
    }),
    updateCampaign: builder.mutation<Campaign, { id: string; data: Partial<CreateCampaignData> }>({
      query: ({ id, data }) => ({
        url: `/campaigns/${id}`,
        method: 'PATCH',
        body: data,
      }),
      invalidatesTags: (_, __, { id }) => [{ type: 'Campaign', id }],
    }),
    deleteCampaign: builder.mutation<void, string>({
      query: (id) => ({
        url: `/campaigns/${id}`,
        method: 'DELETE',
      }),
      invalidatesTags: [{ type: 'Campaign', id: 'LIST' }],
    }),
    publishCampaign: builder.mutation<Campaign, string>({
      query: (id) => ({
        url: `/campaigns/${id}/publish`,
        method: 'POST',
      }),
      invalidatesTags: (_, __, id) => [{ type: 'Campaign', id }, { type: 'Campaign', id: 'LIST' }],
    }),
    pauseCampaign: builder.mutation<Campaign, string>({
      query: (id) => ({
        url: `/campaigns/${id}/pause`,
        method: 'POST',
      }),
      invalidatesTags: (_, __, id) => [{ type: 'Campaign', id }],
    }),
    resumeCampaign: builder.mutation<Campaign, string>({
      query: (id) => ({
        url: `/campaigns/${id}/resume`,
        method: 'POST',
      }),
      invalidatesTags: (_, __, id) => [{ type: 'Campaign', id }],
    }),
    closeCampaign: builder.mutation<Campaign, string>({
      query: (id) => ({
        url: `/campaigns/${id}/close`,
        method: 'POST',
      }),
      invalidatesTags: (_, __, id) => [{ type: 'Campaign', id }, { type: 'Campaign', id: 'LIST' }],
    }),
    distributeCampaign: builder.mutation<
      { tokens_created: number; emails_sent: number },
      { id: string; data: DistributeCampaignData }
    >({
      query: ({ id, data }) => ({
        url: `/campaigns/${id}/distribute`,
        method: 'POST',
        body: data,
      }),
      invalidatesTags: (_, __, { id }) => [{ type: 'Campaign', id }, { type: 'Token', id: 'LIST' }],
    }),
    getCampaignStats: builder.query<CampaignStats, string>({
      query: (id) => `/campaigns/${id}/stats`,
      providesTags: (_, __, id) => [{ type: 'Campaign', id }],
    }),
    listTokens: builder.query<ListResponse<FeedbackToken>, { campaignId: string; page?: number; per_page?: number }>({
      query: ({ campaignId, ...params }) => ({
        url: `/campaigns/${campaignId}/tokens`,
        params,
      }),
      providesTags: [{ type: 'Token', id: 'LIST' }],
    }),
    sendReminders: builder.mutation<{ sent: number }, { campaignId: string; token_ids?: string[] }>({
      query: ({ campaignId, ...data }) => ({
        url: `/campaigns/${campaignId}/reminders`,
        method: 'POST',
        body: data,
      }),
    }),
    listResponses: builder.query<
      ListResponse<FeedbackResponse>,
      { campaignId: string; page?: number; per_page?: number }
    >({
      query: ({ campaignId, ...params }) => ({
        url: `/campaigns/${campaignId}/responses`,
        params,
      }),
      providesTags: [{ type: 'Response', id: 'LIST' }],
    }),
    addRespondents: builder.mutation<{ added: number }, { campaignId: string; emails: string[] }>({
      query: ({ campaignId, emails }) => ({
        url: `/campaigns/${campaignId}/respondents`,
        method: 'POST',
        body: { emails },
      }),
      invalidatesTags: (_, __, { campaignId }) => [{ type: 'Campaign', id: campaignId }],
    }),
  }),
});

export const {
  useListCampaignsQuery,
  useGetCampaignQuery,
  useCreateCampaignMutation,
  useUpdateCampaignMutation,
  useDeleteCampaignMutation,
  usePublishCampaignMutation,
  usePauseCampaignMutation,
  useResumeCampaignMutation,
  useCloseCampaignMutation,
  useDistributeCampaignMutation,
  useGetCampaignStatsQuery,
  useListTokensQuery,
  useSendRemindersMutation,
  useListResponsesQuery,
  useAddRespondentsMutation,
} = campaignsApi;
