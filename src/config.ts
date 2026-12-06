import 'dotenv/config';

export interface Settings {
  DATABASE_URL: string;
  DEBUG: boolean;
  SECRET_KEY: string;
  ACCESS_TOKEN_EXPIRE_MINUTES: number;
  REFRESH_TOKEN_EXPIRE_DAYS: number;
}

function parseBool(value: string | undefined, fallback: boolean): boolean {
  if (value === undefined || value === '') return fallback;
  return ['1', 'true', 'yes', 'on'].includes(value.toLowerCase());
}

function parseIntSetting(value: string | undefined, fallback: number): number {
  if (value === undefined || value === '') return fallback;
  const parsed = Number.parseInt(value, 10);
  return Number.isNaN(parsed) ? fallback : parsed;
}

export const settings: Settings = {
  DATABASE_URL: process.env.DATABASE_URL || 'sqlite+aiosqlite:///./dev.db',
  DEBUG: parseBool(process.env.DEBUG, true),
  SECRET_KEY: process.env.SECRET_KEY || 'change-me-in-production',
  ACCESS_TOKEN_EXPIRE_MINUTES: parseIntSetting(process.env.ACCESS_TOKEN_EXPIRE_MINUTES, 15),
  REFRESH_TOKEN_EXPIRE_DAYS: parseIntSetting(process.env.REFRESH_TOKEN_EXPIRE_DAYS, 7),
};
