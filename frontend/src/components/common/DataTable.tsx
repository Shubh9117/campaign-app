import React from 'react';
import {
  Box,
  Typography,
  CircularProgress,
  Paper,
} from '@mui/material';
import {
  DataGrid,
  GridColDef,
  GridPaginationModel,
  GridRowSelectionModel,
  GridSortModel,
} from '@mui/x-data-grid';
import { InboxOutlined } from '@mui/icons-material';

interface DataTableProps {
  rows: Record<string, unknown>[];
  columns: GridColDef[];
  loading?: boolean;
  rowCount?: number;
  paginationModel?: GridPaginationModel;
  onPaginationModelChange?: (model: GridPaginationModel) => void;
  sortModel?: GridSortModel;
  onSortModelChange?: (model: GridSortModel) => void;
  onRowSelectionModelChange?: (selection: GridRowSelectionModel) => void;
  checkboxSelection?: boolean;
  disableRowSelectionOnClick?: boolean;
  autoHeight?: boolean;
  density?: 'compact' | 'standard' | 'comfortable';
  getRowId?: (row: Record<string, unknown>) => string;
  emptyMessage?: string;
  pageSizeOptions?: number[];
  hideFooter?: boolean;
  sx?: Record<string, unknown>;
}

const CustomNoRowsOverlay: React.FC<{ message: string }> = ({ message }) => (
  <Box
    sx={{
      display: 'flex',
      flexDirection: 'column',
      alignItems: 'center',
      justifyContent: 'center',
      height: '100%',
      py: 8,
      color: 'text.secondary',
    }}
  >
    <InboxOutlined sx={{ fontSize: 48, mb: 2, opacity: 0.4 }} />
    <Typography variant="body2">{message}</Typography>
  </Box>
);

const CustomLoadingOverlay: React.FC = () => (
  <Box
    sx={{
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      height: '100%',
      py: 8,
    }}
  >
    <CircularProgress />
  </Box>
);

export const DataTable: React.FC<DataTableProps> = ({
  rows,
  columns,
  loading = false,
  rowCount,
  paginationModel,
  onPaginationModelChange,
  sortModel,
  onSortModelChange,
  onRowSelectionModelChange,
  checkboxSelection = false,
  disableRowSelectionOnClick = true,
  autoHeight = true,
  density = 'standard',
  getRowId,
  emptyMessage = 'No data found',
  pageSizeOptions = [10, 20, 50],
  hideFooter = false,
  sx,
}) => {
  return (
    <Paper
      elevation={0}
      sx={{
        border: '1px solid',
        borderColor: 'divider',
        borderRadius: 2,
        overflow: 'hidden',
        ...sx,
      }}
    >
      <DataGrid
        rows={rows}
        columns={columns}
        loading={loading}
        rowCount={rowCount}
        paginationModel={paginationModel}
        onPaginationModelChange={onPaginationModelChange}
        paginationMode={rowCount !== undefined ? 'server' : 'client'}
        sortModel={sortModel}
        onSortModelChange={onSortModelChange}
        onRowSelectionModelChange={onRowSelectionModelChange}
        checkboxSelection={checkboxSelection}
        disableRowSelectionOnClick={disableRowSelectionOnClick}
        autoHeight={autoHeight}
        density={density}
        getRowId={getRowId ? (row) => getRowId(row as Record<string, unknown>) : undefined}
        pageSizeOptions={pageSizeOptions}
        hideFooter={hideFooter}
        slots={{
          noRowsOverlay: () => <CustomNoRowsOverlay message={emptyMessage} />,
          loadingOverlay: CustomLoadingOverlay,
        }}
        sx={{
          border: 'none',
          '& .MuiDataGrid-columnHeader': {
            backgroundColor: '#f8fafc',
            fontWeight: 600,
            fontSize: '0.8125rem',
          },
          '& .MuiDataGrid-cell': {
            fontSize: '0.875rem',
          },
          '& .MuiDataGrid-row:hover': {
            backgroundColor: 'rgba(21, 101, 192, 0.04)',
          },
          '& .MuiDataGrid-footerContainer': {
            borderTop: '1px solid',
            borderColor: 'divider',
          },
        }}
      />
    </Paper>
  );
};

export default DataTable;
