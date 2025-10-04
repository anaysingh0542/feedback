/**
 * FEEDBACK ANALYTICS BACKEND API SERVER
 *
 * This is the main entry point for the feedback analytics system backend.
 *
 * SYSTEM OVERVIEW:
 * - Processes end-user and LE user feedback from contract review systems
 * - Serves analytics data to frontend dashboard
 * - Handles automated data synchronization from external systems
 * - Stores feedback records with comprehensive error classification
 *
 * ARCHITECTURE:
 * - Express.js REST API server
 * - PostgreSQL database with Prisma ORM
 * - Automated data refresh via node-cron scheduler
 * - CORS-enabled for multiple frontend ports
 *
 * DATA FLOW:
 * 1. External systems (DXC, IBMGN) provide feedback data via APIs
 * 2. Scheduler triggers data refresh at regular intervals
 * 3. Excel parser service processes and imports data
 * 4. Frontend requests analytics data via REST endpoints
 * 5. Database serves processed feedback records with error classifications
 *
 * FEEDBACK TYPES:
 * - Type 1 (End User): Contains error fields like False Positive, False Negative, etc.
 * - Type 2 (LE User): Contains error fields like Issue Identification Error, Location Error, etc.
 *
 * @author Technical Architecture Team
 * @version 1.0.0
 * @since 2024
 */

import express from 'express';
import cors from 'cors';
import dotenv from 'dotenv';
import { startScheduler } from './scheduler';
import feedbackRouter from './routes/feedbackRoutes';

// Load environment variables from .env file
// Required: DATABASE_URL, PORT (optional)
dotenv.config();

const app = express();
const PORT = process.env.PORT || 3001;

// MIDDLEWARE CONFIGURATION
app.use(express.json()); // Parse JSON request bodies

// CORS Configuration - Enable cross-origin requests from multiple frontend ports
// Supports local development on ports 8000-8003 for frontend testing
app.use(cors({
  origin: [
    'http://localhost:8000',   // Primary frontend port
    'http://127.0.0.1:8000',   // Alternative localhost format
    'http://localhost:8001',   // Secondary testing port
    'http://localhost:8002',   // Tertiary testing port
    'http://localhost:8003',   // Frontend deployment port
    'http://localhost:8004'    // Current frontend deployment port
  ],
  credentials: false
}));

// API ROUTES CONFIGURATION
// All feedback-related endpoints are mounted under /api/feedback
app.use('/api/feedback', feedbackRouter);

// SERVER STARTUP
app.listen(PORT, () => {
  console.log(`🚀 Feedback Analytics API Server is running at http://localhost:${PORT}`);
  console.log(`📊 Dashboard accessible via frontend at configured CORS origins`);
  console.log(`🔄 Starting automated data refresh scheduler...`);

  // Initialize and start the automated data refresh scheduler
  // This will periodically sync data from external feedback systems
  startScheduler();
});
