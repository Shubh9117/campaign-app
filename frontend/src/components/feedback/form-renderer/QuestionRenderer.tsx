import React from 'react';
import {
  Box,
  Typography,
  TextField,
  Radio,
  RadioGroup,
  FormControlLabel,
  Checkbox,
  FormGroup,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  ToggleButton,
  ToggleButtonGroup,
  Slider,
  Rating,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  Chip,
} from '@mui/material';
import { Question, QuestionType, FeedbackAnswer } from '@/types';

interface QuestionRendererProps {
  question: Question;
  value: FeedbackAnswer['value'];
  onChange: (value: FeedbackAnswer['value']) => void;
  readOnly?: boolean;
}

const LIKERT_OPTIONS = [
  { value: '1', label: 'Strongly Disagree' },
  { value: '2', label: 'Disagree' },
  { value: '3', label: 'Neutral' },
  { value: '4', label: 'Agree' },
  { value: '5', label: 'Strongly Agree' },
];

export const QuestionRenderer: React.FC<QuestionRendererProps> = ({
  question,
  value,
  onChange,
  readOnly = false,
}) => {
  const renderInput = () => {
    switch (question.type) {
      case QuestionType.RATING_SCALE:
        return (
          <Box>
            <Rating
              value={Number(value) || 0}
              onChange={(_, v) => onChange(v?.toString() || '')}
              max={question.scale || 5}
              size="large"
              readOnly={readOnly}
              sx={{ fontSize: '2rem' }}
            />
            <Box sx={{ display: 'flex', justifyContent: 'space-between', mt: 0.5 }}>
              <Typography variant="caption" color="text.secondary">1 = Poor</Typography>
              <Typography variant="caption" color="text.secondary">{question.scale || 5} = Excellent</Typography>
            </Box>
            {value !== undefined && value !== null && (
              <Typography variant="body2" color="primary.main" sx={{ mt: 0.5, fontWeight: 600 }}>
                Selected: {String(value)} / {question.scale || 5}
              </Typography>
            )}
          </Box>
        );

      case QuestionType.LIKERT:
        return (
          <Box sx={{ overflowX: 'auto' }}>
            <ToggleButtonGroup
              value={value as string}
              exclusive
              onChange={(_, v) => { if (v !== null && !readOnly) onChange(v); }}
              sx={{ flexWrap: 'wrap', gap: 0.5 }}
            >
              {LIKERT_OPTIONS.map((opt) => (
                <ToggleButton
                  key={opt.value}
                  value={opt.value}
                  sx={{
                    px: 1.5,
                    py: 0.75,
                    fontSize: '0.75rem',
                    '&.Mui-selected': {
                      bgcolor: 'primary.main',
                      color: 'white',
                      '&:hover': { bgcolor: 'primary.dark' },
                    },
                  }}
                >
                  {opt.label}
                </ToggleButton>
              ))}
            </ToggleButtonGroup>
          </Box>
        );

      case QuestionType.MCQ_SINGLE:
        return (
          <RadioGroup
            value={value as string || ''}
            onChange={(e) => !readOnly && onChange(e.target.value)}
          >
            {(question.options || []).map((opt) => (
              <FormControlLabel
                key={opt.value}
                value={opt.value}
                control={<Radio size="small" />}
                label={opt.label}
                disabled={readOnly}
              />
            ))}
          </RadioGroup>
        );

      case QuestionType.MCQ_MULTIPLE:
        const selectedValues = (value as string[]) || [];
        return (
          <FormGroup>
            {(question.options || []).map((opt) => (
              <FormControlLabel
                key={opt.value}
                control={
                  <Checkbox
                    size="small"
                    checked={selectedValues.includes(opt.value)}
                    onChange={(e) => {
                      if (readOnly) return;
                      const updated = e.target.checked
                        ? [...selectedValues, opt.value]
                        : selectedValues.filter((v) => v !== opt.value);
                      onChange(updated);
                    }}
                  />
                }
                label={opt.label}
                disabled={readOnly}
              />
            ))}
          </FormGroup>
        );

      case QuestionType.TEXT_SHORT:
        return (
          <TextField
            value={value as string || ''}
            onChange={(e) => !readOnly && onChange(e.target.value)}
            fullWidth
            size="small"
            placeholder="Your answer..."
            inputProps={{ readOnly }}
          />
        );

      case QuestionType.TEXT_LONG:
        return (
          <TextField
            value={value as string || ''}
            onChange={(e) => !readOnly && onChange(e.target.value)}
            fullWidth
            multiline
            rows={4}
            placeholder="Your answer..."
            inputProps={{ readOnly }}
          />
        );

      case QuestionType.YES_NO:
        return (
          <ToggleButtonGroup
            value={value as string}
            exclusive
            onChange={(_, v) => { if (v !== null && !readOnly) onChange(v); }}
          >
            <ToggleButton
              value="yes"
              sx={{
                px: 4,
                '&.Mui-selected': { bgcolor: 'success.main', color: 'white', '&:hover': { bgcolor: 'success.dark' } },
              }}
            >
              Yes
            </ToggleButton>
            <ToggleButton
              value="no"
              sx={{
                px: 4,
                '&.Mui-selected': { bgcolor: 'error.main', color: 'white', '&:hover': { bgcolor: 'error.dark' } },
              }}
            >
              No
            </ToggleButton>
          </ToggleButtonGroup>
        );

      case QuestionType.DROPDOWN:
        return (
          <FormControl size="small" sx={{ minWidth: 240 }}>
            <InputLabel>Select option</InputLabel>
            <Select
              value={value as string || ''}
              label="Select option"
              onChange={(e) => !readOnly && onChange(e.target.value)}
              disabled={readOnly}
            >
              {(question.options || []).map((opt) => (
                <MenuItem key={opt.value} value={opt.value}>{opt.label}</MenuItem>
              ))}
            </Select>
          </FormControl>
        );

      case QuestionType.MATRIX_RATING:
        const matrixValue = (value as Record<string, number>) || {};
        const scale = question.scale || 5;
        const scaleLabels = Array.from({ length: scale }, (_, i) => i + 1);
        return (
          <Box sx={{ overflowX: 'auto' }}>
            <Table size="small">
              <TableHead>
                <TableRow>
                  <TableCell sx={{ minWidth: 180 }}>Statement</TableCell>
                  {scaleLabels.map((s) => (
                    <TableCell key={s} align="center" sx={{ minWidth: 50 }}>{s}</TableCell>
                  ))}
                </TableRow>
              </TableHead>
              <TableBody>
                {(question.matrix_rows || []).map((row) => (
                  <TableRow key={row.id}>
                    <TableCell>{row.text}</TableCell>
                    {scaleLabels.map((s) => (
                      <TableCell key={s} align="center">
                        <Radio
                          size="small"
                          checked={matrixValue[row.id] === s}
                          onChange={() => {
                            if (!readOnly) {
                              onChange({ ...matrixValue, [row.id]: s });
                            }
                          }}
                          disabled={readOnly}
                        />
                      </TableCell>
                    ))}
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </Box>
        );

      case QuestionType.NUMBER:
        return (
          <TextField
            value={value as string || ''}
            onChange={(e) => !readOnly && onChange(e.target.value)}
            type="number"
            size="small"
            sx={{ width: 160 }}
            inputProps={{ readOnly }}
          />
        );

      default:
        return (
          <Typography variant="body2" color="text.secondary">
            Unsupported question type: {question.type}
          </Typography>
        );
    }
  };

  return (
    <Box>
      {renderInput()}
    </Box>
  );
};

export default QuestionRenderer;
