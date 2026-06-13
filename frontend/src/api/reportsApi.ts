import { baseApi } from './baseApi';
import { ReportHistory } from '@/types';

interface GenerateReportParams {
  report_type: 'nba_sar' | 'naac_ssr' | 'campaign_summary';
  academic_year?: string;
  program_id?: string;
  campaign_id?: string;
  format?: 'pdf' | 'excel';
}

interface NBASARReport {
  id: string;
  academic_year: string;
  program: string;
  po_attainment: Record<string, number>;
  co_attainment_by_subject: Record<string, Record<string, number>>;
  generated_at: string;
}

interface NAACReport {
  id: string;
  academic_year: string;
  criterion_1_4: Record<string, unknown>;
  generated_at: string;
}

export const reportsApi = baseApi.injectEndpoints({
  endpoints: (builder) => ({
    generateReport: builder.mutation<{ report_id: string; status: string }, GenerateReportParams>({
      query: (data) => ({
        url: '/reports/generate',
        method: 'POST',
        body: data,
      }),
      invalidatesTags: [{ type: 'Report', id: 'HISTORY' }],
    }),
    getReportHistory: builder.query<ReportHistory[], { page?: number; per_page?: number }>({
      query: (params) => ({ url: '/reports/history', params }),
      providesTags: [{ type: 'Report', id: 'HISTORY' }],
    }),
    downloadPDF: builder.query<Blob, string>({
      query: (reportId) => ({
        url: `/reports/${reportId}/download/pdf`,
        responseHandler: (response) => response.blob(),
      }),
    }),
    downloadExcel: builder.query<Blob, string>({
      query: (reportId) => ({
        url: `/reports/${reportId}/download/excel`,
        responseHandler: (response) => response.blob(),
      }),
    }),
    getNBASAR: builder.query<NBASARReport, { academic_year: string; program_id: string }>({
      query: (params) => ({ url: '/reports/nba-sar', params }),
      providesTags: [{ type: 'Report', id: 'NBA_SAR' }],
    }),
    getNAACReport: builder.query<NAACReport, { academic_year: string }>({
      query: (params) => ({ url: '/reports/naac-ssr', params }),
      providesTags: [{ type: 'Report', id: 'NAAC_SSR' }],
    }),
    getCampaignReport: builder.query<Record<string, unknown>, string>({
      query: (campaignId) => `/reports/campaigns/${campaignId}`,
      providesTags: (_, __, id) => [{ type: 'Report', id }],
    }),
    getReportStatus: builder.query<{ status: string; progress?: number }, string>({
      query: (reportId) => `/reports/${reportId}/status`,
    }),
  }),
});

export const {
  useGenerateReportMutation,
  useGetReportHistoryQuery,
  useGetNBASARQuery,
  useGetNAACReportQuery,
  useGetCampaignReportQuery,
  useGetReportStatusQuery,
} = reportsApi;
