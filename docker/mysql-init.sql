CREATE DATABASE IF NOT EXISTS farm2market_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
GRANT ALL PRIVILEGES ON farm2market_db.* TO 'farm2market_user'@'%';
FLUSH PRIVILEGES;
