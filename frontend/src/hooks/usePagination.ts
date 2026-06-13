import { useState, useCallback } from 'react';
import { GridPaginationModel } from '@mui/x-data-grid';

interface PaginationState {
  page: number;
  perPage: number;
}

interface PaginationResult {
  page: number;
  perPage: number;
  setPage: (page: number) => void;
  setPerPage: (perPage: number) => void;
  paginationModel: GridPaginationModel;
  onPaginationModelChange: (model: GridPaginationModel) => void;
  reset: () => void;
}

export const usePagination = (initialPage = 0, initialPerPage = 20): PaginationResult => {
  const [pagination, setPagination] = useState<PaginationState>({
    page: initialPage,
    perPage: initialPerPage,
  });

  const setPage = useCallback((page: number) => {
    setPagination((prev) => ({ ...prev, page }));
  }, []);

  const setPerPage = useCallback((perPage: number) => {
    setPagination((prev) => ({ ...prev, perPage, page: 0 }));
  }, []);

  const onPaginationModelChange = useCallback((model: GridPaginationModel) => {
    setPagination({ page: model.page, perPage: model.pageSize });
  }, []);

  const reset = useCallback(() => {
    setPagination({ page: initialPage, perPage: initialPerPage });
  }, [initialPage, initialPerPage]);

  return {
    page: pagination.page,
    perPage: pagination.perPage,
    setPage,
    setPerPage,
    paginationModel: { page: pagination.page, pageSize: pagination.perPage },
    onPaginationModelChange,
    reset,
  };
};
