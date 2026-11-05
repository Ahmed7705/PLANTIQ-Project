-- Migration 001: Add password reset token and expiration columns to users table
ALTER TABLE users 
ADD COLUMN IF NOT EXISTS reset_code VARCHAR(10) NULL AFTER verification_expires_at,
ADD COLUMN IF NOT EXISTS reset_expires_at DATETIME NULL AFTER reset_code;

