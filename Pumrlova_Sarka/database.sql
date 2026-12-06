
-- Create Database
CREATE DATABASE GameDatabase;

USE GameDatabase;

-- 1. Players Table
CREATE TABLE Players (
    player_id INT AUTO_INCREMENT PRIMARY KEY,
    nickname VARCHAR(50) NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 2. Items Table
CREATE TABLE Items (
    item_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    description TEXT,
    item_type VARCHAR(20)
);

-- 3. NPCs Table
CREATE TABLE NPCs (
    npc_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    dialogue_data TEXT
);

-- 4. GameSessions Table
CREATE TABLE GameSessions (
    session_id INT AUTO_INCREMENT PRIMARY KEY,
    player_id INT NOT NULL,
    total_time INT,
    finished_at DATETIME,
    result VARCHAR(50),
    FOREIGN KEY (player_id)
        REFERENCES Players(player_id)
);

-- 5. Tasks Table
CREATE TABLE Tasks (
    task_id INT AUTO_INCREMENT PRIMARY KEY,
    description TEXT,
    reward_item_id INT,
    is_optional BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (reward_item_id)
        REFERENCES Items(item_id)
);

-- 6. GameSessionsTasks Table
CREATE TABLE GameSessionsTasks (
    session_id INT,
    task_id INT,
    completed_at DATETIME,
    status VARCHAR(20),
    PRIMARY KEY (session_id, task_id),
    FOREIGN KEY (session_id)
        REFERENCES GameSessions(session_id),
    FOREIGN KEY (task_id)
        REFERENCES Tasks(task_id)
);

-- 7. Inventory Table
CREATE TABLE Inventory (
    inventory_id INT AUTO_INCREMENT PRIMARY KEY,
    session_id INT NOT NULL,
    item_id INT NOT NULL,
    quantity INT DEFAULT 0,
    FOREIGN KEY (session_id)
        REFERENCES GameSessions(session_id),
    FOREIGN KEY (item_id)
        REFERENCES Items(item_id)
);
