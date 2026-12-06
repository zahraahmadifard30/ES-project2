import express, { type Request, type Response } from 'express';
import { settings } from './src/config.js';
import { db } from './src/database.js';

export const app = express();

app.use(express.json());

app.get('/', (_req: Request, res: Response) => {
  res.json({
    title: 'Digital Library API',
    version: '0.1.0',
    status: 'ok',
    endpoints: ['/health/live', '/openapi.json'],
  });
});

app.get('/health/live', (_req: Request, res: Response) => {
  res.json({ status: 'ok' });
});

app.get('/openapi.json', (_req: Request, res: Response) => {
  res.json({
    openapi: '3.1.0',
    info: {
      title: 'Digital Library API',
      version: '0.1.0',
    },
    paths: {
      '/health/live': {
        get: {
          summary: 'Health Live',
          responses: {
            '200': {
              description: 'Successful Response',
              content: {
                'application/json': {
                  schema: {
                    type: 'object',
                    additionalProperties: { type: 'string' },
                  },
                },
              },
            },
          },
        },
      },
    },
  });
});

// Keep references active for migrated config and store
void settings;
void db;

const PORT = 3000;
const HOST = '0.0.0.0';

app.listen(PORT, HOST, () => {
  console.log(`Digital Library API listening on http://${HOST}:${PORT}`);
});
