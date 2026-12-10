import app from './app.js';
import { env } from './config/env.js';

const server = app.listen(env.PORT, () => {
  console.info(`KisanLens Edge API running on http://localhost:${env.PORT}`);
});

const shutdown = (signal: string) => {
  console.info(`${signal} received. Shutting down server.`);

  server.close((error) => {
    if (error) {
      console.error('Error during server shutdown:', error);
      process.exitCode = 1;
      return;
    }

    process.exit(0);
  });
};

process.on('SIGINT', () => shutdown('SIGINT'));
process.on('SIGTERM', () => shutdown('SIGTERM'));
