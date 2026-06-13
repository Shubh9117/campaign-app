/// <reference types="vite/client" />
import { createApi, fetchBaseQuery } from '@reduxjs/toolkit/query/react';
import { Section, FeedbackAnswer } from '@/types';

const BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';

interface PublicFormData {
  token: string;
  campaign_title: string;
  institution_name: string;
  sections: Section[];
  settings: {
    show_progress_bar: boolean;
    thank_you_message: string;
    allow_anonymous: boolean;
  };
  is_valid: boolean;
  error?: 'expired' | 'already_submitted' | 'invalid';
}

interface SubmitFormData {
  answers: FeedbackAnswer[];
  respondent_name?: string;
  respondent_email?: string;
}

export const publicApi = createApi({
  reducerPath: 'publicApi',
  baseQuery: fetchBaseQuery({ baseUrl: BASE_URL }),
  endpoints: (builder) => ({
    getPublicForm: builder.query<PublicFormData, string>({
      query: (token) => `/feedback/${token}`,
    }),
    submitForm: builder.mutation<{ success: boolean; message: string }, { token: string; data: SubmitFormData }>({
      query: ({ token, data }) => ({
        url: `/feedback/${token}/submit`,
        method: 'POST',
        body: data,
      }),
    }),
    getEventForm: builder.query<PublicFormData, string>({
      query: (campaignId) => `/events/${campaignId}/feedback`,
    }),
  }),
});

export const { useGetPublicFormQuery, useSubmitFormMutation, useGetEventFormQuery } = publicApi;
