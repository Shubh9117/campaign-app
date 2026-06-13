import React, { useState } from 'react';
import {
  Box,
  Typography,
  TextField,
  FormControlLabel,
  Switch,
  Paper,
  Button,
  IconButton,
  Divider,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Tooltip,
} from '@mui/material';
import { Add, Delete, DragHandle } from '@mui/icons-material';
import { Question, QuestionType, QuestionOption } from '@/types';
import { QUESTION_TYPE_LABELS } from '@/utils/constants';

interface QuestionEditorProps {
  question: Question;
  onChange: (updated: Partial<Question>) => void;
}

export const QuestionEditor: React.FC<QuestionEditorProps> = ({ question, onChange }) => {
  const [newOption, setNewOption] = useState('');

  const addOption = () => {
    if (!newOption.trim()) return;
    const options = [...(question.options || [])];
    const value = `opt_${Date.now()}`;
    options.push({ value, label: newOption.trim() });
    onChange({ options });
    setNewOption('');
  };

  const updateOption = (index: number, label: string) => {
    const options = [...(question.options || [])];
    options[index] = { ...options[index], label };
    onChange({ options });
  };

  const removeOption = (index: number) => {
    const options = [...(question.options || [])];
    options.splice(index, 1);
    onChange({ options });
  };

  const addMatrixRow = () => {
    const rows = [...(question.matrix_rows || [])];
    rows.push({ id: `row_${Date.now()}`, text: `Row ${rows.length + 1}` });
    onChange({ matrix_rows: rows });
  };

  const updateMatrixRow = (index: number, text: string) => {
    const rows = [...(question.matrix_rows || [])];
    rows[index] = { ...rows[index], text };
    onChange({ matrix_rows: rows });
  };

  const removeMatrixRow = (index: number) => {
    const rows = [...(question.matrix_rows || [])];
    rows.splice(index, 1);
    onChange({ matrix_rows: rows });
  };

  const showOptions = [QuestionType.MCQ_SINGLE, QuestionType.MCQ_MULTIPLE, QuestionType.DROPDOWN, QuestionType.RANKING].includes(question.type);
  const showScale = [QuestionType.RATING_SCALE, QuestionType.MATRIX_RATING].includes(question.type);
  const showMatrix = question.type === QuestionType.MATRIX_RATING;

  return (
    <Paper
      elevation={0}
      sx={{ border: '1px solid', borderColor: 'divider', borderRadius: 2, p: 2, height: '100%' }}
    >
      <Typography variant="subtitle2" fontWeight={700} gutterBottom color="text.secondary">
        QUESTION PROPERTIES
      </Typography>
      <Divider sx={{ mb: 2 }} />

      <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
        <Box>
          <Typography variant="caption" color="primary.main" fontWeight={700}>
            {QUESTION_TYPE_LABELS[question.type]}
          </Typography>
        </Box>

        <TextField
          label="Question Text"
          value={question.text}
          onChange={(e) => onChange({ text: e.target.value })}
          fullWidth
          multiline
          rows={2}
          size="small"
        />

        <TextField
          label="Description (optional)"
          value={question.description || ''}
          onChange={(e) => onChange({ description: e.target.value })}
          fullWidth
          size="small"
          placeholder="Add a hint or explanation..."
        />

        <FormControlLabel
          control={
            <Switch
              checked={question.is_required}
              onChange={(e) => onChange({ is_required: e.target.checked })}
              size="small"
            />
          }
          label="Required"
        />

        {showScale && (
          <FormControl size="small" fullWidth>
            <InputLabel>Scale</InputLabel>
            <Select
              value={question.scale || 5}
              label="Scale"
              onChange={(e) => onChange({ scale: Number(e.target.value) })}
            >
              {[3, 4, 5, 7, 10].map((s) => (
                <MenuItem key={s} value={s}>{s} point scale</MenuItem>
              ))}
            </Select>
          </FormControl>
        )}

        {showOptions && (
          <Box>
            <Typography variant="caption" fontWeight={700} gutterBottom color="text.secondary">
              OPTIONS
            </Typography>
            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 0.75, mb: 1 }}>
              {(question.options || []).map((opt, i) => (
                <Box key={opt.value} sx={{ display: 'flex', gap: 0.5, alignItems: 'center' }}>
                  <DragHandle fontSize="small" sx={{ color: 'action.disabled', cursor: 'grab' }} />
                  <TextField
                    value={opt.label}
                    onChange={(e) => updateOption(i, e.target.value)}
                    size="small"
                    fullWidth
                    sx={{ '& input': { fontSize: '0.8125rem' } }}
                  />
                  <IconButton size="small" onClick={() => removeOption(i)} color="error">
                    <Delete fontSize="small" />
                  </IconButton>
                </Box>
              ))}
            </Box>
            <Box sx={{ display: 'flex', gap: 0.5 }}>
              <TextField
                value={newOption}
                onChange={(e) => setNewOption(e.target.value)}
                onKeyPress={(e) => { if (e.key === 'Enter') addOption(); }}
                placeholder="Add option..."
                size="small"
                fullWidth
                sx={{ '& input': { fontSize: '0.8125rem' } }}
              />
              <Button variant="outlined" size="small" onClick={addOption} startIcon={<Add />}>
                Add
              </Button>
            </Box>
          </Box>
        )}

        {showMatrix && (
          <Box>
            <Typography variant="caption" fontWeight={700} gutterBottom color="text.secondary">
              MATRIX ROWS
            </Typography>
            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 0.75, mb: 1 }}>
              {(question.matrix_rows || []).map((row, i) => (
                <Box key={row.id} sx={{ display: 'flex', gap: 0.5, alignItems: 'center' }}>
                  <TextField
                    value={row.text}
                    onChange={(e) => updateMatrixRow(i, e.target.value)}
                    size="small"
                    fullWidth
                  />
                  <IconButton size="small" onClick={() => removeMatrixRow(i)} color="error">
                    <Delete fontSize="small" />
                  </IconButton>
                </Box>
              ))}
            </Box>
            <Button variant="outlined" size="small" startIcon={<Add />} onClick={addMatrixRow}>
              Add Row
            </Button>
          </Box>
        )}

        <Divider />
        <Typography variant="caption" fontWeight={700} color="text.secondary">CO/PO MAPPING</Typography>

        <FormControlLabel
          control={
            <Switch
              checked={question.is_co_mapped}
              onChange={(e) => onChange({ is_co_mapped: e.target.checked })}
              size="small"
            />
          }
          label="Map to CO"
        />
        {question.is_co_mapped && (
          <TextField
            label="CO ID"
            value={question.co_id || ''}
            onChange={(e) => onChange({ co_id: e.target.value })}
            size="small"
            placeholder="e.g., CO1"
          />
        )}

        <FormControlLabel
          control={
            <Switch
              checked={question.is_po_mapped}
              onChange={(e) => onChange({ is_po_mapped: e.target.checked })}
              size="small"
            />
          }
          label="Map to PO"
        />
        {question.is_po_mapped && (
          <TextField
            label="PO ID"
            value={question.po_id || ''}
            onChange={(e) => onChange({ po_id: e.target.value })}
            size="small"
            placeholder="e.g., PO1"
          />
        )}
      </Box>
    </Paper>
  );
};

export default QuestionEditor;
