// MongoDB initialization script
db = db.getSiblingDB('accredflow');

db.createUser({
  user: 'accredflow_user',
  pwd: 'accredflow_db_password',
  roles: [{ role: 'readWrite', db: 'accredflow' }]
});

// Create initial system collections
db.createCollection('users');
db.createCollection('system_config');

// Seed default super admin
db.users.insertOne({
  email: 'admin@accredflow.com',
  password_hash: '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW', // "password"
  full_name: 'System Admin',
  role: 'super_admin',
  institution_id: 'default',
  is_active: true,
  is_deleted: false,
  email_verified: true,
  login_count: 0,
  failed_login_attempts: 0,
  created_at: new Date(),
  updated_at: new Date()
});

print('AccrediFlow MongoDB initialized successfully');
