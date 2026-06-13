import { createSlice, PayloadAction } from '@reduxjs/toolkit';

interface UIState {
  sidebarOpen: boolean;
  loadingGlobal: boolean;
  breadcrumbs: Array<{ label: string; path?: string }>;
}

const initialState: UIState = {
  sidebarOpen: true,
  loadingGlobal: false,
  breadcrumbs: [],
};

const uiSlice = createSlice({
  name: 'ui',
  initialState,
  reducers: {
    toggleSidebar: (state) => {
      state.sidebarOpen = !state.sidebarOpen;
    },
    setSidebarOpen: (state, action: PayloadAction<boolean>) => {
      state.sidebarOpen = action.payload;
    },
    setLoadingGlobal: (state, action: PayloadAction<boolean>) => {
      state.loadingGlobal = action.payload;
    },
    setBreadcrumbs: (state, action: PayloadAction<Array<{ label: string; path?: string }>>) => {
      state.breadcrumbs = action.payload;
    },
  },
});

export const { toggleSidebar, setSidebarOpen, setLoadingGlobal, setBreadcrumbs } = uiSlice.actions;
export default uiSlice.reducer;
export type { UIState };
