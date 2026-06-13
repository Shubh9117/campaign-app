/// <reference types="vite/client" />
import { createApi, fetchBaseQuery, BaseQueryFn, FetchArgs, FetchBaseQueryError } from '@reduxjs/toolkit/query/react';
import { RootState } from '@/store';
import { updateToken, clearCredentials } from '@/store/authSlice';

const BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';

const baseQuery = fetchBaseQuery({
  baseUrl: BASE_URL,
  prepareHeaders: (headers, { getState }) => {
    const token = (getState() as RootState).auth.token;
    if (token) {
      headers.set('Authorization', `Bearer ${token}`);
    }
    headers.set('Content-Type', 'application/json');
    return headers;
  },
});

/** Unwrap backend's { success, data, meta? } envelope automatically. */
function unwrapResponse(result: { data?: unknown; error?: unknown }): { data?: unknown; error?: unknown } {
  if (!result.data || typeof result.data !== 'object') return result;
  const d = result.data as Record<string, unknown>;
  if ('success' in d && 'data' in d) {
    // Paginated: { success, data: T[], meta: {...} } → { items: T[], meta: {...} }
    if ('meta' in d) {
      return { ...result, data: { items: d.data, meta: d.meta } };
    }
    // Simple: { success, data: T } → T
    return { ...result, data: d.data };
  }
  return result;
}

const baseQueryWithReauth: BaseQueryFn<string | FetchArgs, unknown, FetchBaseQueryError> = async (
  args,
  api,
  extraOptions
) => {
  let result = await baseQuery(args, api, extraOptions);
  result = unwrapResponse(result) as typeof result;

  if (result.error && result.error.status === 401) {
    const refreshToken = (api.getState() as RootState).auth.refreshToken;

    if (refreshToken) {
      const refreshResult = await baseQuery(
        {
          url: '/auth/refresh',
          method: 'POST',
          body: { refresh_token: refreshToken },
        },
        api,
        extraOptions
      );

      if (refreshResult.data) {
        const tokenData = refreshResult.data as { access_token: string };
        api.dispatch(updateToken(tokenData.access_token));
        let retried = await baseQuery(args, api, extraOptions);
        retried = unwrapResponse(retried) as typeof retried;
        result = retried;
      } else {
        api.dispatch(clearCredentials());
      }
    } else {
      api.dispatch(clearCredentials());
    }
  }

  return result;
};

export const baseApi = createApi({
  reducerPath: 'api',
  baseQuery: baseQueryWithReauth,
  tagTypes: ['Campaign', 'Template', 'Analytics', 'Report', 'User', 'Attainment', 'CustomForm', 'Token', 'Response'],
  endpoints: () => ({}),
});

export default baseApi;
