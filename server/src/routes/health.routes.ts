import { Router } from 'express';

const healthRouter = Router();

healthRouter.get('/', (_request, response) => {
  response.status(200).json({
    success: true,
    message: 'KisanLens Edge API is running.',
    data: {
      service: 'kisanlens-edge-api',
      status: 'healthy',
      timestamp: new Date().toISOString(),
    },
  });
});

export default healthRouter;
