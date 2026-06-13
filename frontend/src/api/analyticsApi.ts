import { baseApi } from './baseApi';
import {
  COAttainment,
  POAttainment,
  DashboardStats,
  FeedbackTypeSummary,
  TrendData,
  GapAnalysisItem,
  AIInsight,
} from '@/types';

interface DashboardData {
  stats: DashboardStats;
  feedback_summary: FeedbackTypeSummary[];
  recent_po_attainment: POAttainment[];
  response_rate_by_type: Array<{ feedback_type: string; rate: number }>;
}

interface AttainmentFilters {
  program_id?: string;
  academic_year?: string;
  subject_id?: string;
  semester?: number;
}

export const analyticsApi = baseApi.injectEndpoints({
  endpoints: (builder) => ({
    getDashboard: builder.query<DashboardData, void>({
      query: () => '/analytics/dashboard',
      providesTags: [{ type: 'Analytics', id: 'DASHBOARD' }],
    }),
    getCOAttainment: builder.query<COAttainment[], AttainmentFilters>({
      query: (params) => ({ url: '/analytics/co-attainment', params }),
      providesTags: [{ type: 'Attainment', id: 'CO' }],
    }),
    getPOAttainment: builder.query<POAttainment[], AttainmentFilters>({
      query: (params) => ({ url: '/analytics/po-attainment', params }),
      providesTags: [{ type: 'Attainment', id: 'PO' }],
    }),
    getTrends: builder.query<TrendData[], { program_id?: string; years?: number }>({
      query: (params) => ({ url: '/analytics/trends', params }),
      providesTags: [{ type: 'Analytics', id: 'TRENDS' }],
    }),
    getGapAnalysis: builder.query<GapAnalysisItem[], AttainmentFilters>({
      query: (params) => ({ url: '/analytics/gap-analysis', params }),
      providesTags: [{ type: 'Analytics', id: 'GAP' }],
    }),
    getResponseRates: builder.query<
      Array<{ feedback_type: string; rate: number; count: number }>,
      { academic_year?: string }
    >({
      query: (params) => ({ url: '/analytics/response-rates', params }),
      providesTags: [{ type: 'Analytics', id: 'RESPONSE_RATES' }],
    }),
    getDepartmentAnalytics: builder.query<
      { department_id: string; stats: DashboardStats; co_attainment: COAttainment[] },
      string
    >({
      query: (departmentId) => `/analytics/departments/${departmentId}`,
      providesTags: (_, __, id) => [{ type: 'Analytics', id: `DEPT_${id}` }],
    }),
    getProgramAnalytics: builder.query<
      { program_id: string; po_attainment: POAttainment[]; trends: TrendData[] },
      string
    >({
      query: (programId) => `/analytics/programs/${programId}`,
      providesTags: (_, __, id) => [{ type: 'Analytics', id: `PROG_${id}` }],
    }),
    generateAIInsights: builder.mutation<AIInsight, { campaign_id: string }>({
      query: (data) => ({
        url: '/analytics/ai-insights',
        method: 'POST',
        body: data,
      }),
      invalidatesTags: [{ type: 'Analytics', id: 'AI_INSIGHTS' }],
    }),
    getAIInsights: builder.query<AIInsight[], { campaign_id?: string }>({
      query: (params) => ({ url: '/analytics/ai-insights', params }),
      providesTags: [{ type: 'Analytics', id: 'AI_INSIGHTS' }],
    }),
  }),
});

export const {
  useGetDashboardQuery,
  useGetCOAttainmentQuery,
  useGetPOAttainmentQuery,
  useGetTrendsQuery,
  useGetGapAnalysisQuery,
  useGetResponseRatesQuery,
  useGetDepartmentAnalyticsQuery,
  useGetProgramAnalyticsQuery,
  useGenerateAIInsightsMutation,
  useGetAIInsightsQuery,
} = analyticsApi;
