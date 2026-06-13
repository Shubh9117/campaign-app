import React, { useState } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
  LinearProgress,
  Alert,
  Divider,
  Chip,
} from '@mui/material';
import { ArrowBack, ArrowForward, Send } from '@mui/icons-material';
import { Section, FeedbackAnswer } from '@/types';
import QuestionRenderer from './QuestionRenderer';

interface FormRendererProps {
  sections: Section[];
  onSubmit: (answers: FeedbackAnswer[]) => void;
  isSubmitting?: boolean;
  readOnly?: boolean;
  campaignTitle?: string;
}

export const FormRenderer: React.FC<FormRendererProps> = ({
  sections,
  onSubmit,
  isSubmitting = false,
  readOnly = false,
  campaignTitle,
}) => {
  const [currentSectionIndex, setCurrentSectionIndex] = useState(0);
  const [answers, setAnswers] = useState<Record<string, FeedbackAnswer['value']>>({});
  const [validationErrors, setValidationErrors] = useState<string[]>([]);

  const currentSection = sections[currentSectionIndex];
  const totalSections = sections.length;
  const progress = ((currentSectionIndex + 1) / totalSections) * 100;
  const isLastSection = currentSectionIndex === totalSections - 1;

  const handleAnswerChange = (questionId: string, value: FeedbackAnswer['value']) => {
    setAnswers((prev) => ({ ...prev, [questionId]: value }));
    setValidationErrors((prev) => prev.filter((e) => !e.includes(questionId)));
  };

  const validateSection = (): boolean => {
    const errors: string[] = [];
    currentSection.questions.forEach((q) => {
      if (q.is_required) {
        const val = answers[q.question_id];
        if (
          val === undefined ||
          val === null ||
          val === '' ||
          (Array.isArray(val) && val.length === 0)
        ) {
          errors.push(`Question "${q.text.slice(0, 40)}..." is required`);
        }
      }
    });
    setValidationErrors(errors);
    return errors.length === 0;
  };

  const handleNext = () => {
    if (!readOnly && !validateSection()) return;
    setValidationErrors([]);
    setCurrentSectionIndex((prev) => Math.min(prev + 1, totalSections - 1));
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handlePrev = () => {
    setValidationErrors([]);
    setCurrentSectionIndex((prev) => Math.max(prev - 1, 0));
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleSubmit = () => {
    if (!readOnly && !validateSection()) return;
    const formAnswers: FeedbackAnswer[] = Object.entries(answers).map(([question_id, value]) => ({
      question_id,
      value,
    }));
    onSubmit(formAnswers);
  };

  if (!currentSection) {
    return <Alert severity="error">No sections in this form</Alert>;
  }

  return (
    <Box>
      {campaignTitle && (
        <Typography variant="h5" fontWeight={700} gutterBottom>
          {campaignTitle}
        </Typography>
      )}

      {/* Progress */}
      <Box sx={{ mb: 3 }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 0.5 }}>
          <Typography variant="body2" color="text.secondary">
            Section {currentSectionIndex + 1} of {totalSections}
          </Typography>
          <Typography variant="body2" color="text.secondary">
            {Math.round(progress)}% complete
          </Typography>
        </Box>
        <LinearProgress variant="determinate" value={progress} sx={{ height: 8, borderRadius: 4 }} />
      </Box>

      {/* Section */}
      <Card>
        <CardContent sx={{ p: 3 }}>
          <Box sx={{ mb: 3 }}>
            <Typography variant="h6" fontWeight={700}>{currentSection.title}</Typography>
            {currentSection.description && (
              <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
                {currentSection.description}
              </Typography>
            )}
          </Box>
          <Divider sx={{ mb: 3 }} />

          {validationErrors.length > 0 && (
            <Alert severity="error" sx={{ mb: 2 }}>
              <strong>Please answer all required questions:</strong>
              <Box component="ul" sx={{ pl: 2, mb: 0 }}>
                {validationErrors.map((err, i) => (
                  <Typography key={i} component="li" variant="body2">{err}</Typography>
                ))}
              </Box>
            </Alert>
          )}

          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
            {currentSection.questions
              .sort((a, b) => a.order - b.order)
              .map((question, qIndex) => (
                <Box key={question.question_id}>
                  <Box sx={{ display: 'flex', gap: 1, mb: 1.5, alignItems: 'flex-start' }}>
                    <Typography
                      variant="body1"
                      fontWeight={500}
                      sx={{ flexGrow: 1 }}
                    >
                      <Box component="span" sx={{ color: 'text.secondary', mr: 1, fontSize: '0.875rem' }}>
                        {qIndex + 1}.
                      </Box>
                      {question.text}
                      {question.is_required && (
                        <Box component="span" sx={{ color: 'error.main', ml: 0.5 }}>*</Box>
                      )}
                    </Typography>
                    <Box sx={{ display: 'flex', gap: 0.5, flexShrink: 0 }}>
                      {question.is_co_mapped && question.co_id && (
                        <Chip label={`CO: ${question.co_id}`} size="small" color="primary" variant="outlined" sx={{ fontSize: '0.65rem' }} />
                      )}
                      {question.is_po_mapped && question.po_id && (
                        <Chip label={`PO: ${question.po_id}`} size="small" color="secondary" variant="outlined" sx={{ fontSize: '0.65rem' }} />
                      )}
                    </Box>
                  </Box>
                  {question.description && (
                    <Typography variant="caption" color="text.secondary" sx={{ mb: 1, display: 'block' }}>
                      {question.description}
                    </Typography>
                  )}
                  <Box sx={{ pl: 2 }}>
                    <QuestionRenderer
                      question={question}
                      value={answers[question.question_id]}
                      onChange={(val) => handleAnswerChange(question.question_id, val)}
                      readOnly={readOnly}
                    />
                  </Box>
                </Box>
              ))}
          </Box>
        </CardContent>
      </Card>

      {/* Navigation */}
      <Box sx={{ display: 'flex', justifyContent: 'space-between', mt: 3 }}>
        <Button
          variant="outlined"
          startIcon={<ArrowBack />}
          onClick={handlePrev}
          disabled={currentSectionIndex === 0}
        >
          Previous
        </Button>

        {isLastSection ? (
          <Button
            variant="contained"
            color="success"
            endIcon={isSubmitting ? undefined : <Send />}
            onClick={handleSubmit}
            disabled={isSubmitting || readOnly}
          >
            {isSubmitting ? 'Submitting...' : 'Submit Feedback'}
          </Button>
        ) : (
          <Button
            variant="contained"
            endIcon={<ArrowForward />}
            onClick={handleNext}
          >
            Next Section
          </Button>
        )}
      </Box>
    </Box>
  );
};

export default FormRenderer;
