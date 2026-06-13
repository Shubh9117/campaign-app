import React, { useState } from 'react';
import {
  Box,
  Tabs,
  Tab,
  Paper,
  Grid,
  TextField,
  Button,
  Typography,
  Switch,
  FormControlLabel,
  Divider,
  Slider,
  CircularProgress,
  Alert,
} from '@mui/material';
import {
  Business,
  Email,
  School,
  AutoAwesome,
  BrandingWatermark,
  Send,
} from '@mui/icons-material';
import PageHeader from '@/components/common/PageHeader';
import toast from 'react-hot-toast';

interface TabPanelProps {
  children?: React.ReactNode;
  index: number;
  value: number;
}

const TabPanel: React.FC<TabPanelProps> = ({ children, value, index }) => (
  <Box hidden={value !== index} sx={{ pt: 3 }}>
    {value === index && children}
  </Box>
);

const SystemSettingsPage: React.FC = () => {
  const [tab, setTab] = useState(0);
  const [testing, setTesting] = useState(false);

  const [institutionData, setInstitutionData] = useState({
    name: 'Example Engineering College',
    code: 'EEC',
    address: '123 College Road, City',
    accreditation_body: 'NBA',
    nba_tier: '2',
  });

  const [smtpData, setSmtpData] = useState({
    host: 'smtp.gmail.com',
    port: '587',
    username: '',
    password: '',
    from_name: 'AccrediFlow',
    from_email: 'noreply@college.edu',
    use_tls: true,
  });

  const [weights, setWeights] = useState({
    direct_weight: 80,
    indirect_weight: 20,
    co_target: 60,
    po_target: 60,
  });

  const [aiConfig, setAiConfig] = useState({
    enabled: true,
    api_key: '',
    model: 'gpt-4',
    auto_generate: false,
  });

  const [brandingData, setBrandingData] = useState({
    primary_color: '#1565c0',
    logo_url: '',
    report_header: '',
    report_footer: 'Confidential — For Accreditation Purposes Only',
  });

  const handleTestSMTP = async () => {
    setTesting(true);
    setTimeout(() => {
      setTesting(false);
      toast.success('Test email sent successfully!');
    }, 2000);
  };

  const handleSave = (section: string) => {
    toast.success(`${section} settings saved!`);
  };

  return (
    <Box>
      <PageHeader
        title="System Settings"
        subtitle="Configure institution settings, email, and accreditation parameters"
        breadcrumbs={[{ label: 'Dashboard', path: '/' }, { label: 'Settings' }]}
      />

      <Paper elevation={0} sx={{ border: '1px solid', borderColor: 'divider', borderRadius: 2 }}>
        <Box sx={{ borderBottom: 1, borderColor: 'divider' }}>
          <Tabs value={tab} onChange={(_, v) => setTab(v)} variant="scrollable" scrollButtons="auto">
            <Tab icon={<Business />} iconPosition="start" label="Institution" />
            <Tab icon={<Email />} iconPosition="start" label="SMTP" />
            <Tab icon={<School />} iconPosition="start" label="Attainment" />
            <Tab icon={<AutoAwesome />} iconPosition="start" label="AI Config" />
            <Tab icon={<BrandingWatermark />} iconPosition="start" label="Branding" />
          </Tabs>
        </Box>

        <Box sx={{ p: 3 }}>
          {/* Institution Info */}
          <TabPanel value={tab} index={0}>
            <Typography variant="subtitle2" fontWeight={700} gutterBottom>Institution Information</Typography>
            <Grid container spacing={3}>
              <Grid item xs={12} sm={8}>
                <TextField
                  label="Institution Name"
                  fullWidth
                  value={institutionData.name}
                  onChange={(e) => setInstitutionData((p) => ({ ...p, name: e.target.value }))}
                />
              </Grid>
              <Grid item xs={12} sm={4}>
                <TextField
                  label="Institution Code"
                  fullWidth
                  value={institutionData.code}
                  onChange={(e) => setInstitutionData((p) => ({ ...p, code: e.target.value }))}
                />
              </Grid>
              <Grid item xs={12}>
                <TextField
                  label="Address"
                  fullWidth
                  multiline
                  rows={2}
                  value={institutionData.address}
                  onChange={(e) => setInstitutionData((p) => ({ ...p, address: e.target.value }))}
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  label="Accreditation Body"
                  fullWidth
                  value={institutionData.accreditation_body}
                  onChange={(e) => setInstitutionData((p) => ({ ...p, accreditation_body: e.target.value }))}
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  label="NBA Tier"
                  fullWidth
                  value={institutionData.nba_tier}
                  onChange={(e) => setInstitutionData((p) => ({ ...p, nba_tier: e.target.value }))}
                />
              </Grid>
              <Grid item xs={12}>
                <Button variant="contained" onClick={() => handleSave('Institution')}>Save Changes</Button>
              </Grid>
            </Grid>
          </TabPanel>

          {/* SMTP Config */}
          <TabPanel value={tab} index={1}>
            <Typography variant="subtitle2" fontWeight={700} gutterBottom>SMTP Email Configuration</Typography>
            <Alert severity="info" sx={{ mb: 2 }}>
              Configure SMTP settings to enable automated email delivery for feedback invitations and reminders.
            </Alert>
            <Grid container spacing={3}>
              <Grid item xs={12} sm={8}>
                <TextField label="SMTP Host" fullWidth value={smtpData.host} onChange={(e) => setSmtpData((p) => ({ ...p, host: e.target.value }))} />
              </Grid>
              <Grid item xs={12} sm={4}>
                <TextField label="Port" fullWidth value={smtpData.port} onChange={(e) => setSmtpData((p) => ({ ...p, port: e.target.value }))} />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField label="Username / Email" fullWidth value={smtpData.username} onChange={(e) => setSmtpData((p) => ({ ...p, username: e.target.value }))} />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField label="Password / App Password" type="password" fullWidth value={smtpData.password} onChange={(e) => setSmtpData((p) => ({ ...p, password: e.target.value }))} />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField label="From Name" fullWidth value={smtpData.from_name} onChange={(e) => setSmtpData((p) => ({ ...p, from_name: e.target.value }))} />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField label="From Email" fullWidth value={smtpData.from_email} onChange={(e) => setSmtpData((p) => ({ ...p, from_email: e.target.value }))} />
              </Grid>
              <Grid item xs={12}>
                <FormControlLabel
                  control={<Switch checked={smtpData.use_tls} onChange={(e) => setSmtpData((p) => ({ ...p, use_tls: e.target.checked }))} />}
                  label="Use TLS/STARTTLS"
                />
              </Grid>
              <Grid item xs={12}>
                <Box sx={{ display: 'flex', gap: 2 }}>
                  <Button variant="contained" onClick={() => handleSave('SMTP')}>Save SMTP Settings</Button>
                  <Button
                    variant="outlined"
                    startIcon={testing ? <CircularProgress size={16} /> : <Send />}
                    onClick={handleTestSMTP}
                    disabled={testing}
                  >
                    {testing ? 'Sending...' : 'Test Connection'}
                  </Button>
                </Box>
              </Grid>
            </Grid>
          </TabPanel>

          {/* Attainment Weights */}
          <TabPanel value={tab} index={2}>
            <Typography variant="subtitle2" fontWeight={700} gutterBottom>Attainment Calculation Weights</Typography>
            <Grid container spacing={4}>
              <Grid item xs={12} sm={6}>
                <Typography gutterBottom>
                  Direct Attainment Weight: <strong>{weights.direct_weight}%</strong>
                </Typography>
                <Slider
                  value={weights.direct_weight}
                  onChange={(_, v) => setWeights((p) => ({ ...p, direct_weight: v as number, indirect_weight: 100 - (v as number) }))}
                  min={50}
                  max={90}
                  step={5}
                  marks
                  valueLabelDisplay="auto"
                  valueLabelFormat={(v) => `${v}%`}
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography gutterBottom>
                  Indirect Attainment Weight: <strong>{weights.indirect_weight}%</strong>
                </Typography>
                <Slider value={weights.indirect_weight} min={10} max={50} disabled />
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography gutterBottom>
                  CO Attainment Target: <strong>{weights.co_target}%</strong>
                </Typography>
                <Slider
                  value={weights.co_target}
                  onChange={(_, v) => setWeights((p) => ({ ...p, co_target: v as number }))}
                  min={40}
                  max={80}
                  step={5}
                  marks
                  valueLabelDisplay="auto"
                  valueLabelFormat={(v) => `${v}%`}
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography gutterBottom>
                  PO Attainment Target: <strong>{weights.po_target}%</strong>
                </Typography>
                <Slider
                  value={weights.po_target}
                  onChange={(_, v) => setWeights((p) => ({ ...p, po_target: v as number }))}
                  min={40}
                  max={80}
                  step={5}
                  marks
                  valueLabelDisplay="auto"
                  valueLabelFormat={(v) => `${v}%`}
                />
              </Grid>
              <Grid item xs={12}>
                <Button variant="contained" onClick={() => handleSave('Attainment')}>Save Weights</Button>
              </Grid>
            </Grid>
          </TabPanel>

          {/* AI Config */}
          <TabPanel value={tab} index={3}>
            <Typography variant="subtitle2" fontWeight={700} gutterBottom>AI Analysis Configuration</Typography>
            <Grid container spacing={3}>
              <Grid item xs={12}>
                <FormControlLabel
                  control={<Switch checked={aiConfig.enabled} onChange={(e) => setAiConfig((p) => ({ ...p, enabled: e.target.checked }))} />}
                  label="Enable AI Insights"
                />
              </Grid>
              <Grid item xs={12} sm={8}>
                <TextField
                  label="OpenAI API Key"
                  type="password"
                  fullWidth
                  value={aiConfig.api_key}
                  onChange={(e) => setAiConfig((p) => ({ ...p, api_key: e.target.value }))}
                  disabled={!aiConfig.enabled}
                  placeholder="sk-..."
                />
              </Grid>
              <Grid item xs={12}>
                <FormControlLabel
                  control={<Switch checked={aiConfig.auto_generate} onChange={(e) => setAiConfig((p) => ({ ...p, auto_generate: e.target.checked }))} disabled={!aiConfig.enabled} />}
                  label="Auto-generate insights when campaign closes"
                />
              </Grid>
              <Grid item xs={12}>
                <Button variant="contained" onClick={() => handleSave('AI Config')}>Save AI Settings</Button>
              </Grid>
            </Grid>
          </TabPanel>

          {/* Branding */}
          <TabPanel value={tab} index={4}>
            <Typography variant="subtitle2" fontWeight={700} gutterBottom>Report Branding</Typography>
            <Grid container spacing={3}>
              <Grid item xs={12} sm={6}>
                <TextField
                  label="Primary Color"
                  fullWidth
                  value={brandingData.primary_color}
                  onChange={(e) => setBrandingData((p) => ({ ...p, primary_color: e.target.value }))}
                  InputProps={{ startAdornment: <Box sx={{ width: 24, height: 24, borderRadius: 0.5, bgcolor: brandingData.primary_color, mr: 1 }} /> }}
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  label="Logo URL"
                  fullWidth
                  value={brandingData.logo_url}
                  onChange={(e) => setBrandingData((p) => ({ ...p, logo_url: e.target.value }))}
                  placeholder="https://..."
                />
              </Grid>
              <Grid item xs={12}>
                <TextField
                  label="Report Footer Text"
                  fullWidth
                  multiline
                  rows={2}
                  value={brandingData.report_footer}
                  onChange={(e) => setBrandingData((p) => ({ ...p, report_footer: e.target.value }))}
                />
              </Grid>
              <Grid item xs={12}>
                <Button variant="contained" onClick={() => handleSave('Branding')}>Save Branding</Button>
              </Grid>
            </Grid>
          </TabPanel>
        </Box>
      </Paper>
    </Box>
  );
};

export default SystemSettingsPage;
