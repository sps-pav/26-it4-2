<?php
// připojení k databázi (XAMPP: uživatel root, bez hesla)
$db = new PDO("mysql:host=localhost;dbname=penalty_simulator;charset=utf8mb4", "root", "");
$db->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
