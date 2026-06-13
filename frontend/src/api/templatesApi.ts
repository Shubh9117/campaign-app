import { baseApi } from './baseApi';
import { Template, FeedbackType, ListResponse } from '@/types';

interface CreateTemplateData {
  name: string;
  description?: string;
  feedback_type: FeedbackType;
  sections?: Template['sections'];
  settings?: Partial<Template['settings']>;
}

export const templatesApi = baseApi.injectEndpoints({
  endpoints: (builder) => ({
    listTemplates: builder.query<ListResponse<Template>, { feedback_type?: FeedbackType; page?: number; per_page?: number }>({
      query: (params) => ({ url: '/templates', params }),
      providesTags: [{ type: 'Template', id: 'LIST' }],
    }),
    getTemplate: builder.query<Template, string>({
      query: (id) => `/templates/${id}`,
      providesTags: (_, __, id) => [{ type: 'Template', id }],
    }),
    createTemplate: builder.mutation<Template, CreateTemplateData>({
      query: (data) => ({
        url: '/templates',
        method: 'POST',
        body: data,
      }),
      invalidatesTags: [{ type: 'Template', id: 'LIST' }],
    }),
    updateTemplate: builder.mutation<Template, { id: string; data: Partial<CreateTemplateData> }>({
      query: ({ id, data }) => ({
        url: `/templates/${id}`,
        method: 'PATCH',
        body: data,
      }),
      invalidatesTags: (_, __, { id }) => [{ type: 'Template', id }, { type: 'Template', id: 'LIST' }],
    }),
    deleteTemplate: builder.mutation<void, string>({
      query: (id) => ({
        url: `/templates/${id}`,
        method: 'DELETE',
      }),
      invalidatesTags: [{ type: 'Template', id: 'LIST' }],
    }),
    cloneTemplate: builder.mutation<Template, { id: string; name: string }>({
      query: ({ id, name }) => ({
        url: `/templates/${id}/clone`,
        method: 'POST',
        body: { name },
      }),
      invalidatesTags: [{ type: 'Template', id: 'LIST' }],
    }),
    previewTemplate: builder.query<Template, string>({
      query: (id) => `/templates/${id}/preview`,
    }),
    listByType: builder.query<Template[], FeedbackType>({
      query: (type) => ({ url: '/templates', params: { feedback_type: type, per_page: 100 } }),
      transformResponse: (response: ListResponse<Template>) => response.items,
      providesTags: [{ type: 'Template', id: 'LIST' }],
    }),
    listSystemTemplates: builder.query<Template[], void>({
      query: () => ({ url: '/templates', params: { is_system: true, per_page: 100 } }),
      transformResponse: (response: ListResponse<Template>) => response.items,
      providesTags: [{ type: 'Template', id: 'LIST' }],
    }),
  }),
});

export const {
  useListTemplatesQuery,
  useGetTemplateQuery,
  useCreateTemplateMutation,
  useUpdateTemplateMutation,
  useDeleteTemplateMutation,
  useCloneTemplateMutation,
  usePreviewTemplateQuery,
  useListByTypeQuery,
  useListSystemTemplatesQuery,
} = templatesApi;
