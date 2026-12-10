import cors from 'cors';
import express from 'express';
import helmet from 'helmet';
import { pinoHttp } from 'pino-http';

import { env } from './config/env.js';
import { errorHandler } from './middleware/error-handler.js';
import healthRouter from './routes/health.routes.js';

const app = express();

app.disable('x-powered-by');

app.use(helmet());

app.use(
  cors({
    origin: env.CLIENT_ORIGIN,
    credentials: true,
  }),
);

app.use(express.json({ limit: '1mb' }));

app.use(
  pinoHttp({
    enabled: env.NODE_ENV !== 'test',
  }),
);

// API routes
app.use('/api/v1/health', healthRouter);

// 404 handler
app.use((_request, response) => {
  response.status(404).json({
    success: false,
    error: {
      message: 'API endpoint not found.',
      statusCode: 404,
    },
  });
});

// Centralized error handler
app.use(errorHandler);

export default app;
