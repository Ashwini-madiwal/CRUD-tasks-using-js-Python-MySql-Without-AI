CREATE DATABASE IF NOT EXISTS `python-task`
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE `python-task`;

CREATE TABLE IF NOT EXISTS users (
    id INT NOT NULL AUTO_INCREMENT,
    firstname VARCHAR(100) NOT NULL,
    lastname VARCHAR(100) NOT NULL,
    emailId VARCHAR(254) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    PRIMARY KEY (id)
);
