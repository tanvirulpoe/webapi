-- SQL Server DDL for Eligibility_Payor_Toggle
-- Auto-populates create/modify audit fields on insert and update.

IF OBJECT_ID(N'dbo.Eligibility_Payor_Toggle', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.Eligibility_Payor_Toggle
    (
        Payor NVARCHAR(255) NOT NULL,
        [Auto Return] BIT NOT NULL
            CONSTRAINT DF_Eligibility_Payor_Toggle_Auto_Return DEFAULT (0),
        Creation_Account_Name NVARCHAR(128) NOT NULL
            CONSTRAINT DF_Eligibility_Payor_Toggle_Creation_Account_Name DEFAULT (SUSER_SNAME()),
        Creation_Timestamp DATETIME2(7) NOT NULL
            CONSTRAINT DF_Eligibility_Payor_Toggle_Creation_Timestamp DEFAULT (SYSUTCDATETIME()),
        Modification_Account_Name NVARCHAR(128) NOT NULL
            CONSTRAINT DF_Eligibility_Payor_Toggle_Modification_Account_Name DEFAULT (SUSER_SNAME()),
        Modification_Timestamp DATETIME2(7) NOT NULL
            CONSTRAINT DF_Eligibility_Payor_Toggle_Modification_Timestamp DEFAULT (SYSUTCDATETIME()),
        CONSTRAINT PK_Eligibility_Payor_Toggle PRIMARY KEY (Payor),
        CONSTRAINT CK_Eligibility_Payor_Toggle_Auto_Return CHECK ([Auto Return] IN (0, 1))
    );
END;
GO

CREATE OR ALTER TRIGGER dbo.trg_Eligibility_Payor_Toggle_SetModificationFields
ON dbo.Eligibility_Payor_Toggle
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE tgt
    SET
        Modification_Account_Name = SUSER_SNAME(),
        Modification_Timestamp = SYSUTCDATETIME()
    FROM dbo.Eligibility_Payor_Toggle AS tgt
    INNER JOIN inserted AS i
        ON i.Payor = tgt.Payor;
END;
GO
