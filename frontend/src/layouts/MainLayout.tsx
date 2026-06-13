import React, { useState } from 'react';
import { Outlet, useNavigate, useLocation, Link } from 'react-router-dom';
import {
  Box,
  AppBar,
  Toolbar,
  IconButton,
  Typography,
  Drawer,
  List,
  ListItem,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  Divider,
  Avatar,
  Menu,
  MenuItem,
  Chip,
  Collapse,
  Tooltip,
  Badge,
  useTheme,
  useMediaQuery,
  alpha,
} from '@mui/material';
import {
  Menu as MenuIcon,
  Dashboard,
  Campaign,
  School,
  EmojiEvents,
  People,
  Business,
  FamilyRestroom,
  Person,
  Group,
  Star,
  MenuBook,
  Event,
  Apartment,
  LocalLibrary,
  Computer,
  Work,
  SupervisorAccount,
  Assignment,
  BarChart,
  Assessment,
  Description,
  Settings,
  ExpandLess,
  ExpandMore,
  Notifications,
  Logout,
  AccountCircle,
  Build,
  ChevronLeft,
  TrendingUp,
  BubbleChart,
} from '@mui/icons-material';
import { useAuth } from '@/hooks/useAuth';
import { useAppDispatch, useAppSelector } from '@/store/hooks';
import { toggleSidebar } from '@/store/uiSlice';
import { ROLE_LABELS, SIDEBAR_WIDTH } from '@/utils/constants';
import { getInitials } from '@/utils/formatters';

interface NavItem {
  label: string;
  path?: string;
  icon: React.ReactNode;
  children?: NavItem[];
}

const feedbackSubItems: NavItem[] = [
  { label: 'CO Feedback', path: '/co-feedback', icon: <School fontSize="small" /> },
  { label: 'Program Exit', path: '/po-feedback', icon: <EmojiEvents fontSize="small" /> },
  { label: 'Alumni', path: '/alumni-feedback', icon: <People fontSize="small" /> },
  { label: 'Employer/Recruiter', path: '/employer-feedback', icon: <Business fontSize="small" /> },
  { label: 'Parent', path: '/parent-feedback', icon: <FamilyRestroom fontSize="small" /> },
  { label: 'Faculty Self', path: '/faculty-self-feedback', icon: <Person fontSize="small" /> },
  { label: 'Peer Review', path: '/peer-review', icon: <Group fontSize="small" /> },
  { label: 'Curriculum Review', path: '/curriculum-feedback', icon: <MenuBook fontSize="small" /> },
  { label: 'Exit Survey', path: '/exit-survey', icon: <EmojiEvents fontSize="small" /> },
  { label: 'Event', path: '/event-feedback', icon: <Event fontSize="small" /> },
  { label: 'Infrastructure', path: '/infrastructure-feedback', icon: <Apartment fontSize="small" /> },
  { label: 'Library', path: '/library-feedback', icon: <LocalLibrary fontSize="small" /> },
  { label: 'ICT Facilities', path: '/ict-feedback', icon: <Computer fontSize="small" /> },
  { label: 'Placement', path: '/placement-feedback', icon: <Work fontSize="small" /> },
  { label: 'Mentoring', path: '/mentoring-feedback', icon: <SupervisorAccount fontSize="small" /> },
  { label: 'Internship', path: '/internship-feedback', icon: <Assignment fontSize="small" /> },
];

const analyticsSubItems: NavItem[] = [
  { label: 'Overview', path: '/analytics', icon: <BarChart fontSize="small" /> },
  { label: 'CO Attainment', path: '/analytics/co-attainment', icon: <School fontSize="small" /> },
  { label: 'PO Attainment', path: '/analytics/po-attainment', icon: <EmojiEvents fontSize="small" /> },
  { label: 'Trend Analysis', path: '/analytics/trends', icon: <TrendingUp fontSize="small" /> },
  { label: 'Gap Analysis', path: '/analytics/gap-analysis', icon: <Assessment fontSize="small" /> },
];

const reportsSubItems: NavItem[] = [
  { label: 'NBA SAR', path: '/reports', icon: <Description fontSize="small" /> },
  { label: 'NAAC SSR', path: '/reports/naac', icon: <Description fontSize="small" /> },
  { label: 'Report History', path: '/reports/history', icon: <Assessment fontSize="small" /> },
];

const navItems: NavItem[] = [
  { label: 'Dashboard', path: '/', icon: <Dashboard /> },
  { label: 'Campaigns', path: '/campaigns', icon: <Campaign /> },
  {
    label: 'Feedback',
    icon: <Star />,
    children: feedbackSubItems,
  },
  { label: 'Custom Builder', path: '/custom-builder', icon: <Build /> },
  {
    label: 'Analytics',
    icon: <BarChart />,
    children: analyticsSubItems,
  },
  {
    label: 'Reports',
    icon: <Description />,
    children: reportsSubItems,
  },
  { label: 'Settings', path: '/settings', icon: <Settings /> },
];

export const MainLayout: React.FC = () => {
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('md'));
  const { user, role, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const dispatch = useAppDispatch();
  const sidebarOpen = useAppSelector((state) => state.ui.sidebarOpen);

  const [anchorEl, setAnchorEl] = useState<null | HTMLElement>(null);
  const [notifAnchor, setNotifAnchor] = useState<null | HTMLElement>(null);
  const [expandedItems, setExpandedItems] = useState<string[]>(['Feedback', 'Analytics']);
  const [mobileOpen, setMobileOpen] = useState(false);

  const handleProfileMenuOpen = (event: React.MouseEvent<HTMLElement>) => {
    setAnchorEl(event.currentTarget);
  };

  const handleMenuClose = () => {
    setAnchorEl(null);
  };

  const handleToggleExpand = (label: string) => {
    setExpandedItems((prev) =>
      prev.includes(label) ? prev.filter((l) => l !== label) : [...prev, label]
    );
  };

  const isActive = (path: string) => {
    if (path === '/') return location.pathname === '/';
    return location.pathname.startsWith(path);
  };

  const drawerContent = (
    <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
      <Box
        sx={{
          display: 'flex',
          alignItems: 'center',
          p: 2,
          minHeight: 64,
          backgroundColor: theme.palette.primary.main,
          color: 'white',
        }}
      >
        <BubbleChart sx={{ mr: 1, fontSize: 28 }} />
        {sidebarOpen && (
          <Typography variant="h6" fontWeight={700} sx={{ flexGrow: 1 }}>
            AccrediFlow
          </Typography>
        )}
        {!isMobile && (
          <IconButton
            size="small"
            onClick={() => dispatch(toggleSidebar())}
            sx={{ color: 'white', ml: 'auto' }}
          >
            <ChevronLeft fontSize="small" />
          </IconButton>
        )}
      </Box>
      <Divider />
      <Box sx={{ flexGrow: 1, overflowY: 'auto', py: 1 }}>
        <List dense disablePadding>
          {navItems.map((item) => (
            <React.Fragment key={item.label}>
              {item.children ? (
                <>
                  <Tooltip title={!sidebarOpen ? item.label : ''} placement="right">
                    <ListItem disablePadding sx={{ px: 0 }}>
                      <ListItemButton
                        onClick={() => handleToggleExpand(item.label)}
                        sx={{ mx: 1, borderRadius: 2 }}
                      >
                        <ListItemIcon sx={{ minWidth: 36 }}>{item.icon}</ListItemIcon>
                        {sidebarOpen && (
                          <>
                            <ListItemText
                              primary={item.label}
                              primaryTypographyProps={{ fontWeight: 500, fontSize: '0.875rem' }}
                            />
                            {expandedItems.includes(item.label) ? (
                              <ExpandLess fontSize="small" />
                            ) : (
                              <ExpandMore fontSize="small" />
                            )}
                          </>
                        )}
                      </ListItemButton>
                    </ListItem>
                  </Tooltip>
                  {sidebarOpen && (
                    <Collapse in={expandedItems.includes(item.label)} timeout="auto">
                      <List dense disablePadding>
                        {item.children.map((child) => (
                          <ListItem key={child.label} disablePadding sx={{ pl: 3 }}>
                            <ListItemButton
                              selected={!!child.path && isActive(child.path)}
                              onClick={() => {
                                if (child.path) navigate(child.path);
                                if (isMobile) setMobileOpen(false);
                              }}
                              sx={{ mx: 1, borderRadius: 2 }}
                            >
                              <ListItemIcon sx={{ minWidth: 32 }}>{child.icon}</ListItemIcon>
                              <ListItemText
                                primary={child.label}
                                primaryTypographyProps={{ fontSize: '0.8125rem' }}
                              />
                            </ListItemButton>
                          </ListItem>
                        ))}
                      </List>
                    </Collapse>
                  )}
                </>
              ) : (
                <Tooltip title={!sidebarOpen ? item.label : ''} placement="right">
                  <ListItem disablePadding>
                    <ListItemButton
                      selected={!!item.path && isActive(item.path)}
                      onClick={() => {
                        if (item.path) navigate(item.path);
                        if (isMobile) setMobileOpen(false);
                      }}
                      sx={{ mx: 1, borderRadius: 2 }}
                    >
                      <ListItemIcon sx={{ minWidth: 36 }}>{item.icon}</ListItemIcon>
                      {sidebarOpen && (
                        <ListItemText
                          primary={item.label}
                          primaryTypographyProps={{ fontWeight: 500, fontSize: '0.875rem' }}
                        />
                      )}
                    </ListItemButton>
                  </ListItem>
                </Tooltip>
              )}
            </React.Fragment>
          ))}
        </List>
      </Box>
      {sidebarOpen && user && (
        <Box sx={{ p: 2, borderTop: '1px solid', borderColor: 'divider' }}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <Avatar sx={{ width: 36, height: 36, bgcolor: theme.palette.primary.main, fontSize: '0.875rem' }}>
              {getInitials(user.full_name)}
            </Avatar>
            <Box sx={{ flexGrow: 1, overflow: 'hidden' }}>
              <Typography variant="body2" fontWeight={600} noWrap>
                {user.full_name}
              </Typography>
              <Typography variant="caption" color="text.secondary" noWrap>
                {role ? ROLE_LABELS[role] : ''}
              </Typography>
            </Box>
          </Box>
        </Box>
      )}
    </Box>
  );

  return (
    <Box sx={{ display: 'flex', minHeight: '100vh', bgcolor: 'background.default' }}>
      <AppBar
        position="fixed"
        sx={{
          zIndex: theme.zIndex.drawer + 1,
          backgroundColor: theme.palette.primary.dark,
          width: { md: `calc(100% - ${sidebarOpen ? SIDEBAR_WIDTH : 64}px)` },
          ml: { md: `${sidebarOpen ? SIDEBAR_WIDTH : 64}px` },
          transition: theme.transitions.create(['width', 'margin'], {
            easing: theme.transitions.easing.sharp,
            duration: theme.transitions.duration.leavingScreen,
          }),
        }}
      >
        <Toolbar>
          <IconButton
            color="inherit"
            edge="start"
            onClick={() => (isMobile ? setMobileOpen(!mobileOpen) : dispatch(toggleSidebar()))}
            sx={{ mr: 2 }}
          >
            <MenuIcon />
          </IconButton>
          <Box sx={{ flexGrow: 1 }} />
          <IconButton
            color="inherit"
            onClick={(e) => setNotifAnchor(e.currentTarget)}
            sx={{ mr: 1 }}
          >
            <Badge badgeContent={3} color="error">
              <Notifications />
            </Badge>
          </IconButton>
          <Tooltip title={user?.full_name || 'Profile'}>
            <IconButton onClick={handleProfileMenuOpen} color="inherit">
              <Avatar sx={{ width: 32, height: 32, bgcolor: alpha('#fff', 0.2), fontSize: '0.875rem' }}>
                {user ? getInitials(user.full_name) : <AccountCircle />}
              </Avatar>
            </IconButton>
          </Tooltip>
        </Toolbar>
      </AppBar>

      {/* Desktop Drawer */}
      <Drawer
        variant="permanent"
        sx={{
          display: { xs: 'none', md: 'block' },
          width: sidebarOpen ? SIDEBAR_WIDTH : 64,
          flexShrink: 0,
          '& .MuiDrawer-paper': {
            width: sidebarOpen ? SIDEBAR_WIDTH : 64,
            overflowX: 'hidden',
            transition: theme.transitions.create('width', {
              easing: theme.transitions.easing.sharp,
              duration: theme.transitions.duration.enteringScreen,
            }),
          },
        }}
        open
      >
        {drawerContent}
      </Drawer>

      {/* Mobile Drawer */}
      <Drawer
        variant="temporary"
        open={mobileOpen}
        onClose={() => setMobileOpen(false)}
        sx={{
          display: { xs: 'block', md: 'none' },
          '& .MuiDrawer-paper': { width: SIDEBAR_WIDTH },
        }}
      >
        {drawerContent}
      </Drawer>

      {/* Main Content */}
      <Box
        component="main"
        sx={{
          flexGrow: 1,
          p: 3,
          mt: '64px',
          minHeight: 'calc(100vh - 64px)',
          maxWidth: '100%',
          overflow: 'hidden',
        }}
      >
        <Outlet />
      </Box>

      {/* Profile Menu */}
      <Menu anchorEl={anchorEl} open={Boolean(anchorEl)} onClose={handleMenuClose}>
        {user && (
          <MenuItem disabled>
            <Box>
              <Typography variant="subtitle2">{user.full_name}</Typography>
              <Typography variant="caption" color="text.secondary">
                {user.email}
              </Typography>
              {role && (
                <Chip
                  label={ROLE_LABELS[role]}
                  size="small"
                  color="primary"
                  sx={{ mt: 0.5, display: 'block' }}
                />
              )}
            </Box>
          </MenuItem>
        )}
        <Divider />
        <MenuItem
          onClick={() => {
            handleMenuClose();
            navigate('/settings');
          }}
        >
          <Settings fontSize="small" sx={{ mr: 1 }} /> Settings
        </MenuItem>
        <MenuItem
          onClick={() => {
            handleMenuClose();
            logout();
          }}
          sx={{ color: 'error.main' }}
        >
          <Logout fontSize="small" sx={{ mr: 1 }} /> Logout
        </MenuItem>
      </Menu>

      {/* Notifications Menu */}
      <Menu
        anchorEl={notifAnchor}
        open={Boolean(notifAnchor)}
        onClose={() => setNotifAnchor(null)}
        PaperProps={{ sx: { width: 320 } }}
      >
        <MenuItem sx={{ fontWeight: 600 }}>Notifications</MenuItem>
        <Divider />
        <MenuItem onClick={() => setNotifAnchor(null)}>
          <Box>
            <Typography variant="body2" fontWeight={500}>Campaign "CO Feedback S6" is closing soon</Typography>
            <Typography variant="caption" color="text.secondary">2 hours ago</Typography>
          </Box>
        </MenuItem>
        <MenuItem onClick={() => setNotifAnchor(null)}>
          <Box>
            <Typography variant="body2" fontWeight={500}>AI Insights ready for Alumni Survey 2024</Typography>
            <Typography variant="caption" color="text.secondary">5 hours ago</Typography>
          </Box>
        </MenuItem>
        <MenuItem onClick={() => setNotifAnchor(null)}>
          <Box>
            <Typography variant="body2" fontWeight={500}>NBA SAR Report generated successfully</Typography>
            <Typography variant="caption" color="text.secondary">1 day ago</Typography>
          </Box>
        </MenuItem>
      </Menu>
    </Box>
  );
};

export default MainLayout;
