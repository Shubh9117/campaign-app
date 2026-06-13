import { baseApi } from './baseApi';
import { CustomForm, Section, Question, Template, ListResponse } from '@/types';

interface CreateFormData {
  name: string;
  description?: string;
}

interface AddSectionData {
  title: string;
  description?: string;
  order?: number;
}

interface AddQuestionData {
  type: string;
  text: string;
  description?: string;
  scale?: number;
  options?: Array<{ value: string; label: string }>;
  is_required?: boolean;
  is_co_mapped?: boolean;
  co_id?: string;
  is_po_mapped?: boolean;
  po_id?: string;
}

interface ReorderItem {
  id: string;
  order: number;
}

export const customBuilderApi = baseApi.injectEndpoints({
  endpoints: (builder) => ({
    listForms: builder.query<ListResponse<CustomForm>, { page?: number; per_page?: number }>({
      query: (params) => ({ url: '/custom-forms', params }),
      providesTags: [{ type: 'CustomForm' as 'Template', id: 'LIST' }],
    }),
    createForm: builder.mutation<CustomForm, CreateFormData>({
      query: (data) => ({
        url: '/custom-forms',
        method: 'POST',
        body: data,
      }),
      invalidatesTags: [{ type: 'Template', id: 'LIST' }],
    }),
    getForm: builder.query<CustomForm, string>({
      query: (id) => `/custom-forms/${id}`,
      providesTags: (_, __, id) => [{ type: 'Template', id }],
    }),
    updateForm: builder.mutation<CustomForm, { id: string; data: Partial<CreateFormData> }>({
      query: ({ id, data }) => ({
        url: `/custom-forms/${id}`,
        method: 'PATCH',
        body: data,
      }),
      invalidatesTags: (_, __, { id }) => [{ type: 'Template', id }],
    }),
    deleteForm: builder.mutation<void, string>({
      query: (id) => ({
        url: `/custom-forms/${id}`,
        method: 'DELETE',
      }),
      invalidatesTags: [{ type: 'Template', id: 'LIST' }],
    }),
    addSection: builder.mutation<Section, { formId: string; data: AddSectionData }>({
      query: ({ formId, data }) => ({
        url: `/custom-forms/${formId}/sections`,
        method: 'POST',
        body: data,
      }),
      invalidatesTags: (_, __, { formId }) => [{ type: 'Template', id: formId }],
    }),
    updateSection: builder.mutation<Section, { formId: string; sectionId: string; data: Partial<AddSectionData> }>({
      query: ({ formId, sectionId, data }) => ({
        url: `/custom-forms/${formId}/sections/${sectionId}`,
        method: 'PATCH',
        body: data,
      }),
      invalidatesTags: (_, __, { formId }) => [{ type: 'Template', id: formId }],
    }),
    deleteSection: builder.mutation<void, { formId: string; sectionId: string }>({
      query: ({ formId, sectionId }) => ({
        url: `/custom-forms/${formId}/sections/${sectionId}`,
        method: 'DELETE',
      }),
      invalidatesTags: (_, __, { formId }) => [{ type: 'Template', id: formId }],
    }),
    reorderSections: builder.mutation<void, { formId: string; sections: ReorderItem[] }>({
      query: ({ formId, sections }) => ({
        url: `/custom-forms/${formId}/sections/reorder`,
        method: 'POST',
        body: { sections },
      }),
      invalidatesTags: (_, __, { formId }) => [{ type: 'Template', id: formId }],
    }),
    addQuestion: builder.mutation<Question, { formId: string; sectionId: string; data: AddQuestionData }>({
      query: ({ formId, sectionId, data }) => ({
        url: `/custom-forms/${formId}/sections/${sectionId}/questions`,
        method: 'POST',
        body: data,
      }),
      invalidatesTags: (_, __, { formId }) => [{ type: 'Template', id: formId }],
    }),
    updateQuestion: builder.mutation<
      Question,
      { formId: string; sectionId: string; questionId: string; data: Partial<AddQuestionData> | Partial<Question> }
    >({
      query: ({ formId, sectionId, questionId, data }) => ({
        url: `/custom-forms/${formId}/sections/${sectionId}/questions/${questionId}`,
        method: 'PATCH',
        body: data,
      }),
      invalidatesTags: (_, __, { formId }) => [{ type: 'Template', id: formId }],
    }),
    deleteQuestion: builder.mutation<void, { formId: string; sectionId: string; questionId: string }>({
      query: ({ formId, sectionId, questionId }) => ({
        url: `/custom-forms/${formId}/sections/${sectionId}/questions/${questionId}`,
        method: 'DELETE',
      }),
      invalidatesTags: (_, __, { formId }) => [{ type: 'Template', id: formId }],
    }),
    reorderQuestions: builder.mutation<
      void,
      { formId: string; sectionId: string; questions: ReorderItem[] }
    >({
      query: ({ formId, sectionId, questions }) => ({
        url: `/custom-forms/${formId}/sections/${sectionId}/questions/reorder`,
        method: 'POST',
        body: { questions },
      }),
      invalidatesTags: (_, __, { formId }) => [{ type: 'Template', id: formId }],
    }),
    previewForm: builder.query<CustomForm, string>({
      query: (id) => `/custom-forms/${id}/preview`,
    }),
    publishForm: builder.mutation<CustomForm, string>({
      query: (id) => ({
        url: `/custom-forms/${id}/publish`,
        method: 'POST',
      }),
      invalidatesTags: (_, __, id) => [{ type: 'Template', id }, { type: 'Template', id: 'LIST' }],
    }),
    saveAsTemplate: builder.mutation<Template, { formId: string; name: string; feedback_type: string }>({
      query: ({ formId, ...data }) => ({
        url: `/custom-forms/${formId}/save-as-template`,
        method: 'POST',
        body: data,
      }),
      invalidatesTags: [{ type: 'Template', id: 'LIST' }],
    }),
    getQuestionBank: builder.query<Question[], { type?: string }>({
      query: (params) => ({ url: '/custom-forms/question-bank', params }),
    }),
  }),
});

export const {
  useListFormsQuery,
  useCreateFormMutation,
  useGetFormQuery,
  useUpdateFormMutation,
  useDeleteFormMutation,
  useAddSectionMutation,
  useUpdateSectionMutation,
  useDeleteSectionMutation,
  useReorderSectionsMutation,
  useAddQuestionMutation,
  useUpdateQuestionMutation,
  useDeleteQuestionMutation,
  useReorderQuestionsMutation,
  usePreviewFormQuery,
  usePublishFormMutation,
  useSaveAsTemplateMutation,
  useGetQuestionBankQuery,
} = customBuilderApi;
