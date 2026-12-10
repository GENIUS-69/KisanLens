import type { ErrorRequestHandler } from 'express';

export const errorHandler: ErrorRequestHandler = (
  error,
  _request,
  response,
  _next,
) => {
  // Express requires all four parameters for error-handling middleware.
  void _next;

  const statusCode =
    typeof error.status === 'number' &&
    error.status >= 400 &&
    error.status < 600
      ? error.status
      : 500;

  const message =
    statusCode === 500
      ? 'Internal server error.'
      : error.message || 'Request failed.';

  if (statusCode === 500) {
    console.error('Unexpected server error:', error);
  }

  response.status(statusCode).json({
    success: false,
    error: {
      message,
      statusCode,
    },
  });
};
