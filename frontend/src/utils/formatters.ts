import { CampaignStatus } from '@/types';
import dayjs from 'dayjs';
import relativeTime from 'dayjs/plugin/relativeTime';

dayjs.extend(relativeTime);

export const formatDate = (date: string | Date, format = 'DD MMM YYYY'): string => {
  return dayjs(date).format(format);
};

export const formatDateTime = (date: string | Date): string => {
  return dayjs(date).format('DD MMM YYYY, HH:mm');
};

export const formatRelativeTime = (date: string | Date): string => {
  return dayjs(date).fromNow();
};

export const formatPercent = (value: number, decimals = 1): string => {
  return `${value.toFixed(decimals)}%`;
};

export const formatNumber = (value: number): string => {
  return new Intl.NumberFormat('en-IN').format(value);
};

export const getStatusColor = (status: CampaignStatus): string => {
  const colors: Record<CampaignStatus, string> = {
    [CampaignStatus.DRAFT]: '#64748b',
    [CampaignStatus.SCHEDULED]: '#0277bd',
    [CampaignStatus.ACTIVE]: '#2e7d32',
    [CampaignStatus.PAUSED]: '#e65100',
    [CampaignStatus.CLOSED]: '#c62828',
    [CampaignStatus.ARCHIVED]: '#78909c',
  };
  return colors[status] || '#64748b';
};

export const getStatusBgColor = (status: CampaignStatus): string => {
  const colors: Record<CampaignStatus, string> = {
    [CampaignStatus.DRAFT]: '#f1f5f9',
    [CampaignStatus.SCHEDULED]: '#e1f0f8',
    [CampaignStatus.ACTIVE]: '#e8f5e9',
    [CampaignStatus.PAUSED]: '#fff3e0',
    [CampaignStatus.CLOSED]: '#ffebee',
    [CampaignStatus.ARCHIVED]: '#eceff1',
  };
  return colors[status] || '#f1f5f9';
};

export const getAttainmentColor = (value: number, target: number): string => {
  const ratio = value / target;
  if (ratio >= 1.0) return '#2e7d32'; // green - attained
  if (ratio >= 0.8) return '#f57c00'; // amber - close
  return '#c62828'; // red - not attained
};

export const getAttainmentBgColor = (value: number, target: number): string => {
  const ratio = value / target;
  if (ratio >= 1.0) return '#e8f5e9';
  if (ratio >= 0.8) return '#fff8e1';
  return '#ffebee';
};

export const getCellHeatmapColor = (strength: 0 | 1 | 2 | 3): string => {
  const colors = {
    0: '#ffffff',
    1: '#bbdefb',
    2: '#42a5f5',
    3: '#1565c0',
  };
  return colors[strength];
};

export const formatFileSize = (bytes: number): string => {
  if (bytes === 0) return '0 B';
  const sizes = ['B', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(1024));
  return `${(bytes / Math.pow(1024, i)).toFixed(1)} ${sizes[i]}`;
};

export const truncateText = (text: string, maxLength: number): string => {
  if (text.length <= maxLength) return text;
  return `${text.substring(0, maxLength)}...`;
};

export const getInitials = (name: string): string => {
  return name
    .split(' ')
    .map((n) => n[0])
    .join('')
    .toUpperCase()
    .slice(0, 2);
};

export const estimateCompletionTime = (questionCount: number): string => {
  const minutesPerQuestion = 0.5;
  const totalMinutes = Math.ceil(questionCount * minutesPerQuestion);
  if (totalMinutes < 1) return '< 1 min';
  return `~${totalMinutes} min`;
};
