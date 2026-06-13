import React from 'react';
import { Box, Typography } from '@mui/material';
import { useAuth } from '@/hooks/useAuth';
import { UserRole } from '@/types';
import IQACDashboard from './IQACDashboard';
import HODDashboard from './HODDashboard';
import FacultyDashboard from './FacultyDashboard';
import PageHeader from '@/components/common/PageHeader';

const DashboardPage: React.FC = () => {
  const { role, user } = useAuth();

  const getDashboardComponent = () => {
    switch (role) {
      case UserRole.SUPER_ADMIN:
      case UserRole.INSTITUTION_ADMIN:
      case UserRole.IQAC:
        return <IQACDashboard />;
      case UserRole.HOD:
        return <HODDashboard />;
      case UserRole.FACULTY:
        return <FacultyDashboard />;
      default:
        return <IQACDashboard />;
    }
  };

  const getGreeting = () => {
    const hour = new Date().getHours();
    if (hour < 12) return 'Good morning';
    if (hour < 17) return 'Good afternoon';
    return 'Good evening';
  };

  return (
    <Box>
      <PageHeader
        title={`${getGreeting()}, ${user?.full_name?.split(' ')[0] || 'User'}!`}
        subtitle="Here's an overview of your accreditation feedback activities"
      />
      {getDashboardComponent()}
    </Box>
  );
};

export default DashboardPage;
