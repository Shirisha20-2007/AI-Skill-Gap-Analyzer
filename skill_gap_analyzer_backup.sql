-- MySQL dump 10.13  Distrib 8.0.43, for Win64 (x86_64)
--
-- Host: localhost    Database: skill_gap_analyzer
-- ------------------------------------------------------
-- Server version	8.0.43

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `achievements`
--

DROP TABLE IF EXISTS `achievements`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `achievements` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `badge_name` varchar(100) NOT NULL,
  `badge_description` varchar(255) DEFAULT NULL,
  `earned_date` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_user_badge` (`user_id`,`badge_name`)
) ENGINE=InnoDB AUTO_INCREMENT=12 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `achievements`
--

LOCK TABLES `achievements` WRITE;
/*!40000 ALTER TABLE `achievements` DISABLE KEYS */;
INSERT INTO `achievements` VALUES (1,15,'Skill Explorer','Selected at least 3 skills','2026-09-25 14:50:28'),(5,17,'Skill Explorer','Selected at least 3 skills','2026-10-01 06:25:25'),(6,18,'Skill Explorer','Selected at least 3 skills','2026-10-01 08:18:23'),(7,20,'Skill Explorer','Selected at least 3 skills','2026-10-06 09:32:02'),(9,22,'Skill Explorer','Selected at least 3 skills','2026-10-14 15:18:45'),(10,22,'Career Ready','Completed 75% or more of required skills','2026-10-14 15:18:45'),(11,23,'Skill Explorer','Selected at least 3 skills','2026-10-18 15:03:03');
/*!40000 ALTER TABLE `achievements` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `admins`
--

DROP TABLE IF EXISTS `admins`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `admins` (
  `admin_id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `email` varchar(100) NOT NULL,
  `password` varchar(255) NOT NULL,
  PRIMARY KEY (`admin_id`),
  UNIQUE KEY `email` (`email`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `admins`
--

LOCK TABLES `admins` WRITE;
/*!40000 ALTER TABLE `admins` DISABLE KEYS */;
INSERT INTO `admins` VALUES (1,'Administrator','admin@gmail.com','admin123');
/*!40000 ALTER TABLE `admins` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `career_skills`
--

DROP TABLE IF EXISTS `career_skills`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `career_skills` (
  `id` int NOT NULL AUTO_INCREMENT,
  `career_id` int NOT NULL,
  `skill_id` int NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=164 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `career_skills`
--

LOCK TABLES `career_skills` WRITE;
/*!40000 ALTER TABLE `career_skills` DISABLE KEYS */;
INSERT INTO `career_skills` VALUES (19,6,3),(20,6,7),(21,6,9),(22,6,1),(23,16,5),(24,16,28),(25,16,4),(26,16,6),(27,16,27),(28,15,17),(29,15,13),(30,15,12),(31,15,1),(32,15,2),(33,15,16),(38,13,25),(39,13,26),(40,13,1),(41,13,2),(42,12,23),(43,12,22),(44,12,20),(45,12,7),(46,12,26),(47,11,23),(48,11,25),(49,11,20),(50,11,7),(51,11,26),(52,10,25),(53,10,24),(54,10,26),(55,10,1),(56,9,3),(57,9,19),(58,9,10),(59,9,21),(60,9,1),(70,7,5),(71,7,3),(72,7,7),(73,7,4),(74,7,6),(75,7,1),(76,7,15),(77,7,2),(78,17,3),(79,17,7),(80,17,26),(81,17,1),(82,17,2),(88,4,18),(89,4,10),(90,4,9),(91,4,1),(92,4,2),(93,4,16),(94,3,5),(95,3,7),(96,3,4),(97,3,6),(98,3,15),(127,2,17),(128,2,13),(129,2,8),(130,2,9),(131,2,1),(132,2,2),(133,2,16),(134,5,5),(135,5,7),(136,5,4),(137,5,26),(138,5,2),(147,8,17),(148,8,13),(149,8,10),(150,8,9),(151,8,1),(152,8,2),(153,8,16),(159,14,17),(160,14,13),(161,14,8),(162,14,12),(163,14,2);
/*!40000 ALTER TABLE `career_skills` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `careers`
--

DROP TABLE IF EXISTS `careers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `careers` (
  `career_id` int NOT NULL AUTO_INCREMENT,
  `career_name` varchar(100) NOT NULL,
  `career_description` text,
  `required_skills` text,
  PRIMARY KEY (`career_id`)
) ENGINE=InnoDB AUTO_INCREMENT=18 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `careers`
--

LOCK TABLES `careers` WRITE;
/*!40000 ALTER TABLE `careers` DISABLE KEYS */;
INSERT INTO `careers` VALUES (2,'Data Analyst','Analyze data and create useful insights and reports.','Excel, SQL, Python, Pandas, Data Visualization, Statistics, Data Cleaning'),(3,'Web Developer','Build and maintain websites and web applications.','HTML, CSS, JavaScript, Git, React'),(4,'AI/ML Engineer','Develop applications using Artificial Intelligence and Machine Learning.','Python, SQL, Machine Learning, Statistics, Deep Learning, Pandas'),(5,'Java Developer','Develops software applications using Java programming and related technologies.','Java, SQL, Git, Linux'),(7,'Full Stack Developer','Develops both frontend and backend applications.','HTML, CSS, JavaScript, React, Python, Flask, SQL, Git'),(8,'Data Scientist','Uses data and machine learning to solve problems and make predictions.','Python, SQL, Pandas, Statistics, Data Cleaning, Machine Learning, Data Visualization'),(9,'Generative AI Engineer','Builds applications using generative AI technologies.','Python, Generative AI, Prompt Engineering, Flask, Machine Learning'),(10,'Cybersecurity Analyst','Protects computer systems and networks from cyber threats.','Cybersecurity, Computer Networks, Linux, Python'),(11,'Cloud Engineer','Builds and manages applications on cloud platforms.','AWS, Linux, Docker, Computer Networks, Git'),(12,'DevOps Engineer','Automates software development, testing, and deployment.','Linux, Docker, CI/CD, AWS, Git'),(13,'Database Administrator','Manages databases and ensures data security and availability.','SQL, Python, Linux, Computer Networks'),(14,'Business Analyst','Studies business needs and helps improve processes.','Excel, Advanced Excel, SQL, Power BI, Business Analytics, Business Communication, Data Visualization, Data Cleaning, Accounting Fundamentals, Requirements Analysis'),(15,'Power BI Developer','Creates interactive dashboards and reports using Power BI.','Power BI, Excel, Advanced Excel, SQL, Data Visualization, Data Cleaning, Business Analytics'),(16,'UI/UX Designer','Designs user-friendly and attractive interfaces for websites and applications.','Figma, HTML, CSS, JavaScript, UI Design, UX Research, Wireframing, Prototyping'),(17,'Python Developer','Develops applications, automates tasks, and builds backend systems using Python programming.','Python, Flask, SQL, Git, Linux');
/*!40000 ALTER TABLE `careers` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `skills`
--

DROP TABLE IF EXISTS `skills`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `skills` (
  `skill_id` int NOT NULL AUTO_INCREMENT,
  `skill_name` varchar(100) NOT NULL,
  `description` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`skill_id`)
) ENGINE=InnoDB AUTO_INCREMENT=29 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `skills`
--

LOCK TABLES `skills` WRITE;
/*!40000 ALTER TABLE `skills` DISABLE KEYS */;
INSERT INTO `skills` VALUES (1,'Python','Programming language used for software and data applications'),(2,'SQL','Language used to manage and query databases'),(3,'Flask','Python framework used for web development'),(4,'HTML','Markup language used to create web pages'),(5,'CSS','Language used to style web pages'),(6,'JavaScript','Programming language used for interactive web applications'),(7,'Git','Version control system used to manage source code'),(8,'Excel','Spreadsheet software used for data analysis and data management.'),(9,'Pandas','Python Libraries used for Data Analysis.'),(10,'Machine Learning','Techniques used to build systems that learn from data and make predictions.'),(12,'Power BI',NULL),(13,'Data Visualization',NULL),(14,'Java',NULL),(15,'React',NULL),(16,'Statistics',NULL),(17,'Data Cleaning',NULL),(18,'Deep Learning',NULL),(19,'Generative AI',NULL),(20,'Docker',NULL),(21,'Prompt Engineering',NULL),(22,'CI/CD',NULL),(23,'AWS',NULL),(24,'Cyber Security',NULL),(25,'Computer Networks',NULL),(26,'Linux',NULL),(27,'UI Design',NULL),(28,'Figma',NULL);
/*!40000 ALTER TABLE `skills` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `student_skills`
--

DROP TABLE IF EXISTS `student_skills`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `student_skills` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `skill_id` int NOT NULL,
  `skill_level` varchar(20) NOT NULL DEFAULT 'Beginner',
  PRIMARY KEY (`id`),
  UNIQUE KEY `user_id` (`user_id`,`skill_id`),
  KEY `skill_id` (`skill_id`),
  CONSTRAINT `student_skills_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`),
  CONSTRAINT `student_skills_ibfk_2` FOREIGN KEY (`skill_id`) REFERENCES `skills` (`skill_id`)
) ENGINE=InnoDB AUTO_INCREMENT=137 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `student_skills`
--

LOCK TABLES `student_skills` WRITE;
/*!40000 ALTER TABLE `student_skills` DISABLE KEYS */;
INSERT INTO `student_skills` VALUES (85,20,1,'Beginner'),(86,20,4,'Intermediate'),(87,20,5,'Advanced'),(97,21,3,'Beginner'),(98,21,7,'Beginner'),(118,22,2,'Beginner'),(119,22,8,'Beginner'),(120,22,12,'Beginner'),(121,22,13,'Beginner'),(122,22,16,'Beginner'),(123,15,1,'Intermediate'),(124,15,2,'Intermediate'),(125,15,3,'Beginner'),(126,15,4,'Advanced'),(127,15,8,'Advanced'),(128,15,12,'Intermediate'),(129,15,14,'Advanced'),(130,15,24,'Beginner'),(131,23,1,'Beginner'),(132,23,3,'Beginner'),(133,23,7,'Beginner'),(134,23,14,'Beginner'),(135,23,17,'Beginner'),(136,23,22,'Beginner');
/*!40000 ALTER TABLE `student_skills` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `user_skill`
--

DROP TABLE IF EXISTS `user_skill`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `user_skill` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `skill_id` int NOT NULL,
  `skill_level` varchar(20) DEFAULT 'Beginner',
  PRIMARY KEY (`id`),
  UNIQUE KEY `user_id` (`user_id`,`skill_id`),
  KEY `skill_id` (`skill_id`),
  CONSTRAINT `user_skill_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`),
  CONSTRAINT `user_skill_ibfk_2` FOREIGN KEY (`skill_id`) REFERENCES `skills` (`skill_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `user_skill`
--

LOCK TABLES `user_skill` WRITE;
/*!40000 ALTER TABLE `user_skill` DISABLE KEYS */;
/*!40000 ALTER TABLE `user_skill` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `email` varchar(100) NOT NULL,
  `password` varchar(255) NOT NULL,
  `career_id` int DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `email` (`email`),
  KEY `fk_user_career` (`career_id`),
  CONSTRAINT `fk_user_career` FOREIGN KEY (`career_id`) REFERENCES `careers` (`career_id`)
) ENGINE=InnoDB AUTO_INCREMENT=24 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES (15,'Shirisha','shirishar272@gmail.com','scrypt:32768:8:1$3MHSQYGYMQpMDeFK$87fb569951a1110290e9e3749ae5daaa18754314f04770bc40fea9e88856c7fcfc141198a187d16a406bbce18d20490f9035ce9eac6ed60bcc34b83220a0cd1a',10),(16,'Aleena','aleena07@gmail.com','scrypt:32768:8:1$OLkEHJctiSBWykTD$80a2a2cb2aa5b73d53b624ea438517edf8956e9a57d9c9632be4ccfb9b9d79dfef148a7871f0268cb2430a1dc4aab073c505f4c860c07c5aa90b7b421444f91f',3),(20,'uttej','uttejcs7@gmail.com','scrypt:32768:8:1$qglqbTW7nd854IQx$4c187c607d0bb9b57d4510243be2dc332f90deafccf78710281607156269a123429759b7e78ce06040714128c53fae400bdf7091de0cab86561ece15e95ace62',2),(21,'Tejaswini','teju09@gmail.com','scrypt:32768:8:1$3oO0tOzLUrhTbIsM$4142c832002d6f35922990416d713cfc36aecdca6796f10957fd822d82bfba149439e8ff797f213ff3343cc1a1a5a7532128b38867bb06c5feb0e6636c0e5443',17),(22,'Ramitha','pinky20@gmail.com','scrypt:32768:8:1$tR5SUqLJtKftK01Z$6b9120e2adb6d72f00c1d4229c97b31c8b0a3a347dd05d5ce0c2787f40a6dbd560f277a64a83af4d979d2c8e841952b72bfe3eba12851b77e05814972da2b796',14),(23,'Likitha','likki09@gmail.com','scrypt:32768:8:1$A7n05GnNWH97oUE9$5342382cf6a6c70a6c28474784a765ba02a55d203ec20b2e8dd0e572d2248dc56efaba6d63f241639e87b079ac14c0458e60511ef75600780d20bbfb7719901d',8);
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-10-24 17:58:37
