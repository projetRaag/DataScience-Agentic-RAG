BEGIN TRANSACTION;

INSERT OR IGNORE INTO courses VALUES
(1, 'Python for Data Science', 'Programming', 'Beginner', 20),
(2, 'Supervised Machine Learning', 'Machine Learning', 'Intermediate', 30),
(3, 'Unsupervised Learning', 'Machine Learning', 'Intermediate', 25),
(4, 'Deep Learning', 'Deep Learning', 'Advanced', 40),
(5, 'NLP and Transformers', 'NLP', 'Advanced', 35),
(6, 'MLOps Fundamentals', 'MLOps', 'Intermediate', 24),
(7, 'RAG and Agentic AI', 'Generative AI', 'Advanced', 30);


INSERT OR IGNORE INTO sessions VALUES
(1, 1, '2027-01-10', 30, 150),
(2, 2, '2027-01-15', 25, 250),
(3, 3, '2027-01-20', 20, 220),
(4, 4, '2027-02-01', 20, 350),
(5, 5, '2027-02-05', 25, 300),
(6, 6, '2027-02-10', 30, 280),
(7, 7, '2027-02-15', 20, 320),
(8, 2, '2027-03-01', 30, 260);


INSERT OR IGNORE INTO enrollments VALUES
(1, 1, 'ST001', 'Confirmed', NULL),
(2, 1, 'ST002', 'Confirmed', NULL),
(3, 2, 'ST003', 'Confirmed', NULL),
(4, 2, 'ST004', 'Confirmed', NULL),
(5, 2, 'ST005', 'Confirmed', NULL),
(6, 3, 'ST006', 'Confirmed', NULL),
(7, 4, 'ST007', 'Pending', NULL),
(8, 5, 'ST008', 'Confirmed', NULL),
(9, 6, 'ST009', 'Confirmed', NULL),
(10, 7, 'ST010', 'Confirmed', NULL),
(11, 7, 'ST011', 'Cancelled', NULL),
(12, 8, 'ST012', 'Confirmed', NULL);

COMMIT;