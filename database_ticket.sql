


SELECT * FROM users;
select * from tickets;
select * from admin_profiles;
select * from agent_profiles;
select * from knowledge_base;

















SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'public';



SELECT * FROM users;
select * from tickets;



ALTER TABLE tickets
ADD COLUMN ticket_date DATE NOT NULL,
ADD COLUMN daily_sequence INTEGER NOT NULL;


SELECT column_name, data_type
FROM information_schema.columns
WHERE table_name = 'tickets';


drop database postgres;