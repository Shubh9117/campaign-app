import React, { useState } from 'react';
import {
  Box,
  Typography,
  Paper,
  IconButton,
  Tooltip,
  Divider,
  Chip,
  alpha,
  Button,
} from '@mui/material';
import {
  DragHandle,
  Delete,
  Add,
  Edit,
  ExpandLess,
  ExpandMore,
} from '@mui/icons-material';
import { Section, Question, QuestionType } from '@/types';
import { QUESTION_TYPE_LABELS } from '@/utils/constants';

interface FormBuilderCanvasProps {
  sections: Section[];
  selectedQuestionId: string | null;
  onSelectQuestion: (questionId: string, sectionId: string) => void;
  onAddQuestion: (sectionId: string, type: QuestionType) => void;
  onDeleteQuestion: (sectionId: string, questionId: string) => void;
  onDeleteSection: (sectionId: string) => void;
  onUpdateSectionTitle: (sectionId: string, title: string) => void;
  onDrop: (sectionId: string, type: QuestionType) => void;
  dragType: QuestionType | null;
}

export const FormBuilderCanvas: React.FC<FormBuilderCanvasProps> = ({
  sections,
  selectedQuestionId,
  onSelectQuestion,
  onAddQuestion,
  onDeleteQuestion,
  onDeleteSection,
  onUpdateSectionTitle,
  onDrop,
  dragType,
}) => {
  const [dragOverSection, setDragOverSection] = useState<string | null>(null);
  const [collapsedSections, setCollapsedSections] = useState<string[]>([]);
  const [editingSection, setEditingSection] = useState<string | null>(null);

  const toggleSection = (sectionId: string) => {
    setCollapsedSections((prev) =>
      prev.includes(sectionId) ? prev.filter((s) => s !== sectionId) : [...prev, sectionId]
    );
  };

  const handleDragOver = (e: React.DragEvent, sectionId: string) => {
    e.preventDefault();
    setDragOverSection(sectionId);
  };

  const handleDrop = (e: React.DragEvent, sectionId: string) => {
    e.preventDefault();
    setDragOverSection(null);
    if (dragType) {
      onDrop(sectionId, dragType);
    }
  };

  if (sections.length === 0) {
    return (
      <Box
        sx={{
          flex: 1,
          border: '2px dashed',
          borderColor: 'divider',
          borderRadius: 2,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          p: 4,
          color: 'text.secondary',
          minHeight: 400,
        }}
      >
        <Typography variant="h6" gutterBottom>No sections yet</Typography>
        <Typography variant="body2">Click "Add Section" to get started</Typography>
      </Box>
    );
  }

  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
      {sections
        .sort((a, b) => a.order - b.order)
        .map((section, sectionIndex) => {
          const isCollapsed = collapsedSections.includes(section.section_id);
          const isDragOver = dragOverSection === section.section_id;

          return (
            <Paper
              key={section.section_id}
              elevation={0}
              onDragOver={(e) => handleDragOver(e, section.section_id)}
              onDragLeave={() => setDragOverSection(null)}
              onDrop={(e) => handleDrop(e, section.section_id)}
              sx={{
                border: '1px solid',
                borderColor: isDragOver ? 'primary.main' : 'divider',
                borderRadius: 2,
                overflow: 'hidden',
                bgcolor: isDragOver ? alpha('#1565c0', 0.04) : 'background.paper',
                transition: 'all 0.2s',
              }}
            >
              {/* Section Header */}
              <Box
                sx={{
                  display: 'flex',
                  alignItems: 'center',
                  p: 1.5,
                  bgcolor: '#f8fafc',
                  borderBottom: '1px solid',
                  borderColor: 'divider',
                  gap: 1,
                }}
              >
                <DragHandle sx={{ color: 'action.disabled', cursor: 'grab' }} />
                <Box sx={{ flexGrow: 1 }}>
                  {editingSection === section.section_id ? (
                    <input
                      autoFocus
                      defaultValue={section.title}
                      onBlur={(e) => {
                        onUpdateSectionTitle(section.section_id, e.target.value);
                        setEditingSection(null);
                      }}
                      onKeyPress={(e) => {
                        if (e.key === 'Enter') {
                          onUpdateSectionTitle(section.section_id, (e.target as HTMLInputElement).value);
                          setEditingSection(null);
                        }
                      }}
                      style={{
                        border: 'none',
                        outline: '1px solid #1565c0',
                        borderRadius: 4,
                        padding: '2px 6px',
                        fontSize: '0.9375rem',
                        fontWeight: 600,
                        width: '100%',
                      }}
                    />
                  ) : (
                    <Typography variant="subtitle1" fontWeight={700}>
                      {sectionIndex + 1}. {section.title}
                    </Typography>
                  )}
                </Box>
                <Chip
                  label={`${section.questions.length} Q`}
                  size="small"
                  color="primary"
                  variant="outlined"
                />
                <Tooltip title="Edit title">
                  <IconButton size="small" onClick={() => setEditingSection(section.section_id)}>
                    <Edit fontSize="small" />
                  </IconButton>
                </Tooltip>
                <Tooltip title="Delete section">
                  <IconButton size="small" color="error" onClick={() => onDeleteSection(section.section_id)}>
                    <Delete fontSize="small" />
                  </IconButton>
                </Tooltip>
                <IconButton size="small" onClick={() => toggleSection(section.section_id)}>
                  {isCollapsed ? <ExpandMore /> : <ExpandLess />}
                </IconButton>
              </Box>

              {!isCollapsed && (
                <Box sx={{ p: 2 }}>
                  {/* Drop Zone hint */}
                  {isDragOver && (
                    <Box
                      sx={{
                        border: '2px dashed',
                        borderColor: 'primary.main',
                        borderRadius: 1,
                        p: 2,
                        textAlign: 'center',
                        bgcolor: alpha('#1565c0', 0.06),
                        mb: 2,
                      }}
                    >
                      <Typography variant="body2" color="primary.main" fontWeight={600}>
                        Drop here to add question
                      </Typography>
                    </Box>
                  )}

                  {section.questions.length === 0 ? (
                    <Box
                      sx={{
                        border: '2px dashed',
                        borderColor: 'divider',
                        borderRadius: 1,
                        p: 3,
                        textAlign: 'center',
                        color: 'text.secondary',
                      }}
                    >
                      <Typography variant="body2">
                        Drag question types here or click below
                      </Typography>
                    </Box>
                  ) : (
                    <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1, mb: 1.5 }}>
                      {section.questions
                        .sort((a, b) => a.order - b.order)
                        .map((question, qIndex) => {
                          const isSelected = selectedQuestionId === question.question_id;
                          return (
                            <Box
                              key={question.question_id}
                              onClick={() => onSelectQuestion(question.question_id, section.section_id)}
                              sx={{
                                display: 'flex',
                                alignItems: 'flex-start',
                                gap: 1,
                                p: 1.5,
                                borderRadius: 1.5,
                                border: '1px solid',
                                borderColor: isSelected ? 'primary.main' : 'divider',
                                cursor: 'pointer',
                                bgcolor: isSelected ? alpha('#1565c0', 0.06) : 'background.paper',
                                transition: 'all 0.15s',
                                '&:hover': {
                                  borderColor: 'primary.main',
                                  bgcolor: alpha('#1565c0', 0.04),
                                },
                              }}
                            >
                              <DragHandle sx={{ color: 'action.disabled', cursor: 'grab', mt: 0.25 }} />
                              <Box sx={{ flexGrow: 1 }}>
                                <Box sx={{ display: 'flex', gap: 1, mb: 0.25, alignItems: 'center' }}>
                                  <Typography variant="caption" color="text.secondary">
                                    Q{qIndex + 1}
                                  </Typography>
                                  <Chip
                                    label={QUESTION_TYPE_LABELS[question.type]}
                                    size="small"
                                    sx={{ fontSize: '0.65rem', height: 18 }}
                                  />
                                  {question.is_required && (
                                    <Typography component="span" variant="caption" color="error.main">*</Typography>
                                  )}
                                  {question.is_co_mapped && question.co_id && (
                                    <Chip
                                      label={question.co_id}
                                      size="small"
                                      color="primary"
                                      variant="outlined"
                                      sx={{ fontSize: '0.6rem', height: 16 }}
                                    />
                                  )}
                                </Box>
                                <Typography variant="body2" fontWeight={500}>
                                  {question.text || <em>Untitled question</em>}
                                </Typography>
                              </Box>
                              <Tooltip title="Delete">
                                <IconButton
                                  size="small"
                                  color="error"
                                  onClick={(e) => {
                                    e.stopPropagation();
                                    onDeleteQuestion(section.section_id, question.question_id);
                                  }}
                                >
                                  <Delete fontSize="small" />
                                </IconButton>
                              </Tooltip>
                            </Box>
                          );
                        })}
                    </Box>
                  )}

                  <Button
                    size="small"
                    startIcon={<Add />}
                    onClick={() => onAddQuestion(section.section_id, QuestionType.TEXT_SHORT)}
                    sx={{ fontSize: '0.8125rem' }}
                  >
                    Add Question
                  </Button>
                </Box>
              )}
            </Paper>
          );
        })}
    </Box>
  );
};

export default FormBuilderCanvas;
