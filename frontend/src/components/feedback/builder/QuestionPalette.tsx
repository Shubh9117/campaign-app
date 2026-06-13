import React from 'react';
import {
  Box,
  Typography,
  Paper,
  Tooltip,
  Divider,
} from '@mui/material';
import {
  Star,
  LinearScale,
  RadioButtonChecked,
  CheckBox,
  TextFields,
  Notes,
  ToggleOn,
  GridOn,
  ArrowDropDownCircle,
  FormatListNumbered,
  CalendarToday,
  Numbers,
} from '@mui/icons-material';
import { QuestionType } from '@/types';
import { QUESTION_TYPE_LABELS } from '@/utils/constants';

interface PaletteItem {
  type: QuestionType;
  icon: React.ReactNode;
  color: string;
}

const paletteItems: PaletteItem[] = [
  { type: QuestionType.RATING_SCALE, icon: <Star />, color: '#f57c00' },
  { type: QuestionType.LIKERT, icon: <LinearScale />, color: '#1565c0' },
  { type: QuestionType.MCQ_SINGLE, icon: <RadioButtonChecked />, color: '#2e7d32' },
  { type: QuestionType.MCQ_MULTIPLE, icon: <CheckBox />, color: '#6a1b9a' },
  { type: QuestionType.TEXT_SHORT, icon: <TextFields />, color: '#0277bd' },
  { type: QuestionType.TEXT_LONG, icon: <Notes />, color: '#00838f' },
  { type: QuestionType.YES_NO, icon: <ToggleOn />, color: '#c62828' },
  { type: QuestionType.MATRIX_RATING, icon: <GridOn />, color: '#4a148c' },
  { type: QuestionType.DROPDOWN, icon: <ArrowDropDownCircle />, color: '#1b5e20' },
  { type: QuestionType.RANKING, icon: <FormatListNumbered />, color: '#e65100' },
  { type: QuestionType.DATE, icon: <CalendarToday />, color: '#37474f' },
  { type: QuestionType.NUMBER, icon: <Numbers />, color: '#880e4f' },
];

interface QuestionPaletteProps {
  onDragStart: (type: QuestionType) => void;
  onAddQuestion: (type: QuestionType) => void;
}

export const QuestionPalette: React.FC<QuestionPaletteProps> = ({
  onDragStart,
  onAddQuestion,
}) => {
  return (
    <Paper
      elevation={0}
      sx={{
        border: '1px solid',
        borderColor: 'divider',
        borderRadius: 2,
        p: 2,
        height: '100%',
      }}
    >
      <Typography variant="subtitle2" fontWeight={700} gutterBottom color="text.secondary">
        QUESTION TYPES
      </Typography>
      <Divider sx={{ mb: 1.5 }} />
      <Box sx={{ display: 'flex', flexDirection: 'column', gap: 0.75 }}>
        {paletteItems.map((item) => (
          <Tooltip
            key={item.type}
            title={`Drag to add ${QUESTION_TYPE_LABELS[item.type]}`}
            placement="right"
          >
            <Box
              draggable
              onDragStart={() => onDragStart(item.type)}
              onClick={() => onAddQuestion(item.type)}
              sx={{
                display: 'flex',
                alignItems: 'center',
                gap: 1.5,
                p: 1,
                borderRadius: 1.5,
                cursor: 'grab',
                border: '1px solid transparent',
                transition: 'all 0.15s',
                '&:hover': {
                  bgcolor: 'action.hover',
                  border: '1px solid',
                  borderColor: 'divider',
                  cursor: 'grab',
                },
                '&:active': { cursor: 'grabbing' },
              }}
            >
              <Box
                sx={{
                  width: 32,
                  height: 32,
                  borderRadius: 1,
                  bgcolor: `${item.color}20`,
                  color: item.color,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  flexShrink: 0,
                }}
              >
                {React.cloneElement(item.icon as React.ReactElement, { fontSize: 'small' })}
              </Box>
              <Typography variant="body2" fontWeight={500} sx={{ fontSize: '0.8125rem' }}>
                {QUESTION_TYPE_LABELS[item.type]}
              </Typography>
            </Box>
          </Tooltip>
        ))}
      </Box>
    </Paper>
  );
};

export default QuestionPalette;
