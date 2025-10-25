-- InstaVerify: Fake News Detection System
-- Database Setup Script
-- This script creates the database and table from scratch

-- Step 1: Create database if it doesn't exist
IF NOT EXISTS (SELECT * FROM sys.databases WHERE name = 'instaverify')
BEGIN
    CREATE DATABASE instaverify;
    PRINT 'Database "instaverify" created successfully.';
END
ELSE
BEGIN
    PRINT 'Database "instaverify" already exists.';
END
GO

-- Step 2: Use the database
USE instaverify;
GO

-- Step 3: Create table if it doesn't exist
IF OBJECT_ID('Feedback', 'U') IS NOT NULL
BEGIN
    DROP TABLE Feedback;
    PRINT 'Existing "Feedback" table dropped.';
END
GO

CREATE TABLE Feedback (
    id INT IDENTITY(1,1) PRIMARY KEY,
    title NVARCHAR(255) NOT NULL UNIQUE,
    author NVARCHAR(255),
    label BIT NOT NULL
);
GO

PRINT 'Table "Feedback" created successfully.';
GO

-- Step 4: Verify table creation
SELECT * FROM Feedback;
GO

PRINT 'Setup complete! Database and table are ready to use.';
GO
