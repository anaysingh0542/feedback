# Feedback Analytics System

A production-ready multi-tenant analytics platform for processing end-user and Legal Engineer feedback data from contract review systems. Features real-time analytics dashboards with sophisticated error classification and performance metrics.

## 🚀 Key Features

- **🏢 Multi-tenant Architecture** - Supports multiple clients (DXC, IBMGN) with data isolation
- **📊 Dual Feedback Analytics** - Separate dashboards for End User and LE User feedback types
- **🔄 Real-time Error Classification** - Comprehensive error tracking with 8+ error types per feedback category
- **📈 Advanced Metrics Calculation** - Accuracy percentages, error rates, and performance indicators
- **🎯 Interactive Dashboard** - Chart.js visualizations with custom tooltips and filtering
- **🔄 Automated Data Sync** - Scheduled data refresh from external APIs via Excel processing
- **🧪 Comprehensive Testing** - Playwright automation with 100% dashboard coverage
- **🗃️ PostgreSQL + Prisma** - Type-safe database operations with migrations
- **🌐 RESTful API** - Clean endpoints for frontend data consumption

## 📋 Prerequisites

- **Node.js** (v18 or higher)
- **pnpm** (v10.17.0 or higher)
- **Python** (v3.8 or higher)
- **PostgreSQL** database
- **Git** for version control

## 🛠️ Installation

### 1. Clone the Repository
```bash
git clone <repository-url>
cd feedback-backend
```

### 2. Install Dependencies
```bash
# Install Node.js dependencies
pnpm install

# Install Python dependencies for testing
pip install pytest pytest-asyncio playwright
playwright install chromium
```

### 3. Database Setup
```bash
# Configure database connection in .env file (see Environment Variables section)

# Generate Prisma client
npx prisma generate

# Run database migrations
npx prisma db push

# Seed the database with initial data
pnpm run prisma:seed
```

### 4. Environment Variables
Create a `.env` file in the root directory:

```env
# Database Configuration
DATABASE_URL="postgresql://username:password@localhost:5432/feedback_db"

# Server Configuration
PORT=3001

# Tenant API Configuration (Add your tenant-specific credentials)
TENANT_1_API_BASE_URL="https://api.example.com"
TENANT_1_CLIENT_ID="your_client_id"
TENANT_1_CLIENT_SECRET="your_client_secret"
```

⚠️ **Security Note**: Never commit the `.env` file to version control. Add it to `.gitignore` and rotate credentials regularly.

## 🚀 Running the Application

### Development Mode
```bash
# Start the backend server (port 3001)
pnpm run start:dev

# Start the frontend server (port 8000) - in a separate terminal
cd frontend-reference
python3 -m http.server 8000
```

### Production Mode
```bash
# Build and start the application
npm start
```

The application will be available at:
- **Backend API**: http://localhost:3001
- **Frontend Dashboard**: http://localhost:8000

## 🧪 Testing

### Run All Tests
```bash
# Run complete test suite
pnpm test
```

### Test Options
```bash
# Run tests with browser UI (for debugging)
pnpm run test:headed

# Run only integration tests
pnpm run test:integration

# Run only unit tests
pnpm run test:unit
```

### Test Coverage
The test suite includes:
- **Dashboard functionality** - UI loading and data display
- **API integration** - Endpoint response validation
- **Data accuracy** - Metric calculation verification
- **Error handling** - Graceful failure scenarios
- **Tooltip functionality** - Interactive element testing

## 📊 API Endpoints

### GET /api/feedback
Returns all feedback records for dashboard display.

**Response:**
```json
[
  {
    "id": "uuid",
    "tenantId": "tenant-1",
    "cdrId": "CDR123",
    "docName": "Document Name",
    "user": "user@example.com",
    "dateTime": "2024-01-01T10:00:00Z",
    "type": "End User",
    "issueName": "Issue Description",
    "coreConditional": "Core",
    "issueOrNonIssue": "Issue",
    "feedbackSentiment": "thumbs_down"
  }
]
```

## 🔄 Data Synchronization

### Automated Refresh
The system automatically synchronizes data from external APIs using scheduled jobs:

```javascript
// Runs daily at 2:00 AM
cron.schedule('0 2 * * *', async () => {
  await refreshAllTenantsData();
});
```

### Manual Refresh
```bash
# Trigger manual data refresh for all tenants
pnpm run manual:refresh
```

## 📈 Dashboard Metrics

The system provides two distinct analytics dashboards with real error data:

### End User Dashboard (Type 1 Feedback)
Tracks system performance from end-user perspective:
- **False Positive Rate**: `(False Positive Records / Total Records) × 100`
- **False Negative Rate**: `(False Negative Records / Total Records) × 100`
- **Incorrect Summary Rate**: `(Incorrect Summary Records / Total Records) × 100`
- **Poor Summary Rate**: `(Poor Summary Records / Total Records) × 100`
- **Wrong Reference Rate**: `(Wrong Reference Records / Total Records) × 100`
- **Poor Reference Rate**: `(Poor Reference Records / Total Records) × 100`
- **Unnecessary Redlines Rate**: `(Unnecessary Redlines Records / Total Records) × 100`
- **Incorrect Redlining Rate**: `(Incorrect Redlining Records / Total Records) × 100`

### LE User Dashboard (Type 2 Feedback)
Tracks Legal Engineer accuracy and performance:
- **Issue Detection Accuracy**: `((Total - Issue Identification Errors) / Total) × 100`
- **Issue Location Accuracy**: `((Total - Issue Location Errors) / Total) × 100`
- **Issue Summary Accuracy**: `((Total - Issue Summary Errors) / Total) × 100`
- **Redlining Accuracy**: `((Total - Redlining Errors) / Total) × 100`
- **Partially Incorrect Location Rate**: `(Issue Location Errors / Total) × 100`
- **Partially Incorrect Summary Rate**: `(Issue Summary Errors / Total) × 100`
- **Partially Incorrect Redlining Rate**: `(Redlining Errors / Total) × 100`
- **Issue Identification Error Rate**: `(Issue Identification Errors / Total) × 100`

**Current Data**: 2,176 total records (2,099 End User + 77 LE User) with real error classifications.

## 🏗️ Architecture

### Backend Structure
```
src/
├── index.ts              # Main server entry point
├── routes/               # API route handlers
├── services/
│   ├── feedbackService.ts    # Data processing and storage
│   ├── refreshService.ts     # Data synchronization logic
│   ├── sirionApiClient.ts    # External API integration
│   └── tenantService.ts      # Multi-tenant management
├── lib/
│   └── prisma.ts         # Database client configuration
└── types/                # TypeScript type definitions
```

### Frontend Structure
```
frontend-reference/
├── index.html            # Main dashboard application
└── README.md            # Frontend-specific documentation
```

### Testing Structure
```
tests/
├── conftest.py           # Pytest configuration and fixtures
├── test_base.py          # Base test class with utilities
├── integration/          # End-to-end integration tests
└── unit/                # Unit tests (future expansion)
```

## 🔧 Configuration

### Database Schema
The system uses the following main entities:
- **Tenant**: Multi-tenant configuration
- **FeedbackRecord**: Core feedback data
- **API Credentials**: Secure credential storage

### Cron Jobs
- **Daily data sync**: 2:00 AM daily
- **Configurable schedules**: Modify in `src/index.ts`

## 🛡️ Security

### Data Protection
- **Input sanitization**: Removes null characters and malicious content
- **SQL injection prevention**: Prisma ORM with parameterized queries
- **Credential management**: Environment-based configuration

### Best Practices
- Use strong database passwords
- Rotate API credentials regularly
- Monitor access logs
- Keep dependencies updated

## 🐛 Troubleshooting

### Common Issues

**Tests failing with TimeoutError:**
```bash
# Ensure both servers are running
pnpm run start:dev  # Backend
python3 -m http.server 8000  # Frontend (in frontend-reference/)
```

**Database connection errors:**
```bash
# Verify PostgreSQL is running
pg_ctl status

# Check DATABASE_URL in .env file
# Ensure database exists and credentials are correct
```

**Chart.js not displaying:**
- Verify API is returning data at `/api/feedback`
- Check browser console for JavaScript errors
- Ensure Chart.js CDN is accessible

## 📝 Development

### Adding New Metrics
1. Update calculation logic in `frontend-reference/index.html`
2. Add tooltip explanation
3. Create corresponding tests in `tests/`

### Adding New Tenants
1. Add tenant configuration to database via `prisma/seed.ts`
2. Include API credentials in environment variables
3. Update tenant service logic if needed

## 🔄 Recent Major Updates

**Database & Data Quality**:
- ✅ Fixed corrupted database with 4,352 duplicate records → corrected to 2,176 unique records
- ✅ Added missing End User error columns to database schema
- ✅ Re-imported data with complete error classification from source Excel files
- ✅ Verified data integrity: 2,099 End User + 77 LE User records

**Frontend Analytics**:
- ✅ Fixed all metrics showing 0.0% → now displaying real error percentages (9.1% False Positive, 13.9% False Negative, etc.)
- ✅ Updated frontend calculations to use actual error data instead of approximations
- ✅ Implemented separate metric calculation logic for End User vs LE User feedback types
- ✅ Enhanced dashboard switching between feedback types

**Code Quality & Documentation**:
- ✅ Added comprehensive inline documentation to all source files
- ✅ Created detailed technical architecture documentation
- ✅ Cleaned repository structure (moved 15+ files to archive, removed temporary files)
- ✅ Updated README with current system capabilities and accurate metric formulas

**Testing & Validation**:
- ✅ Created comprehensive Playwright test suite validating dashboard functionality
- ✅ Verified all 8 metrics display real data instead of 0.0% placeholders
- ✅ Confirmed correct metric calculations match imported error data
- ✅ Validated feedback type switching works correctly

See `TECHNICAL_ARCHITECTURE.md` for detailed system documentation.

## 📄 License

This project is licensed under the ISC License.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📞 Support

For issues and questions:
1. Check the troubleshooting section above
2. Review test output for specific error messages
3. Verify all prerequisites are installed correctly
4. Check environment variable configuration

---

**Built with:** Node.js, TypeScript, Prisma, PostgreSQL, Chart.js, Playwright