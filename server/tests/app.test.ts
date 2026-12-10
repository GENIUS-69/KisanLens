import request from 'supertest';
import { describe, expect, it } from 'vitest';

import app from '../src/app.js';

describe('KisanLens Edge API', () => {
  describe('GET /api/v1/health', () => {
    it('returns a successful health response', async () => {
      const response = await request(app).get('/api/v1/health');

      expect(response.status).toBe(200);
      expect(response.body).toMatchObject({
        success: true,
        message: 'KisanLens Edge API is running.',
        data: {
          service: 'kisanlens-edge-api',
          status: 'healthy',
        },
      });

      expect(Date.parse(response.body.data.timestamp)).not.toBeNaN();
    });
  });

  describe('404 handling', () => {
    it('returns a consistent response for unknown routes', async () => {
      const response = await request(app).get('/api/v1/unknown');

      expect(response.status).toBe(404);
      expect(response.body).toEqual({
        success: false,
        error: {
          message: 'API endpoint not found.',
          statusCode: 404,
        },
      });
    });
  });

  describe('Security headers', () => {
    it('includes Helmet security headers', async () => {
      const response = await request(app).get('/api/v1/health');

      expect(response.headers['x-content-type-options']).toBe('nosniff');
      expect(response.headers['x-frame-options']).toBeDefined();
    });
  });

  describe('CORS configuration', () => {
    it('allows requests from the configured frontend origin', async () => {
      const response = await request(app)
        .get('/api/v1/health')
        .set('Origin', 'http://localhost:5173');

      expect(response.status).toBe(200);
      expect(response.headers['access-control-allow-origin']).toBe(
        'http://localhost:5173',
      );
      expect(response.headers['access-control-allow-credentials']).toBe('true');
    });
  });
});
