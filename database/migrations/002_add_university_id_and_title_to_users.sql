-- Migration 002: Add university_id and job_title columns to users table
ALTER TABLE users
ADD COLUMN IF NOT EXISTS university_id VARCHAR(20) NULL AFTER username,
ADD COLUMN IF NOT EXISTS job_title VARCHAR(100) NULL AFTER role;
