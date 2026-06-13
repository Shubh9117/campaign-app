import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Box,
  Typography,
  TextField,
  Button,
  Alert,
  CircularProgress,
} from '@mui/material';
import { ArrowBack, Send } from '@mui/icons-material';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { useForgotPasswordMutation } from '@/api/authApi';
import toast from 'react-hot-toast';

const schema = z.object({
  email: z.string().email('Enter a valid email address'),
});

type FormData = z.infer<typeof schema>;

const ForgotPasswordPage: React.FC = () => {
  const [sent, setSent] = useState(false);
  const [forgotPassword, { isLoading }] = useForgotPasswordMutation();

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<FormData>({
    resolver: zodResolver(schema),
  });

  const onSubmit = async (data: FormData) => {
    try {
      await forgotPassword(data).unwrap();
      setSent(true);
    } catch {
      toast.error('Failed to send reset email. Please try again.');
    }
  };

  if (sent) {
    return (
      <Box>
        <Alert severity="success" sx={{ mb: 3 }}>
          <strong>Email sent!</strong> Check your inbox for the password reset link.
        </Alert>
        <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
          If you don't see the email, check your spam folder or try again.
        </Typography>
        <Link to="/login" style={{ textDecoration: 'none' }}>
          <Button startIcon={<ArrowBack />}>Back to Login</Button>
        </Link>
      </Box>
    );
  }

  return (
    <Box>
      <Typography variant="h5" fontWeight={700} gutterBottom>
        Forgot Password
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
        Enter your email address and we'll send you a link to reset your password.
      </Typography>

      <Box component="form" onSubmit={handleSubmit(onSubmit)} noValidate>
        <TextField
          {...register('email')}
          label="Email Address"
          type="email"
          fullWidth
          autoFocus
          error={!!errors.email}
          helperText={errors.email?.message}
          sx={{ mb: 3 }}
        />

        <Button
          type="submit"
          fullWidth
          variant="contained"
          size="large"
          disabled={isLoading}
          startIcon={isLoading ? <CircularProgress size={18} color="inherit" /> : <Send />}
          sx={{ mb: 2 }}
        >
          {isLoading ? 'Sending...' : 'Send Reset Link'}
        </Button>

        <Link to="/login" style={{ textDecoration: 'none' }}>
          <Button fullWidth startIcon={<ArrowBack />} variant="text">
            Back to Login
          </Button>
        </Link>
      </Box>
    </Box>
  );
};

export default ForgotPasswordPage;
